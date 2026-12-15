"""Small cross-sectional DINOv2-S experiment. See docs/twenty-stocks.md."""
import argparse
import hashlib
from pathlib import Path
import shutil
import time
import urllib.request
from zipfile import BadZipFile, ZipFile

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw

SYMBOLS = "AMZN BA CAT CSCO CVX DIS GE HD INTC JNJ JPM KO MCD NKE PEP PG UNH V WMT XOM".split()
SOURCE = "borismarjanovic/price-volume-data-for-all-us-stocks-etfs"
K = 1000
SHARDS = 10
START = 38  # The first 20-day chart needs 19 earlier closes for the moving average.
PANEL = Path("work/panel.npz")
REV = "ed25f3a31f01632728cabb09d1542f84ab7b0056"


def download(out):
    if out.exists():
        return
    for host in ("https://api.kaggle.com/v1", "https://www.kaggle.com/api/v1"):
        url = f"{host}/datasets/download/{SOURCE}"
        temp = out.with_suffix(".part")
        try:
            with urllib.request.urlopen(url, timeout=150) as response, temp.open("wb") as f:
                shutil.copyfileobj(response, f)
            with ZipFile(temp) as z:
                if not z.namelist():
                    raise ValueError("Empty archive")
            temp.replace(out)
            return
        except (OSError, ValueError, BadZipFile) as error:
            print("Download failed:", host, type(error).__name__)
            temp.unlink(missing_ok=True)
    raise RuntimeError("Supply the Kaggle archive locally at work/stocks.zip")


def prepare():
    import exchange_calendars as xc
    PANEL.parent.mkdir(exist_ok=True)
    archive = PANEL.with_name("stocks.zip")
    download(archive)
    days = xc.get_calendar("XNYS", start="2012-12-01", end="2017-02-01").sessions_in_range(
        "2013-01-01", "2017-01-13").tz_localize(None)
    data = {"dates": days.to_numpy(dtype="datetime64[D]")}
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
            if not np.isfinite(df.values).all() or (df <= 0).any().any():
                raise ValueError(f"{symbol}: missing or nonpositive bar, check {df[df.isna().any(axis=1)].index[:5]}")
            if ((df.high < df[["close", "open"]].max(axis=1)) |
                    (df.low > df[["close", "open"]].min(axis=1))).any():
                raise ValueError(f"{symbol}: inconsistent high or low")
            # Archive already adjusts all price fields. No second adjustment.
            df["adj_close"] = df.close
            data[symbol] = df.to_records(index=False)
            print("INPUT", symbol, hashlib.sha256(data[symbol].tobytes()).hexdigest())
    print("PANEL", len(days), days[0], days[-1], "stocks", len(SYMBOLS))
    np.savez(PANEL, **data)


def query_rows(dates):
    days = pd.DatetimeIndex(dates)
    weeks = days.to_period("W-FRI")
    idx = np.flatnonzero((weeks[1:] != weeks[:-1]) & (days[:-1].year >= 2014)
                         & (days[:-1].year <= 2016))
    assert len(idx) >= 150 and idx[-1]+5 < len(days)
    return idx


def render(rows):
    assert len(rows) == 39
    price = rows["adj_close"] / rows["adj_close"][-20]
    average = np.convolve(price, np.ones(20) / 20, mode="valid")
    scale = price[-20:] / rows["close"][-20:]
    o, h, low, c = [rows[k][-20:] * scale for k in ("open", "high", "low", "close")]
    v = rows["volume"][-20:]
    lower, upper = min(low.min(), average.min()), max(h.max(), average.max())
    def y(p):
        return round(165 - 155 * (p - lower) / max(upper - lower, 1e-10))
    image = Image.new("RGB", (224, 224), "white")
    pen = ImageDraw.Draw(image)
    line = []
    for i in range(20):
        x = 8 + 11 * i
        color = "green" if c[i] > o[i] else "red"
        pen.line((x, y(low[i]), x, y(h[i])), color, 2)
        pen.line((x-4, y(o[i]), x, y(o[i])), color, 2)
        pen.line((x, y(c[i]), x+4, y(c[i])), color, 2)
        pen.rectangle((x-3, 218-round(41*v[i]/v.max()), x+3, 218), color)
        line.append((x, y(average[i])))
    pen.line(line, "blue", 2)
    return image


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


def predict(t, vectors, prices, k=K):
    """Rank by exact cosine, tie-breaking by chart date then alphabetic ticker."""
    n = prices.shape[1]
    assert len(prices) == t+1 and len(vectors) == t-START+1
    eligible = vectors[:-5].reshape(-1, vectors.shape[-1])
    if len(eligible) < k or k <= 0:
        raise ValueError("Insufficient completed matches or invalid k")
    scores = vectors[-1] @ eligible.T
    ids = np.argsort(-scores, axis=1, kind="stable")[:, :k]
    day, firm = np.divmod(ids, n)
    day += START
    assert np.all(day+5 <= t)
    outcomes = prices[day+5, firm] / prices[day, firm] - 1
    # Cross-check the lookup against the flattened full outcome grid.
    grid = prices[START+5:] / prices[START:-5] - 1
    np.testing.assert_allclose(outcomes, grid.ravel()[ids])
    return outcomes.mean(axis=1), 1-prices[-1]/prices[-6], firm


def spread(signal, outcome, size=2):
    order = np.argsort(-signal, kind="stable")
    high, low = order[:size], order[-size:]
    return 100*(outcome[high].mean()-outcome[low].mean()), high, low


def evaluate():
    with np.load(PANEL, allow_pickle=False) as panel:
        dates = panel["dates"]
        prices = np.column_stack([panel[s]["close"] for s in SYMBOLS])
    qs = query_rows(dates)
    vectors = np.stack([np.load(PANEL.with_name(s+".npy"), allow_pickle=False)
                        for s in SYMBOLS], axis=1)
    assert vectors.shape == (qs[-1]-START+1, 20, 384)
    np.testing.assert_allclose(np.linalg.norm(vectors, axis=2), 1., atol=1e-5)
    print("SHAPE", vectors.shape, "overlaps", int((np.diff(qs)<5).sum()))
    weekly, audit = [], []
    for t in qs:
        signal, reverse, firm = predict(t, vectors[:t-START+1], prices[:t+1])
        actual = prices[t+5]/prices[t]-1
        cross = float(np.mean(firm != np.arange(len(SYMBOLS))[:, None]))
        row = {"date":str(dates[t]), "end":str(dates[t+5]), "cross":round(cross,6)}
        for name, forecast in [("vision", signal), ("reversal", reverse)]:
            gap, hi, lo = spread(forecast, actual)
            row[name] = round(float(gap), 9)
            row[name+"_top"] = "+".join(SYMBOLS[i] for i in hi)
            row[name+"_bottom"] = "+".join(SYMBOLS[i] for i in lo)
            row[name+"_rho"] = round(float(pd.Series(forecast).rank().corr(pd.Series(actual).rank())),9)
        weekly.append(row)
        for i, symbol in enumerate(SYMBOLS):
            audit.append((row["date"], row["end"], symbol, signal[i], reverse[i], actual[i]))
    frame = pd.DataFrame(weekly)
    frame.to_csv("work/weekly.csv", index=False)
    pd.DataFrame(audit, columns=["date","end","symbol","vision","reversal","actual"]).to_csv(
        "work/audit.csv", index=False)
    for line in frame.to_csv(index=False).splitlines():
        print("WEEK", line)
    for label in ["2014","2015","2016","all"]:
        f = frame if label=="all" else frame[frame.date.str.startswith(label)]
        print("RESULT", label, len(f), "vision reversal means, wins and rank correlations",
              *[(round(float(f[m].mean()),6), int((f[m]>0).sum()), round(float(f[m+"_rho"].mean()),6))
                for m in ("vision","reversal")])
    print("SUMMARY", "other stock fraction", frame.cross.mean(), "vision wins vs reversal",
          int((frame.vision>frame.reversal).sum()), "paired mean pp", (frame.vision-frame.reversal).mean())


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
