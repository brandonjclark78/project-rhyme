"""Predeclared 50-stock, 2009–2011 comparison. Run from the repository root."""
import argparse
import hashlib
from pathlib import Path
import time
from zipfile import ZipFile

import numpy as np
import pandas as pd

from experiments.deciles import REV, START, SYMBOLS as PRIOR, download, render, spread
from experiments.neighbor_counts import estimates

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
    problems = []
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
            invalid = (~np.isfinite(df).all(axis=1) | (df.drop(columns="volume") <= 0).any(axis=1)
                       | (df.volume < 0) | (df.high < df[["close", "open"]].max(axis=1))
                       | (df.low > df[["close", "open"]].min(axis=1)))
            zero = df.volume == 0
            if zero.any():
                print("ZERO VOLUME", symbol, int(zero.sum()), df[zero].head(3).to_string())
            if invalid.any() or (df.volume.rolling(20).max() == 0).any():
                print("INVALID", symbol, int(invalid.sum()), df[invalid].head(5).to_string())
                problems.append(symbol)
            # Archive already adjusts all price fields. No second adjustment.
            df["adj_close"] = df.close
            data[symbol] = df.to_records(index=False)
            print("INPUT", symbol, hashlib.sha256(data[symbol].tobytes()).hexdigest())
    if problems:
        raise ValueError(f"Review data before encoding: {problems}")
    print("PANEL", len(days), days[0], days[-1], "stocks", len(SYMBOLS))
    np.savez(PANEL, **data)


def query_rows(dates):
    days = pd.DatetimeIndex(dates)
    weeks = days.to_period("W-FRI")
    idx = np.flatnonzero((weeks[1:] != weeks[:-1]) & (days[:-1].year >= 2009)
                         & (days[:-1].year <= 2011))
    assert len(idx) >= 150 and idx[-1]+5 < len(days)
    return idx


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
            for first in range(START, last+1, 16):
                images = [render(bars[i-38:i+1]) for i in range(first, min(first+16, last+1))]
                x = processor(images=images, do_resize=False, do_center_crop=False,
                              return_tensors="pt").to(device)
                cls = model(**x).last_hidden_state[:, 0, :]
                parts.append(torch.nn.functional.normalize(cls, dim=1).cpu().numpy())
            z = np.concatenate(parts)
            print("ENCODE", symbol, z.shape, device, round(time.perf_counter()-start, 2), flush=True)
            np.save(PANEL.with_name(symbol + ".npy"), z, allow_pickle=False)



def evaluate():
    with np.load(PANEL, allow_pickle=False) as panel:
        dates = panel["dates"]
        prices = np.column_stack([panel[s]["close"] for s in SYMBOLS])
    qs = query_rows(dates)
    vectors = np.stack([np.load(PANEL.with_name(s+".npy"), allow_pickle=False)
                        for s in SYMBOLS], axis=1)
    assert vectors.shape == (qs[-1]-START+1, len(SYMBOLS), 384)
    np.testing.assert_allclose(np.linalg.norm(vectors, axis=2), 1., atol=1e-5)
    print("SHAPE", vectors.shape, "overlaps", int((np.diff(qs)<5).sum()))
    weekly, audit = [], []
    for t in qs:
        vision = estimates(vectors[:t-START+1], prices[:t+1], counts=COUNTS)
        scores = {"k100": vision[100], "k1000": vision[1000],
                  "reversal": 1-prices[t]/prices[t-5]}
        actual = prices[t+5]/prices[t]-1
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
