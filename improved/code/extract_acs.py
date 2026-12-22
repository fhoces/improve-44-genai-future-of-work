"""Read seven columns of the 2019 ACS 1-year person file, straight from the zip, and tabulate them.

Usage: python3 extract_acs.py <csv_pus.zip> <out folder>
Writes acs_cells.csv: one row per (SOCP, OCCP, SEX, in-sample flags) with person counts and weights,
and sample_counts.csv: the counts for check C1. No exposure index is read here.
"""
import sys, zipfile
import pandas as pd

zpath, out = sys.argv[1], sys.argv[2]
cols = ["AGEP", "ESR", "PWGTP", "OCCP", "SOCP", "SEX"]
parts = []
with zipfile.ZipFile(zpath) as z:
    for name in ("psam_pusa.csv", "psam_pusb.csv"):
        with z.open(name) as f:
            for ch in pd.read_csv(f, usecols=cols, dtype={"OCCP": str, "SOCP": str, "ESR": str}, chunksize=400_000):
                parts.append(ch)
d = pd.concat(parts, ignore_index=True)
d["SOCP"] = d["SOCP"].str.strip()
age = d.AGEP.between(16, 64)
emp = d.ESR.isin(["1", "2", "4", "5"])          # employed, civilian or armed forces
occ = d.SOCP.notna() & (d.SOCP != "")
rows = [
    ("all person records", d.index == d.index),
    ("persons aged 16 to 64", age),
    ("persons aged 16 to 64 with an occupation code", age & occ),
    ("employed persons, any age", emp),
    ("employed persons aged 16 to 64", age & emp),
    ("employed persons aged 16 to 64 with an occupation code", age & emp & occ),
    ("employed persons aged 16 to 64, armed forces left out", age & d.ESR.isin(["1", "2"])),
]
pd.DataFrame([(n, int(m.sum()), int(d.PWGTP[m].sum())) for n, m in rows],
             columns=["group", "records", "weighted"]).to_csv(f"{out}/sample_counts.csv", index=False)
s = d[age & emp]
g = s.groupby(["SOCP", "OCCP", "SEX"], dropna=False).agg(records=("PWGTP", "size"), weight=("PWGTP", "sum")).reset_index()
g.to_csv(f"{out}/acs_cells.csv", index=False)
print(open(f"{out}/sample_counts.csv").read())
print("cells", len(g), "records", g.records.sum(), "SOCP codes", g.SOCP.nunique())
