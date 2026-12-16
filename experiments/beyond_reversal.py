"""Exploratory follow-up using only PR 18's stored forecasts."""
from pathlib import Path

import numpy as np
import pandas as pd

VISION = ["real", "original", "shuffle-101", "shuffle-202", "shuffle-303"]
METRICS = ["partial", "blend_gain", "overlap"]


def partial(x, y, r):
    """Inputs are already ranks. Regress both on the same intercept and reversal."""
    design = np.column_stack([np.ones(len(r)), r])
    xy = np.column_stack([x, y])
    residuals = xy - design @ np.linalg.lstsq(design, xy, rcond=None)[0]
    if (np.linalg.norm(residuals, axis=0) < 1e-10).any():
        raise ValueError("Undefined partial correlation")
    return np.corrcoef(residuals.T)[0, 1]


def combine(frame):
    # Never use outcome availability in computing the forecasts.
    ranks = frame[VISION+["reversal"]].rank(method="average")
    return ranks[VISION].add(ranks.reversal, axis=0) / 2


def weekly(root):
    def read(name):
        return pd.read_csv(root/(name+".csv"), float_precision="round_trip")
    weeks = read("weeks")
    data = pd.concat([read(f"forecasts-{y}") for y in range(2001,2004)], ignore_index=True)
    assert not data.duplicated(["date","symbol"]).any()
    kept = weeks[weeks.reason.isna()].set_index("date")
    assert kept.index.is_unique and kept.index.is_monotonic_increasing
    assert len(kept) == 143 and kept.scored.sum() == 7086
    rows = []
    for day, previous in kept.iterrows():
        frame = data[data.date == day]
        assert len(frame) == previous.queries and np.isfinite(frame[VISION+["reversal"]]).all().all()
        blends = combine(frame)
        ok = frame.actual.notna()
        assert ok.sum() == previous.scored
        ranks = frame.loc[ok,VISION+["reversal","actual"]].rank()
        base = ranks.corrwith(ranks.actual)
        for name in VISION+["reversal"]:
            np.testing.assert_allclose(base[name],previous[name],rtol=0,atol=1e-12)
        for name in VISION:
            combined = blends.loc[ok,name].rank().corr(ranks.actual)
            rows.append(dict(date=day,model=name,stocks=int(ok.sum()),
                             reversal=base.reversal,blend=combined,
                             partial=partial(ranks[name],ranks.actual,ranks.reversal),
                             blend_gain=combined-base.reversal,
                             overlap=ranks[name].corr(ranks.reversal)))
    result = pd.DataFrame(rows)
    if not np.isfinite(result[METRICS].values).all():
        raise ValueError("Undefined weekly measure")
    return result


def summarize(rows):
    n = rows.date.nunique()
    starts = np.random.default_rng(42).integers(n,size=(10000,(n+3)//4))
    draws = ((starts[:,:,None]+np.arange(4))%n).reshape(10000,-1)[:,:n]
    output = []
    for metric in METRICS:
        wide = rows.pivot(index="date", columns="model", values=metric)[VISION]
        assert wide.notna().all().all()
        wide["mean_shuffle"] = wide[VISION[2:]].mean(axis=1)
        for name in ["original",*VISION[2:],"mean_shuffle"]:
            wide["real_minus_"+name] = wide.real - wide[name]
        for name, series in wide.items():
            lo, hi = np.quantile(series.to_numpy()[draws].mean(axis=1),[.025,.975])
            years = series.groupby(series.index.str[:4]).mean().to_dict()
            output.append(dict(metric=metric,comparison=name,mean=series.mean(),
                               lower=lo,upper=hi,**years))
    return pd.DataFrame(output)


if __name__ == "__main__":
    rows = weekly(Path("results/weekly-study"))
    summary = summarize(rows)
    rows.to_csv("results/reversal-weekly.csv",index=False,float_format="%.12g")
    summary.to_csv("results/reversal-summary.csv",index=False,float_format="%.12g")
    print(summary.to_string(index=False))
    print(rows.groupby("model")[["reversal","blend"]].mean())
