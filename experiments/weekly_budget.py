"""Size the proposed run without opening any evaluation prices or returns."""
import argparse
import json
from pathlib import Path
from statistics import median
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]


def estimate(runs):
    if [r["shuffle_seed"] for r in runs] != [None, 101, 202, 303]:
        raise ValueError("Expected the four monthly runs")
    models = len(runs) + 1
    charts = 50 * 252 * 4  # 2000 library plus three score years, planning estimate
    passes = charts * models
    train = sum(r["training_seconds"] for r in runs)
    encode = passes * (1261 / 19400)  # measured render + inference, research log
    per_job = encode / models + max(r["training_seconds"] for r in runs)
    modal_hour = 3600 * (0.000150 + 2 * 0.0000131 + 8 * 0.00000222)
    return dict(charts=charts, passes=passes, vector_MiB=passes * 384 * 4 / 2**20,
                training_minutes=train / 60, encoding_minutes=encode / 60,
                training_plus_encoding_worker_hours=(train + encode) / 3600,
                longest_job_minutes=per_job / 60,
                modal_USD_per_hour=modal_hour)


def benchmark():
    import numpy as np
    rng = np.random.default_rng(42)
    x = rng.standard_normal((50400, 384), dtype=np.float32)
    x /= np.linalg.norm(x, axis=1, keepdims=True)
    for count in (12600, 31500, 50400):
        elapsed = []
        for _ in range(6):
            start = perf_counter()
            sim = x[-50:] @ x[:count].T
            np.argsort(-sim, axis=1, kind="stable")[:, :1000]
            elapsed.append(perf_counter() - start)
        print(count, "rows, seconds per 50 queries", round(median(elapsed[1:]), 4))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()
    runs = json.loads((ROOT/"results/monthly-runs.json").read_text())
    print(json.dumps(estimate(runs), indent=2))
    if args.benchmark:
        benchmark()
