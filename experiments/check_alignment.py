"""Independently check the benchmark's labels and KL with NumPy, without torch."""
import json
from pathlib import Path

import numpy as np
import pandas as pd


def distribution(logits):
    # Shape is (number of queries, number of OTHER validation examples).
    weights = np.exp(logits - logits.max(axis=1, keepdims=True))
    return weights / weights.sum(axis=1, keepdims=True)


def diagnostic(labels, vectors):
    n = len(labels)
    other = ~np.eye(n, dtype=bool)
    def exclude(x):
        return x[other].reshape(n, n-1)
    distances = exclude(abs(labels[:,None]-labels[None,:]))
    p = distribution(-distances / 0.10)
    unit = vectors / np.linalg.norm(vectors, axis=1, keepdims=True)
    sims = exclude(unit @ unit.T)
    q = distribution(sims / 0.07)
    kl = np.sum(p*np.log(p/q), axis=1)
    uniform = np.sum(p*np.log(p*(n-1)), axis=1)
    ids = np.argsort(-sims, kind="stable", axis=1)[:,:10]
    return pd.DataFrame(dict(loss=kl, uniform=uniform,
                             top10_gap=np.take_along_axis(distances, ids, axis=1).mean(axis=1),
                             all_gap=distances.mean(axis=1), cosine=sims.mean(axis=1),
                             cosine_sd=sims.std(axis=1)))


def check(root):
    df = pd.read_csv(root/"sample.csv")
    meta = json.loads((root/"metrics.json").read_text())
    log = pd.read_csv(root/"training.csv")
    coverage = pd.read_csv(root/"coverage.csv")
    assert not df.duplicated(["symbol","date"]).any()
    assert df.date.str[:4].equals(df.end.str[:4]) and (df.date < df.end).all()
    assert set(df.date.str[:4].astype(int)) == set(range(1993,2001))
    count = "sampled_rows" if "sampled_rows" in coverage else "quarterly_rows"
    assert len(df) == coverage[count].sum() == meta["train"]+meta["validation"]
    assert len(log) == meta["steps"] and log.batch.sum() == meta["train"]
    assert (log.grad_norm>0).all() and np.isfinite(log.values).all()
    for _, group in df.groupby("date"):
        x = group.return5.to_numpy()
        ranks = ((x[:,None] > x).sum(axis=1) + ((x[:,None] == x).sum(axis=1)-1)/2)/(len(x)-1)
        np.testing.assert_allclose(ranks, group["rank"], atol=1e-12)
    val = df[df.date.str.startswith("2000")].reset_index(drop=True)
    assert len(val) == meta["validation"] and val.date.nunique()==4
    print("Sample by year", df.groupby(df.date.str[:4]).size().to_dict())
    print("Daily eligible rows including 2000", coverage.daily_rows.sum())
    print("Median and peak gradient", log.grad_norm.median(), log.grad_norm.max())
    print("Run", meta)
    outputs = []
    for model, field in (("original","before"),("aligned","after")):
        v = np.load(root/(model+".npy"), allow_pickle=False).astype(float)
        assert v.shape == (len(val),384) and np.isfinite(v).all()
        d = diagnostic(val["rank"].to_numpy(), v)
        np.testing.assert_allclose(d.loss.mean(), meta[field], rtol=1e-5, atol=1e-6)
        print(model, d.mean().round(7).to_dict())
        d.insert(0,"model",model)
        d.insert(1,"date",val.date)
        d.insert(2,"symbol",val.symbol)
        outputs.append(d)
    details = pd.concat(outputs, ignore_index=True)
    by_date = details.groupby(["model","date"]).mean(numeric_only=True)
    print(by_date.round(6).to_string())
    by_date.to_csv(root/"validation.csv", float_format="%.9f")


if __name__ == "__main__":
    check(Path("work/alignment"))
