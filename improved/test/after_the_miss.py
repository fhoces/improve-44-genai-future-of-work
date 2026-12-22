"""Where the miss may come from. Written and run after the main number was known. Nothing here changes the main number.

1. By occupation group: the default against the US panel of the companion's Figure 6 (page 22), read in pixels
   (test/figure6_usa.tsv, good to about 0.2 points; the printed 14.4 for managers reads 14.4).
2. Nine ways to take the survey's occupations to ISCO-08, each with and without survey weights: three sets of codes
   (all; without the codes that the survey combines; the code read as if it were SOC 2010, exact matches only) by three
   ways to treat a code with several ISCO codes (split equally; full weight to each; the lowest code only).
3. The sample: civilians only, and only people at work in the survey week.
4. The exposure index without the repeated rows of its authors' program.

Usage: python3 test/after_the_miss.py <csv_pus.zip> <AIOE_DataAppendix.xlsx> <isco_soc_crosswalk.xlsx> <Input folder of the AIOE package> <out folder>
"""
import os, sys, zipfile
import numpy as np
import pandas as pd
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "..", "code"))
from isco import is_unit_group, read_indexes, read_xisco, to_isco

zp, aioe_p, x_p, pkg, out = sys.argv[1:6]
idx, x = read_indexes(aioe_p), read_xisco(x_p)
inv = pd.read_csv(f"{out}/socp_inventory.tsv", sep="\t", dtype=str, keep_default_na=False).set_index("SOCP")
cells = pd.read_csv(f"{out}/acs_cells.csv", dtype={"SOCP": str})
fig = pd.read_csv(os.path.join(here, "figure6_usa.tsv"), sep="\t", dtype={"isco_major_group": str}).set_index("isco_major_group")


def scores(index):
    v = to_isco(index, x).aioe
    return v, v[is_unit_group(v.index)].median()


def default(index, w):
    v, m = scores(index)
    s = pd.Series({k: v.reindex(inv.isco[k].split()).mean() for k in w.index})
    return 100 * w[s > m].sum() / w[s.notna()].sum(), s > m


v, med = scores(idx)
p80 = v[is_unit_group(v.index)].quantile(0.8)
whole = {d for s in inv.soc18 for d in s.split()}
direct = x.groupby("soc10").isco.apply(lambda s: sorted(set(s))).to_dict()
dash = lambda s: s[:2] + "-" + s[2:]
sets = {"all codes": {s: inv.isco[s].split() for s in inv.index},
        "combined codes left out": {s: inv.isco[s].split() if dash(s) in whole else [] for s in inv.index},
        "code read as SOC 2010": {s: direct.get(dash(s), []) for s in inv.index}}
rows, first = [], None
for name, reach in sets.items():
    kept = 100 * cells.weight[cells.SOCP.map(lambda s: bool(reach[s]))].sum() / cells.weight.sum()
    for how in ("split equally", "full weight to each", "lowest code"):
        r = []
        for c in cells.itertuples():
            to = [i for i in reach[c.SOCP] if pd.notna(v[i])]
            to = to[:1] if how == "lowest code" else to
            f = 1 / len(to) if to and how == "split equally" else 1
            r += [(i, c.SEX, c.weight * f, c.records * f) for i in to]
        d = pd.DataFrame(r, columns=["isco", "sex", "weights", "no weights"])
        d["a"] = d.isco.map(v)
        for w in ("weights", "no weights"):
            pct = lambda m, base=None: 100 * d[w][m].sum() / d[w][slice(None) if base is None else base].sum()
            grp = pd.DataFrame({"total": [pct(d.isco.str[0] == g) for g in fig.index],
                                "high": [pct((d.isco.str[0] == g) & (d.a > med)) for g in fig.index]}, index=fig.index)
            first = grp if first is None else first
            rows.append((name, how, w, kept, pct(d.a > med), (grp.total - fig.total).abs().sum(),
                         pct((d.sex == 2) & (d.a > med), d.sex == 2), pct((d.sex == 1) & (d.a > med), d.sex == 1),
                         pct(d.a > p80), *grp.total))
cols = ["codes", "several ISCO codes", "survey weights", "employment kept", "main", "distance to Figure 6",
        "women", "men", "above 80th percentile", *fig.group]
R = pd.DataFrame(rows, columns=cols).round(2)
R.to_csv(f"{out}/after_routes.tsv", sep="\t", index=False)
G = pd.DataFrame({"group": fig.group, "printed total": fig.total, "ours total": first.total, "printed high": fig.high_exposure,
                  "ours high": first.high, "gap in high": first.high - fig.high_exposure}).round(1)
G.to_csv(f"{out}/after_groups.tsv", sep="\t", index=False)

part = []
with zipfile.ZipFile(zp) as z:
    for n in ("psam_pusa.csv", "psam_pusb.csv"):
        with z.open(n) as f:
            for ch in pd.read_csv(f, usecols=["AGEP", "ESR", "PWGTP", "SOCP"], dtype={"ESR": str, "SOCP": str}, chunksize=400_000):
                part.append(ch[ch.AGEP.between(16, 64) & ch.ESR.isin(["1", "2", "4", "5"])])
p = pd.concat(part)
p["SOCP"] = p.SOCP.str.strip()
w = lambda esr: p[p.ESR.isin(esr)].groupby("SOCP").PWGTP.sum()
base, side = default(idx, w(["1", "2", "4", "5"]))

mx = pd.read_stata(f"{pkg}/mturk_mapping_matrix.dta").drop(columns=["application_id", "applications"]).astype(float).sum()
a = pd.read_stata(f"{pkg}/abilities_2020.dta")
a["name"] = a.elementname.str.lower().str.replace(r"[ -]", "", regex=True)
a = a.pivot(index=["onetsoccode", "name"], columns="scaleid", values="datavalue").reset_index()
a["use"] = a.LV.astype(float) / 7 * a.IM.astype(float) / 5
a["exposed"] = a.use * a.name.map(mx)
g = a.groupby("onetsoccode")[["exposed", "use"]].sum()
g = g.groupby(g.index.str[:7]).mean()
raw = g.exposed / g.use
once = ((raw - raw.mean()) / raw.std()).reindex(idx.index).to_frame("aioe")
fixed, side2 = default(once, w(["1", "2", "4", "5"]))
near = v[is_unit_group(v.index)].dropna().sort_values()
L = [f"default, as in out/us_high_exposure.csv\t{base:.2f}",
     f"civilians only\t{default(idx, w(['1', '2']))[0]:.2f}",
     f"only people at work in the survey week\t{default(idx, w(['1', '4']))[0]:.2f}",
     f"exposure index without the repeated rows\t{fixed:.2f}",
     f"largest change of an occupation's score without the repeated rows\t{(once.aioe - idx.aioe).abs().max():.3f}",
     f"survey codes that change side of the median without the repeated rows\t{int((side != side2).sum())}",
     f"four-digit codes at or below the median, and above it\t{int((near <= med).sum())} and {int((near > med).sum())}"]
open(f"{out}/after_sample_and_index.tsv", "w").write("\n".join(L) + "\n")
print("\n".join(L)); print(G.to_string(index=False)); print("sum of gaps", G["gap in high"].sum().round(1), "sum of sizes", G["gap in high"].abs().sum().round(1))
print(R.to_string(index=False))
