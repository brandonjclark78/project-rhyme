"""Recheck archive percentiles with sorted arrays and binary search."""
from bisect import bisect_left, bisect_right
from pathlib import Path
import numpy as np
import pandas as pd

def verify():
    root=Path("results/archive-coverage")
    population=pd.concat([pd.read_csv(root/f"population-{y}.csv",float_precision="round_trip") for y in [2001,2002,2003]],ignore_index=True)
    selected=pd.read_csv(root/"selected.csv",float_precision="round_trip")
    weekly=pd.read_csv(root/"weekly.csv",float_precision="round_trip")
    inventory=pd.read_csv(root/"inventory.csv")
    assert inventory.symbol.is_unique and len(inventory)==7195
    assert not population.duplicated(["date","symbol"]).any()
    assert set(population.symbol)<=set(inventory.symbol)
    assert len(selected)==7093 and len(weekly)==143 and len(population)==50015
    assert not selected.duplicated(["date","symbol"]).any()
    old=pd.read_csv("results/liquidity/proxies.csv",float_precision="round_trip")
    merged=old.merge(population,on=["date","symbol"],suffixes=("_old",""),validate="one_to_one")
    assert len(merged)==len(old)
    np.testing.assert_allclose(merged[["amihud","dollars"]],merged[["amihud_old","dollars_old"]],rtol=1e-12)
    for day,part in selected.groupby("date"):
        pool=population[population.date==day]
        values=part.merge(pool,on=["date","symbol"],validate="one_to_one")
        for field,flag,hard in [("amihud","hard_amihud",True),("dollars","hard_dollars",False)]:
            ordered=sorted(pool[field])
            percent=[(bisect_left(ordered,x)+bisect_right(ordered,x))/(2*len(ordered))
                     for x in values[field]]
            np.testing.assert_allclose(percent,values[field+"_percentile"],rtol=0,atol=1e-14)
            expected=np.array(percent)>=.8 if hard else np.array(percent)<=.2
            np.testing.assert_array_equal(expected,values[flag])
        row=weekly[weekly.date==day].iloc[0]
        assert row.archive_names==len(pool) and row.selected==len(part)
        assert (part.archive_names==len(pool)).all()
        np.testing.assert_allclose(part[["hard_amihud","hard_dollars"]].mean(),
                                   row[["hard_amihud","hard_dollars"]].astype(float),atol=1e-14)
    print("Verified 50,015 archive observations and 7,093 selected percentiles across 143 dates")

if __name__=="__main__": verify()
