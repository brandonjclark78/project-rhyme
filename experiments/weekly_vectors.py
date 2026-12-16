"""Build the weekly study's daily chart library on one CPU runner per model."""
import argparse
import hashlib
import json
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile

import numpy as np
import pandas as pd

from experiments.alignment import BATCH, OUT, prepare, train
from experiments.deciles import REV, render
from experiments.holdout import SYMBOLS
from experiments.shuffle import SEEDS, audit_months

MODELS = {"original": None, "real": None, **{f"shuffle-{s}": s for s in SEEDS}}
DEST = Path("work/weekly-vectors")


def eligible(f):
    """Today's eligibility never depends on a future price."""
    good = (np.isfinite(f).all(axis=1) & (f > 0).all(axis=1)
            & (f.high >= f[["open", "close"]].max(axis=1))
            & (f.low <= f[["open", "close"]].min(axis=1)))
    close = np.isfinite(f.close) & (f.close > 0)
    return (close.rolling(39).sum().eq(39) & good.rolling(20).sum().eq(20)).to_numpy()


def panel():
    import exchange_calendars as xc
    days = xc.get_calendar("XNYS", start="1999-08-01", end="2004-02-01").sessions_in_range(
        "1999-09-01", "2004-01-15").tz_localize(None)
    bars, valid = [], []
    with ZipFile(OUT.parent/"stocks.zip") as z:
        for name in SYMBOLS:
            # prepare() already screened duplicate archive paths and sizes.
            path = next(p for p in z.namelist() if Path(p).name.lower() == name.lower()+".us.txt")
            with z.open(path) as stream:
                f = pd.read_csv(stream, parse_dates=["Date"], index_col="Date")
            f.columns = f.columns.str.lower()
            f = f.reindex(days)[["open","high","low","close","volume"]].astype(float)
            f["adj_close"] = f.close
            bars.append(f.to_records(index=False))
            valid.append(eligible(f))
    prices = np.stack(bars, axis=1)
    mask = np.column_stack(valid) & np.asarray((days.year >= 2000) & (days.year <= 2003))[:,None]
    return days.to_numpy(dtype="datetime64[D]"), prices, mask


def digest(data):
    return hashlib.sha256(data.tobytes()).hexdigest()


def encode(label):
    import torch
    from transformers import AutoImageProcessor, AutoModel
    start = perf_counter()
    DEST.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(2)
    prepare(monthly=True)
    df = pd.read_csv(OUT/"sample.csv")
    audit_months(df)
    name = "facebook/dinov2-small"
    proc = AutoImageProcessor.from_pretrained(name, revision=REV, use_fast=False)
    stats = {}
    if label == "original":
        model = AutoModel.from_pretrained(name, revision=REV, use_safetensors=True)
    else:
        model = train(OUT, MODELS[label])
        stats = json.loads((OUT/"metrics.json").read_text())
        model.save_pretrained(OUT/"checkpoint", safe_serialization=True)
        del model
        model = AutoModel.from_pretrained(OUT/"checkpoint", local_files_only=True)
    model.eval()

    @torch.inference_mode()
    def forward(images):
        x = proc(images=images, return_tensors="pt", do_resize=False, do_center_crop=False)
        return model(**x).last_hidden_state[:,0,:].numpy()

    charts = np.load(OUT/"charts.npy", mmap_mode="r")
    ids = np.flatnonzero(df.date.str.startswith("2000"))
    v = np.concatenate([forward(list(charts[b:b+BATCH])) for b in
                        range(int(ids[0]), len(charts), BATCH)])
    assert len(v) == len(ids) == 198 and np.isfinite(v).all()
    if label != "original":
        np.testing.assert_allclose(v, np.load(OUT/"aligned.npy"), atol=1e-6, rtol=1e-5)
    np.save(DEST/"validation.npy", v)
    days, bars, mask = panel()
    assert np.array_equal(days, np.unique(days))
    dates, firms = np.nonzero(mask)
    z = np.empty((len(dates),384), dtype=np.float32)
    for first in range(0, len(dates), BATCH):
        batch = slice(first,first+BATCH)
        z[batch] = forward([np.asarray(render(bars[i-38:i+1,j]))
                            for i,j in zip(dates[batch],firms[batch])])
        if first % 3200 == 0:
            print(label, first, len(dates), round(perf_counter()-start,1), flush=True)
    assert np.isfinite(z).all() and np.all(np.linalg.norm(z, axis=1)>0)
    np.save(DEST/"vectors.npy", z)
    np.savez(DEST/"panel.npz", days=days, close=bars["close"], mask=mask, symbols=SYMBOLS)
    manifest = dict(model=label, revision=REV, training=stats, rows=len(z),
                    dates=digest(days), bars=digest(bars), mask=digest(mask),
                    sample=hashlib.sha256((OUT/"sample.csv").read_bytes()).hexdigest(),
                    vectors=digest(z), seconds=perf_counter()-start)
    (DEST/"manifest.json").write_text(json.dumps(manifest, indent=2))
    print("COMPLETE", manifest, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("model", choices=MODELS)
    encode(parser.parse_args().model)
