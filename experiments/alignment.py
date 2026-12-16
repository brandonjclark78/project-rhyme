"""Small return-rank alignment benchmark. No post-2000 observations are scored."""
import hashlib
import json
import math
from pathlib import Path
import resource
from time import perf_counter
from zipfile import ZipFile

import numpy as np
import pandas as pd

from experiments.deciles import REV, download, render
from experiments.holdout import SYMBOLS

OUT = Path("work/alignment")
SEED, BATCH = 42, 32
RANK_TEMP, IMAGE_TEMP, PEAK_LR = 0.10, 0.07, 1e-5


def split_dates(days, monthly=False):
    # First open session on or after the 15th in each selected month.
    for year in range(1993, 2001):
        months = range(1, 13) if monthly and year < 2000 else (2, 5, 8, 11)
        for month in months:
            t = int(days.searchsorted(pd.Timestamp(year, month, 15)))
            assert t >= 38 and days[t].month == month and days[t+5].year == year
            yield t


def ranks(returns):
    if len(returns) < 2 or not np.isfinite(returns).all():
        raise ValueError("At least two finite outcomes required")
    return ((pd.Series(returns).rank(method="average") - 1) / (len(returns)-1)).to_numpy()


def prepare(monthly=False):
    import exchange_calendars as xc
    OUT.mkdir(parents=True, exist_ok=True)
    archive = OUT.parent / "stocks.zip"
    download(archive)
    days = xc.get_calendar("XNYS", start="1992-09-01", end="2001-01-31").sessions_in_range(
        "1992-10-01", "2000-12-31").tz_localize(None)
    samples = list(split_dates(days, monthly))
    # If the target is unusable, choose the closest eligible date in its
    # quarter by coverage alone. Prefer the earlier date for equal distances.
    # Monthly training must stay inside its target month.
    period = {t: "M" if monthly and days[t].year < 2000 else "Q" for t in samples}
    options = {t: sorted((i for i in range(max(38, t-40), min(t+41, len(days)-5))
                         if days[i].to_period(period[t])==days[t].to_period(period[t])
                         and days[i+5].year==days[t].year),
                        key=lambda i: (abs(i-t), i)) for t in samples}
    tables, masks = {}, {}
    coverage = []
    with ZipFile(archive) as z:
        for name in SYMBOLS:
            paths = [p for p in z.namelist() if Path(p).name.lower() == name.lower()+".us.txt"]
            if not paths or any(z.getinfo(p).file_size > 20000000 for p in paths):
                raise ValueError(f"Check archive entry for {name}")
            if len(paths)>1 and len({hashlib.sha256(z.read(p)).digest() for p in paths}) != 1:
                raise ValueError(f"Conflicting archive copies for {name}")
            with z.open(paths[0]) as f:
                table = pd.read_csv(f, parse_dates=["Date"], index_col="Date")
            if table.index.has_duplicates:
                raise ValueError(f"Duplicate dates for {name}")
            table.columns = table.columns.str.lower()
            f = table.reindex(days)[["open","high","low","close","volume"]].astype(float)
            f["adj_close"] = f.close
            valid_bar = (np.isfinite(f).all(axis=1) & (f>0).all(axis=1)
                         & (f.high >= f[["open","close"]].max(axis=1))
                         & (f.low <= f[["open","close"]].min(axis=1)))
            positive_close = np.isfinite(f.close) & (f.close>0)
            valid = (valid_bar.rolling(20).sum().eq(20)
                     & positive_close.rolling(39).sum().eq(39)
                     & positive_close.rolling(6).sum().shift(-5).eq(6))
            tables[name] = f
            masks[name] = valid.to_numpy()
    counts = np.stack(list(masks.values())).sum(axis=0)
    selected = []
    for t in samples:
        i = next((i for i in options[t] if counts[i] >= 10), None)
        if i is None and monthly and days[t].to_period("M") == pd.Period("1999-12", freq="M"):
            print("SKIP 1999-12, maximum eligible", int(counts[options[t]].max()), flush=True)
            continue
        if i is None:
            raise ValueError(f"No viable date near {days[t]}: maximum {counts[options[t]].max()}")
        print("COVER", days[t].date(), int(counts[t]), "used", days[i].date(), int(counts[i]), flush=True)
        selected.append(i)
    records = {i: [] for i in selected}
    for name, f in tables.items():
        valid = masks[name]
        for t in selected:
            if valid[t]:
                rows = f.iloc[t-38:t+1].to_records(index=False)
                records[t].append((name, f.close.iloc[t+5]/f.close.iloc[t]-1, rows))
        coverage.append((name, int(valid[selected].sum()), int(valid[days.year>=1993].sum()),
                         hashlib.sha256(f.to_numpy().tobytes()).hexdigest()))
    pd.DataFrame(coverage, columns=["symbol","sampled_rows" if monthly else "quarterly_rows","daily_rows","sha256"]).to_csv(
        OUT/"coverage.csv", index=False)
    images, metadata = [], []
    for t, items in records.items():
        if len(items)<10:
            raise ValueError(f"Too few eligible stocks on {days[t]}")
        labels = ranks([item[1] for item in items])
        for (name, ret, bars), rank in zip(items, labels):
            images.append(np.asarray(render(bars)))
            metadata.append((name, str(days[t].date()), str(days[t+5].date()), ret, rank))
    df = pd.DataFrame(metadata, columns=["symbol","date","end","return5","rank"])
    df.to_csv(OUT/"sample.csv", index=False)
    np.save(OUT/"charts.npy", np.stack(images))
    print("COVERAGE", len(df), "sampled rows,", sum(x[2] for x in coverage), "daily eligible", flush=True)
    print(df.groupby("date").size().to_string(), flush=True)


def alignment(z, u, rank_temp=RANK_TEMP, image_temp=IMAGE_TEMP):
    """Equations 5–8. Physically remove the diagonal before either softmax."""
    import torch
    from torch.nn import functional as F
    n = len(u)
    if n < 2 or len(z) != n or rank_temp <= 0 or image_temp <= 0:
        raise ValueError("Invalid batch or temperature")
    keep = ~torch.eye(n, dtype=torch.bool, device=z.device)
    unit = F.normalize(z, dim=1)
    target = -torch.abs(u[:,None]-u[None,:])[keep].reshape(n,n-1) / rank_temp
    model = (unit @ unit.T)[keep].reshape(n,n-1) / image_temp
    return F.kl_div(model.log_softmax(1), target.softmax(1), reduction="batchmean")


def batches(indices, seed):
    shuffled = np.random.default_rng(seed).permutation(indices)
    return np.array_split(shuffled, math.ceil(len(shuffled)/BATCH))


def training_labels(df, shuffle_seed=None):
    labels = df["rank"].to_numpy(copy=True)
    if shuffle_seed is not None:
        rng = np.random.default_rng(shuffle_seed)
        for ids in df.groupby("date", sort=True).indices.values():
            if (df.end.iloc[ids] < "2000-01-01").all():
                labels[ids] = rng.permutation(labels[ids])
    return labels


def train(out=OUT, shuffle_seed=None):
    out.mkdir(parents=True, exist_ok=True)
    import torch
    from transformers import AutoImageProcessor, AutoModel
    torch.manual_seed(SEED)
    torch.set_num_threads(2)
    name = "facebook/dinov2-small"
    device = "cuda" if torch.cuda.is_available() else "cpu"
    processor = AutoImageProcessor.from_pretrained(name, revision=REV, use_fast=False)
    model = AutoModel.from_pretrained(name, revision=REV, use_safetensors=True).to(device)
    df = pd.read_csv(OUT/"sample.csv")
    images = np.load(OUT/"charts.npy", mmap_mode="r", allow_pickle=False)
    train_ids = np.flatnonzero(df.end < "2000-01-01")
    val_ids = np.flatnonzero(df.date >= "2000-01-01")
    assert len(train_ids)+len(val_ids)==len(images) and df.end.max() < "2001-01-01"
    grouped = batches(train_ids, SEED)
    assert all(df.date.iloc[b].nunique()>1 for b in grouped)
    assert np.array_equal(np.sort(np.concatenate(grouped)),train_ids)
    labels = training_labels(df, shuffle_seed)
    np.testing.assert_array_equal(labels[val_ids], df["rank"].to_numpy()[val_ids])
    np.save(out/"labels.npy", labels)
    y = torch.tensor(labels, dtype=torch.float32, device=device)
    optim = torch.optim.AdamW(model.parameters(), lr=PEAK_LR, weight_decay=0.01)
    assert all(p.requires_grad for p in model.parameters())
    steps = len(grouped)
    warm = math.ceil(0.1*steps)

    def forward(ids):
        x = processor(images=list(images[ids]), return_tensors="pt",
                      do_resize=False, do_center_crop=False).to(device)
        return model(**x).last_hidden_state[:,0,:]

    @torch.no_grad()
    def validate(label):
        model.eval()
        z = torch.cat([forward(val_ids[i:i+BATCH]) for i in range(0,len(val_ids),BATCH)])
        original = y[val_ids]
        loss = float(alignment(z, original))
        assert math.isfinite(loss)
        np.save(out/(label+".npy"), z.cpu().numpy())
        print("VALIDATION", label, loss, flush=True)
        return loss

    before = validate("original")
    ref = next(model.parameters()).detach().clone()
    model.train()
    start = perf_counter()
    log = []
    for step, ids in enumerate(grouped, 1):
        scale = step/warm if step<=warm else 0.5*(1+math.cos(math.pi*(step-warm)/(steps-warm+1)))
        optim.param_groups[0]["lr"] = PEAK_LR*scale
        optim.zero_grad(set_to_none=True)
        loss = alignment(forward(ids), y[ids])
        loss.backward()
        norm = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0, error_if_nonfinite=True)
        optim.step()
        log.append((step, len(ids), PEAK_LR*scale, float(loss.detach()), float(norm)))
        if step==1 or step%5==0:
            print("TRAIN", log[-1], flush=True)
    elapsed = perf_counter()-start
    assert not torch.equal(ref, next(model.parameters()))
    pd.DataFrame(log, columns=["step","batch","lr","loss","grad_norm"]).to_csv(out/"training.csv",index=False)
    after = validate("aligned")
    results = dict(shuffle_seed=shuffle_seed, device=device, revision=REV, seed=SEED, train=len(train_ids), validation=len(val_ids),
                   steps=steps, parameters=sum(p.numel() for p in model.parameters()),
                   before=before, after=after, training_seconds=elapsed,
                   peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    print("SUMMARY", json.dumps(results), flush=True)
    (out/"metrics.json").write_text(json.dumps(results, indent=2))
    return model


if __name__ == "__main__":
    prepare()
    train()

