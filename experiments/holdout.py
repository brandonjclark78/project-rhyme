"""Predeclared 50-stock, 2009–2011 comparison. Run from the repository root."""
import argparse
import hashlib
from pathlib import Path
import time
from zipfile import ZipFile

import numpy as np
import pandas as pd

from experiments.deciles import REV, START, SYMBOLS as PRIOR, download, render, spread

SYMBOLS = (
    "ABT ADBE ADI ADM ADP AEP AFL AXP BAX BDX BK BMY C CL CMCSA COP COST CVS "
    "DHR DUK EMR F FDX GD GIS GS HON HPQ ITW KMB LLY LMT LOW MMM MO MRK OXY "
    "PFE PNC QCOM SBUX SCHW SO T TGT TXN UPS USB VZ WFC"
).split()
assert SYMBOLS == sorted(set(SYMBOLS)) and len(SYMBOLS) == 50
assert not set(SYMBOLS).intersection(PRIOR + ["AAPL", "GOOG", "IBM", "MSFT", "FB"])
COUNTS = (100, 1000)
SHARDS = 10
PANEL = Path("work/holdout/panel.npz")


def prepare():
    import exchange_calendars as xc
    PANEL.parent.mkdir(parents=True, exist_ok=True)
    archive = Path("work/stocks.zip")
    download(archive)
    days = xc.get_calendar("XNYS", start="2007-12-01", end="2012-02-01").sessions_in_range(
        "2008-01-01", "2012-01-13").tz_localize(None)
    data = {"dates": days.to_numpy(dtype="datetime64[D]")}
    missing = set()
    with ZipFile(archive) as z:
        for symbol in SYMBOLS:
            paths = [p for p in z.namelist() if Path(p).name.lower() == f"{symbol.lower()}.us.txt"]
            if not paths or any(z.getinfo(p).file_size > 20_000_000 for p in paths):
                raise ValueError(f"Unexpected archive member for {symbol}: {paths}")
            if len(paths) > 1 and len({hashlib.sha256(z.read(p)).digest() for p in paths}) != 1:
                raise ValueError(f"Conflicting copies for {symbol}: {paths}")
            with z.open(paths[0]) as f:
                df = pd.read_csv(f, parse_dates=["Date"], index_col="Date")
            if df.index.has_duplicates:
                raise ValueError(f"Duplicate date: {symbol}")
            df.columns = df.columns.str.lower()
            df = df.reindex(days)[["open", "high", "low", "close", "volume"]].astype(float)
            absent = df.isna().all(axis=1)
            missing.update((symbol, str(d.date())) for d in df.index[absent])
            present = df[~absent]
            if (not np.isfinite(present.values).all() or (present.drop(columns="volume") <= 0).any().any()
                    or (present.volume < 0).any() or (present.high < present[["close","open"]].max(axis=1)).any()
                    or (present.low > present[["close","open"]].min(axis=1)).any()):
                raise ValueError(f"Invalid nonempty records for {symbol}")
            if (df.volume == 0).any():
                print("ZERO", symbol, df.index[df.volume == 0].strftime("%Y-%m-%d").tolist())
            # Archive already adjusts all price fields. No second adjustment.
            df["adj_close"] = df.close
            data[symbol] = df.to_records(index=False)
            print("INPUT", symbol, hashlib.sha256(data[symbol].tobytes()).hexdigest())
    expected = {(s,"2010-11-19") for s in ("CL","COP","CVS")} | {("SCHW","2011-02-17")}
    if missing != expected:
        raise ValueError(f"Changed archive coverage: {missing}")
    print("PANEL", len(days), days[0], days[-1], "stocks", len(SYMBOLS))
    np.savez(PANEL, **data)


def query_rows(dates):
    days = pd.DatetimeIndex(dates)
    weeks = days.to_period("W-FRI")
    idx = np.flatnonzero((weeks[1:] != weeks[:-1]) & (days[:-1].year >= 2009)
                         & (days[:-1].year <= 2011))
    assert len(idx) >= 150 and idx[-1]+5 < len(days)
    return idx


def valid_charts(bars):
    """A complete price history for MA20 and positive volume on all displayed bars."""
    prices = np.isfinite(bars["close"])
    return (np.lib.stride_tricks.sliding_window_view(prices, 39).all(axis=1)
            & np.lib.stride_tricks.sliding_window_view(bars["volume"] > 0, 20).all(axis=1)[19:])


def encode_shard(shard):
    import torch
    from transformers import AutoImageProcessor, AutoModel
    name = "facebook/dinov2-small"
    device = "cuda" if torch.cuda.is_available() else "cpu"
    processor = AutoImageProcessor.from_pretrained(name, revision=REV, use_fast=False)
    model = AutoModel.from_pretrained(name, revision=REV, use_safetensors=True).eval().to(device)
    with np.load(PANEL, allow_pickle=False) as panel, torch.inference_mode():
        last = query_rows(panel["dates"])[-1]
        for symbol in SYMBOLS[shard::SHARDS]:
            start = time.perf_counter()
            bars = panel[symbol]
            parts = []
            ok = valid_charts(bars)[:last-START+1]
            ends = np.flatnonzero(ok) + START
            for first in range(0, len(ends), 16):
                images = [render(bars[i-38:i+1]) for i in ends[first:first+16]]
                x = processor(images=images, do_resize=False, do_center_crop=False,
                              return_tensors="pt").to(device)
                cls = model(**x).last_hidden_state[:, 0, :]
                parts.append(torch.nn.functional.normalize(cls, dim=1).cpu().numpy())
            z = np.full((len(ok),384), np.nan, dtype=np.float32)
            z[ok] = np.concatenate(parts)
            print("ENCODE", symbol, len(ends), device, round(time.perf_counter()-start, 2), flush=True)
            np.save(PANEL.with_name(symbol + ".npy"), z, allow_pickle=False)



def forecasts(bank, prices):
    """Discard unusable candidates without compressing the session calendar."""
    assert len(bank) == len(prices)-START and np.isfinite(bank[-1]).all()
    complete = np.lib.stride_tricks.sliding_window_view(
        np.isfinite(prices[START:]), 6, axis=0).all(axis=-1)
    valid = np.isfinite(bank[:-5, :, 0]) & complete
    if valid.sum() < max(COUNTS):
        raise ValueError("Insufficient history")
    scores = bank[-1] @ bank[:-5][valid].T
    order = np.argsort(-scores, axis=1, kind="stable")[:, :max(COUNTS)]
    days, names = np.nonzero(valid)
    ends = days[order] + START
    firms = names[order]
    assert np.all(ends + 5 < len(prices))
    changes = prices[ends+5, firms]/prices[ends, firms]-1
    return {k: changes[:, :k].mean(axis=1) for k in COUNTS}


def evaluate():
    with np.load(PANEL, allow_pickle=False) as panel:
        dates = panel["dates"]
        prices = np.column_stack([panel[s]["close"] for s in SYMBOLS])
    qs = query_rows(dates)
    vectors = np.stack([np.load(PANEL.with_name(s+".npy"), allow_pickle=False)
                        for s in SYMBOLS], axis=1)
    assert vectors.shape == (qs[-1]-START+1, len(SYMBOLS), 384)
    with np.load(PANEL, allow_pickle=False) as panel:
        valid = np.column_stack([valid_charts(panel[s]) for s in SYMBOLS])[:len(vectors)]
    np.testing.assert_array_equal(np.isfinite(vectors).all(axis=2), valid)
    np.testing.assert_allclose(np.linalg.norm(vectors[valid], axis=1), 1., atol=1e-5)
    print("EXCLUDED query charts", dates[qs[~valid[qs-START].all(axis=1)]])
    qs = qs[valid[qs-START].all(axis=1)]
    print("VALID charts", int(valid.sum()), "weeks", len(qs))
    print("SHAPE", vectors.shape, "overlaps", int((np.diff(qs)<5).sum()))
    weekly, audit = [], []
    for t in qs:
        vision = forecasts(vectors[:t-START+1], prices[:t+1])
        scores = {"k100": vision[100], "k1000": vision[1000],
                  "reversal": 1-prices[t]/prices[t-5]}
        actual = prices[t+5]/prices[t]-1
        if not np.isfinite(actual).all():
            print("EXCLUDED unscorable outcome", dates[t])
            continue
        row = {"date":str(dates[t]), "end":str(dates[t+5])}
        for key, forecast in scores.items():
            gap, hi, lo = spread(forecast, actual, size=5)
            row[key] = round(float(gap), 9)
            row[key+"_rho"] = round(float(pd.Series(forecast).rank().corr(pd.Series(actual).rank())), 9)
            row[key+"_top"] = "+".join(SYMBOLS[i] for i in hi)
            row[key+"_bottom"] = "+".join(SYMBOLS[i] for i in lo)
        weekly.append(row)
        for i, symbol in enumerate(SYMBOLS):
            audit.append([row["date"], row["end"], symbol, actual[i],
                          *[v[i] for v in scores.values()]])
    frame = pd.DataFrame(weekly)
    frame.to_csv(PANEL.with_name("weekly.csv"), index=False)
    pd.DataFrame(audit, columns=["date","end","symbol","actual",*scores]).to_csv(
        PANEL.with_name("audit.csv"), index=False)
    for label in ["2009","2010","2011","all"]:
        f = frame if label == "all" else frame[frame.date.str.startswith(label)]
        for key in scores:
            print("RESULT", label, key, len(f), f[key].mean(), int((f[key]>0).sum()),
                  f[key+"_rho"].mean())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=["prepare","encode","evaluate","all"])
    parser.add_argument("--shard", type=int, choices=range(SHARDS))
    args = parser.parse_args()
    if args.step in ("prepare","all"):
        prepare()
    if args.step in ("encode","all"):
        for j in range(SHARDS) if args.shard is None else [args.shard]:
            encode_shard(j)
    if args.step in ("evaluate","all"):
        evaluate()
