"""Compare true training outcomes with three fixed within-date permutations."""
import json

import numpy as np
import pandas as pd

from experiments.alignment import OUT, prepare, train, training_labels
from experiments.check_alignment import check, diagnostic

SEEDS = (101, 202, 303)


def compare(root):
    check(root)
    df = pd.read_csv(root/"sample.csv")
    val = df.date.str.startswith("2000")
    ranks = df.loc[val, "rank"].to_numpy()
    initial = np.load(root/"original.npy")
    schedule = pd.read_csv(root/"training.csv")[["step","batch","lr"]]
    records = []

    def score(name, vectors, expected):
        assert vectors.shape == (len(ranks),384) and np.isfinite(vectors).all()
        d = diagnostic(ranks, vectors.astype(float))
        np.testing.assert_allclose(d.loss.mean(), expected, atol=1e-6, rtol=1e-5)
        d.insert(0, "model", name)
        d.insert(1, "date", df.loc[val,"date"].to_numpy())
        records.append(d)

    for seed in (None, *SEEDS):
        name = "real" if seed is None else f"shuffle-{seed}"
        path = root if seed is None else root/name
        metrics = json.loads((path/"metrics.json").read_text())
        assert metrics["shuffle_seed"] == seed
        labels = np.load(path/"labels.npy")
        np.testing.assert_array_equal(labels, training_labels(df, seed))
        np.testing.assert_array_equal(labels[val], ranks)
        for ids in df.groupby("date").indices.values():
            np.testing.assert_array_equal(sorted(labels[ids]), sorted(df["rank"].iloc[ids]))
        np.testing.assert_array_equal(np.load(path/"original.npy"), initial)
        log = pd.read_csv(path/"training.csv")
        pd.testing.assert_frame_equal(log[schedule.columns], schedule)
        assert (log.grad_norm > 0).all() and np.isfinite(log.values).all()
        if seed is None:
            score("original", initial, metrics["before"])
        score(name, np.load(path/"aligned.npy"), metrics["after"])

    data = pd.concat(records, ignore_index=True)
    for keys, filename in [(["model"], "comparison"), (["model","date"], "by-date")]:
        result = data.groupby(keys, sort=False).mean(numeric_only=True)
        result.to_csv(root/(filename+".csv"), float_format="%.9f")
        print(result.round(8).to_string(), flush=True)


if __name__ == "__main__":
    prepare()
    train()
    for seed in SEEDS:
        print("Shuffle", seed, flush=True)
        train(OUT/f"shuffle-{seed}", seed)
    compare(OUT)
