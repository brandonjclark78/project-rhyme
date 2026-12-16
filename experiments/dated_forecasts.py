"""Replay PR 15's validation vectors with an expanding, dated library."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from experiments.shuffle import SEEDS, audit_months, compare


def predict(frame, vectors, day, k=10):
    """The caller provides rows and vectors in the same sample order."""
    query = np.flatnonzero(frame.date == day)
    past = np.flatnonzero((frame.date < day) & (frame.end <= day))
    if not len(query) or k < 1 or len(past) < k:
        raise ValueError("Missing query or too few completed outcomes")

    def unit(ids):
        x = vectors[ids].astype(np.float64)
        norm = np.linalg.norm(x, axis=1, keepdims=True)
        if not np.isfinite(norm).all() or (norm == 0).any():
            raise ValueError("Invalid vector")
        return x / norm

    cosine = unit(query) @ unit(past).T
    order = np.argsort(-cosine, axis=1, kind="stable")[:, :k]
    matches = past[order]
    known = frame.iloc[matches.ravel()]
    returns = known.return5.to_numpy().reshape(matches.shape)
    if not np.isfinite(returns).all():
        raise ValueError("Missing historical return")
    forecast = frame.iloc[query][["date", "symbol"]].reset_index(drop=True)
    forecast["forecast"] = returns.mean(axis=1)
    forecast["available"] = len(past)
    forecast["matches"] = [
        "|".join(f"{frame.date.iat[j]}:{frame.symbol.iat[j]}" for j in row)
        for row in matches
    ]
    return forecast


def score(forecast, actual):
    # Outcomes are joined only after retrieval, by date and ticker.
    joined = forecast[["date", "symbol", "forecast"]].merge(actual[["date", "symbol", "return5"]], how="left",
                            on=["date", "symbol"], validate="one_to_one")
    ranks = joined[["forecast", "return5"]].rank(method="average")
    if ranks.isna().any().any() or ranks.nunique().min() < 2:
        raise ValueError("Undefined rank correlation")
    return ranks.forecast.corr(ranks.return5)


def run(root, output):
    sample = pd.read_csv(root/"sample.csv")
    audit_months(sample)
    compare(root)  # check labels, initial vectors and model identities
    frame = sample[sample.date.str.startswith("2000")].reset_index(drop=True)
    models = {"original": root/"original.npy", "real": root/"aligned.npy"}
    models.update({f"shuffle-{s}": root/f"shuffle-{s}"/"aligned.npy" for s in SEEDS})
    predictions, scores = [], []
    for model, path in models.items():
        vectors = np.load(path, allow_pickle=False)
        for day in sorted(frame.date.unique())[1:]:
            part = predict(frame, vectors, day)
            part.insert(0, "model", model)
            scores.append((model, day, len(part), part.available.iat[0], score(part, frame)))
            predictions.append(part)
    results = pd.DataFrame(scores, columns=["model", "date", "queries", "available", "spearman"])
    output.mkdir(parents=True, exist_ok=True)
    results.to_csv(output/"dated-scores.csv", index=False, float_format="%.9f")
    pd.concat(predictions).to_csv(output/"dated-forecasts.csv", index=False, float_format="%.17g")
    frame[["date","symbol","end","return5"]].to_csv(
        output/"dated-outcomes.csv", index=False, float_format="%.17g")
    print(results.pivot(index="date", columns="model", values="spearman"))
    print(results.groupby("model").spearman.mean())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("work/alignment"))
    parser.add_argument("--output", type=Path, default=Path("results"))
    args = parser.parse_args()
    run(args.root, args.output)
