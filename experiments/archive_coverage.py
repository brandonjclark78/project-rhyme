"""Same-date liquidity percentiles within the public archive, without forecasts."""
import hashlib
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd
import exchange_calendars as xc
from experiments.deciles import download

OUT=Path("results/archive-coverage")


def percentile(values, query):
    return ((values<query).sum()+.5*(values==query).sum())/len(values)


def run():
    sample=pd.read_csv("results/liquidity/proxies.csv",float_precision="round_trip")
    dates=sorted(sample.date.unique())
    days=xc.get_calendar("XNYS",start="2000-10-01",end="2004-02-01").sessions_in_range(
        "2000-11-01","2003-12-31").tz_localize(None)
    positions=days.get_indexer(pd.to_datetime(dates))
    assert (positions>=20).all() and len(dates)==143
    archive=Path("work/stocks.zip")
    archive.parent.mkdir(exist_ok=True)
    download(archive)
    records,inventory=[],[]
    with ZipFile(archive) as z:
        paths={}
        for name in z.namelist():
            parts=[p.lower() for p in Path(name).parts]
            if name.lower().endswith(".us.txt") and "stocks" in parts and "etfs" not in parts:
                paths.setdefault(Path(name).name[:-7].upper(),[]).append(name)
        assert len(paths)>1000, "Check archive folder structure"
        for index,(symbol,copies) in enumerate(sorted(paths.items())):
            assert all(z.getinfo(p).file_size<20000000 for p in copies)
            raw=z.read(copies[0])
            checksum=hashlib.sha256(raw).hexdigest()
            assert all(hashlib.sha256(z.read(p)).hexdigest()==checksum for p in copies)
            inventory.append((symbol,copies[0],len(copies),checksum))
            import io
            if not raw.strip(): continue
            table=pd.read_csv(io.BytesIO(raw))
            if table.empty: continue
            table.columns=table.columns.str.lower()
            table["date"]=pd.to_datetime(table.date)
            assert not table.date.duplicated().any()
            f=table.set_index("date").reindex(days)
            c,v=f.close.to_numpy(),f.volume.to_numpy()
            for day,t in zip(dates,positions):
                prices=c[t-20:t+1]
                volume=v[t-19:t+1]
                if not (np.isfinite(prices).all() and np.isfinite(volume).all()
                        and (prices>0).all() and (volume>0).all()): continue
                dollars=prices[1:]*volume
                a=(np.abs(prices[1:]/prices[:-1]-1)*1e6/dollars).mean()
                records.append((day,symbol,a,dollars.mean()))
            if index%1000==0: print("Read",index,len(paths),flush=True)
    population=pd.DataFrame(records,columns=["date","symbol","amihud","dollars"])
    selected=sample.merge(population,on=["date","symbol"],how="left",suffixes=("_old",""),
                          validate="one_to_one")
    np.testing.assert_allclose(selected[["amihud","dollars"]],
                               selected[["amihud_old","dollars_old"]],rtol=1e-12)
    ranks=[]
    weekly=[]
    for day in dates:
        allrows=population[population.date==day]
        group=selected[selected.date==day]
        for row in group.itertuples():
            a=percentile(allrows.amihud.to_numpy(),row.amihud)
            d=percentile(allrows.dollars.to_numpy(),row.dollars)
            ranks.append((day,row.symbol,len(allrows),a,d,a>=.8,d<=.2))
        part=ranks[-len(group):]
        weekly.append((day,len(allrows),len(group),np.mean([r[5] for r in part]),
                       np.mean([r[6] for r in part])))
    tables=dict(population=population,inventory=pd.DataFrame(inventory,columns=["symbol","path","copies","sha256"]),
                selected=pd.DataFrame(ranks,columns=["date","symbol","archive_names","amihud_percentile",
                                                    "dollars_percentile","hard_amihud","hard_dollars"]),
                weekly=pd.DataFrame(weekly,columns=["date","archive_names","selected","hard_amihud","hard_dollars"]))
    OUT.mkdir(parents=True,exist_ok=True)
    for name,df in tables.items():df.to_csv(OUT/(name+".csv"),index=False,float_format="%.17g")
    print("Inventory",len(paths),"stock dates",len(population))
    print(tables["selected"].describe().to_string())
    print("Hardest fifth shares",tables["selected"][["hard_amihud","hard_dollars"]].mean().to_dict())
    print("Weekly",tables["weekly"].describe().to_string())


if __name__=="__main__": run()
