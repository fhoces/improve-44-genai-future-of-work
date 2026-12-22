"""Share of US employment in occupations whose AI exposure (AIOE) is above the median, from the 2019 ACS.

Default: a worker gets the simple average AIOE of the ISCO-08 codes that the ACS occupation code reaches, and is in a
high-exposure occupation when that average is above the unweighted median of AIOE over ISCO-08 four-digit codes.
Employed (ESR 1, 2, 4, 5), aged 16 to 64, person weight PWGTP. Workers with no index are left out and counted.
The four variants were named before any share was computed. Every choice is in out/choices.tsv.

Usage: python3 shares.py <AIOE_DataAppendix.xlsx> <isco_soc_crosswalk.xlsx> <out folder>
"""
import sys
import numpy as np
import pandas as pd
from isco import is_unit_group, read_indexes, read_xisco, to_isco

aioe_p, x_p, out = sys.argv[1:4]
idx, x = read_indexes(aioe_p), read_xisco(x_p)
isco = to_isco(idx, x)
inv = pd.read_csv(f"{out}/socp_inventory.tsv", sep="\t", dtype=str, keep_default_na=False)
cells = pd.read_csv(f"{out}/acs_cells.csv", dtype={"SOCP": str, "OCCP": str})
reach = {r.SOCP: r.isco.split() for r in inv.itertuples()}
soc10 = {r.SOCP: r.soc10.split() for r in inv.itertuples()}


def worker_index(values):
    """ACS code -> simple mean of the index over the ISCO codes it reaches that have one."""
    return {k: (np.mean([values[i] for i in v if pd.notna(values[i])]) if any(pd.notna(values[i]) for i in v) else np.nan)
            for k, v in reach.items()}


def share(score, cut, w="weight", rows=None):
    c = cells if rows is None else cells[rows]
    s = c.SOCP.map(score)
    ok = s.notna()
    return 100 * c[w][ok & (s > cut)].sum() / c[w][ok].sum()


v = isco.aioe
unit = is_unit_group(v.index)             # the four-digit codes: the median and the percentile are taken over these
med = v[unit].median()
base = worker_index(v)
default = share(base, med)

# The frame of the plan's action 7: one row per ACS code.
t = cells.groupby("SOCP")[["records", "weight"]].sum()
t["isco"] = [" ".join(reach[k]) for k in t.index]
t["aioe"] = [base[k] for k in t.index]
t["high"] = np.where(t.aioe.isna(), "", np.where(t.aioe > med, "yes", "no"))
t.to_csv(f"{out}/acs_isco.csv")
W, Wok = t.weight.sum(), t.weight[t.aioe.notna()].sum()
covered = 100 * Wok / W
print(f"employment that reaches an index: {covered:.2f} percent")
if covered < 95:
    sys.exit("STOP S3: less than 95 percent of employment reaches an index")

# Checks C2 to C4.
def major_group(d):
    return 100 * sum(w * np.mean([i[0] == d for i in reach[k]]) for k, w in t.weight.items() if reach[k]) \
               / sum(w for k, w in t.weight.items() if reach[k])
checks = [
    ("C2 managers, ISCO major group 1", major_group("1")),
    ("C2 professionals, ISCO major group 2", major_group("2")),
    ("C3 women in high-exposure occupations", share(base, med, rows=cells.SEX == 2)),
    ("C3 men in high-exposure occupations", share(base, med, rows=cells.SEX == 1)),
    ("C4 above the 80th percentile of AIOE over ISCO codes", share(base, v[unit].quantile(0.8))),
]

# Variants, each once.
va = share(base, idx.aioe.median())
vb = share(base, med, w="records")
num = den = 0.0
for k, w in t.weight.items():
    vals = [v[i] for i in reach[k] if pd.notna(v[i])]
    if vals:
        den += w; num += w * np.mean([a > med for a in vals])
vc = 100 * num / den
ew = pd.Series(0.0, index=sorted(set(x.soc10)))
for k, w in t.weight.items():
    for c in soc10[k]:
        ew[c] = ew.get(c, 0.0) + w / len(soc10[k])
j = x.merge(idx, left_on="soc10", right_index=True)
j["w"] = j.soc10.map(ew).fillna(0.0)
wv = j.groupby("isco").apply(lambda g: np.average(g.aioe, weights=g.w) if g.w.sum() > 0 else g.aioe.mean(), include_groups=False)
wv = wv.reindex(v.index)
vd = share(worker_index(wv), wv[unit].median())

pd.DataFrame([
    ("above the median", t.weight[t.high == "yes"].sum(), default),
    ("at or below the median", t.weight[t.high == "no"].sum(), 100 - default),
    ("no index, left out of the shares", W - Wok, 100 - covered),
], columns=["group", "weighted_employment", "percent"]).to_csv(f"{out}/us_high_exposure.csv", index=False)
pd.DataFrame([
    ("default", default, med),
    ("a: median over the 774 SOC occupations", va, idx.aioe.median()),
    ("b: no survey weights", vb, med),
    ("c: a worker split equally across the ISCO codes reached", vc, med),
    ("d: employment-weighted averages in the crosswalk", vd, wv[unit].median()),
], columns=["run", "share_percent", "median_used"]).to_csv(f"{out}/variants.csv", index=False)
pd.DataFrame(checks, columns=["check", "ours"]).to_csv(f"{out}/checks_ours.csv", index=False)
