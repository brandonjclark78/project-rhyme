"""Check weekly sorts and paired intervals from saved inputs, without pandas."""
import csv
import math
import statistics as st
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path("results/liquidity")
BASE = Path("results/weekly-study")


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def groups(rows, field):
    ordered = sorted(rows,key=lambda r:(float(r[field]),r["symbol"]))
    out = [[] for _ in range(5)]
    for i,r in enumerate(ordered):
        out[(10*i+5)//(2*len(rows))].append(r)
    return out


def verify():
    weeks = {r["date"]:int(r["queries"]) for r in read(BASE/"weeks.csv") if not r["reason"]}
    numeric = {(r["date"],r["symbol"]):r["numeric"] for r in read(Path("results/numeric/forecasts.csv"))}
    inputs = {(r["date"],r["symbol"]):r for r in read(ROOT/"proxies.csv")}
    assert len(weeks)==143 and len(inputs)==sum(weeks.values())
    days = defaultdict(list)
    for year in range(2001,2004):
        for r in read(BASE/f"forecasts-{year}.csv"):
            if r["date"] in weeks:
                key = (r["date"],r["symbol"])
                days[key[0]].append(dict(r,**{"numeric":numeric[key],"amihud":inputs[key]["amihud"],
                                             "dollars":inputs[key]["dollars"]}))
    weekly = {(r["proxy"],r["model"],r["date"]):r for r in read(ROOT/"weekly.csv")}
    grids = {(r["proxy"],r["model"],int(r["group"]),int(r["rank"])):r for r in read(ROOT/"grids.csv")}
    summary = read(ROOT/"summary.csv")
    assert len(summary)==8 and len(weekly)==1144 and len(grids)==200
    for result in summary:
        proxy,model = result["proxy"],result["model"]
        retained, raw, empty = [],[],0
        for day in weeks:
            assert len(days[day]) == weeks[day]
            cells = []
            for bucket in groups(days[day],proxy):
                row = []
                for names in groups(bucket,model):
                    values = [float(r["actual"]) for r in names if r["actual"]]
                    row.append(st.mean(values) if values else np.nan)
                    empty += int(not values)
                cells.append(row)
            cells = np.array(cells)
            spread = cells[:,4]-cells[:,0]
            old = weekly[proxy,model,day]
            np.testing.assert_allclose(spread,[float(old[f"q{i}"] or "nan") for i in range(1,6)],atol=1e-13)
            if np.isfinite(spread).all():
                raw.append(cells)
                retained.append(spread)
        n = len(retained)
        assert n==int(result["weeks"]) and empty==int(result["empty"])
        matrix = np.nanmean(raw,axis=0)*52
        for i,j in np.ndindex(5,5):
            assert abs(matrix[i,j]-float(grids[proxy,model,i+1,j+1]["annual"]))<1e-11
        data = np.array(retained)
        np.testing.assert_allclose(data.mean(axis=0)*52,[float(result[f"q{i}"]) for i in range(1,6)],atol=1e-12)
        delta = (data[:,-1]-data[:,0])*52*(1 if proxy=="amihud" else -1)
        starts = np.random.default_rng(42).integers(n,size=(10000,(n+3)//4))
        counts = np.zeros((10000,n),dtype=int)
        for i in range(4):
            np.add.at(counts,(np.arange(10000)[:,None],(starts[:,:len(range(i,n,4))]+i)%n),1)
        np.testing.assert_allclose([delta.mean(),*np.percentile(counts@delta/n,[2.5,97.5])],
            [float(result[k]) for k in ("hard_minus_easy","lower","upper")],atol=1e-12)
    print("Verified all 1,144 weekly sorts, 200 portfolio cells and eight paired intervals")


if __name__=="__main__":
    verify()
