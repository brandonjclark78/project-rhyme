"""Audit exported forecasts without model weights. Requires Python 3.12+."""
import csv
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path


def check(root):
    def rows(name):
        with (root/f"dated-{name}.csv").open(newline="") as handle:
            return list(csv.DictReader(handle))

    outcomes = rows("outcomes")
    bank = {r["date"]+":"+r["symbol"]: r for r in outcomes}
    assert len(outcomes) == len(bank) == 198
    assert all(r["date"] < r["end"] for r in outcomes)
    scores = rows("scores")
    groups = defaultdict(dict)
    for row in rows("forecasts"):
        day = row["date"]
        pool = {key for key, r in bank.items() if r["date"] < day and r["end"] <= day}
        ids = row["matches"].split("|")
        assert len(ids) == len(set(ids)) == 10 and set(ids) <= pool
        assert len(pool) == int(row["available"])
        value = float(row["forecast"])
        expected = statistics.mean(float(bank[i]["return5"]) for i in ids)
        assert math.isclose(value, expected, rel_tol=0, abs_tol=1e-15)
        key = day+":"+row["symbol"]
        group = groups[row["model"], day]
        assert key not in group
        group[key] = (value, float(bank[key]["return5"]))

    days = sorted({r["date"] for r in outcomes})[1:]
    models = ["original", "real", "shuffle-101", "shuffle-202", "shuffle-303"]
    expected = {(m,d) for m in models for d in days}
    assert len(scores) == len(expected) == 15
    assert set(groups) == {(r["model"],r["date"]) for r in scores} == expected
    for row in scores:
        day = row["date"]
        data = groups[row["model"], day]
        assert set(data) == {key for key, r in bank.items() if r["date"] == day}
        assert len(data) == int(row["queries"])
        assert int(row["available"]) == sum(r["end"] <= day for r in outcomes)
        rho = statistics.correlation(*zip(*data.values()), method="ranked")
        assert abs(rho - float(row["spearman"])) < 1e-9
    print("Verified", sum(map(len, groups.values())), "forecasts and", len(scores), "scores")


if __name__ == "__main__":
    check(Path(sys.argv[1]) if len(sys.argv) > 1 else Path("results"))
