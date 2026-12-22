"""Which detailed 2018 SOC occupations does each occupation code of the ACS file stand for, and which ISCO-08 codes
does it reach. No exposure index is read and no share is computed here.

Source of the content of the combined codes: US Census Bureau, "2018 American Community Survey PUMS Occupation Code
List", which prints under each combined code the codes it combines.

Usage: python3 acs_codes.py <PUMS code list xlsx> <soc_2010_to_2018_crosswalk.xlsx> <isco_soc_crosswalk.xlsx> <out folder>
"""
import re, sys
import openpyxl
import pandas as pd
from isco import read_xisco

list_p, xsoc_p, xisco_p, out = sys.argv[1:5]

xs = pd.read_excel(xsoc_p, header=8, dtype=str).iloc[:, :4]
xs.columns = ["soc10", "t10", "soc18", "t18"]
xs = xs.dropna(subset=["soc10", "soc18"]).apply(lambda c: c.str.strip())
detailed = sorted(set(xs.soc18))
xi = read_xisco(xisco_p)

# 1. The Census list: PUMS code -> the codes it combines (itself when it is not a combination).
comb, cur = {}, None
for a, b, c in ((r[0], r[1], r[2]) for r in openpyxl.load_workbook(list_p, data_only=True)["ACS"].iter_rows(min_row=11, values_only=True)):
    a, b = (str(v).strip() if v is not None else "" for v in (a, b))
    if re.fullmatch(r"\d{4}", a) and re.fullmatch(r"\d\d-[\dXY]{4}", b):
        cur = b; comb[cur] = []
    elif not a and cur and re.fullmatch(r"\d\d-[\dXY]{4}", b):
        comb[cur].append(b)
    elif a:
        cur = None
parts = {k: (v or [k]) for k, v in comb.items()}

# 2. Each component to detailed 2018 codes: itself, or every detailed code its trailing zeros or Xs cover, except those
#    that a more exact component names. Exact codes go first, then codes with one open digit, then two, then three.
def open_digits(p):
    return 0 if p in detailed else len(re.search(r"(0+|[XY]+)$", p).group()) if re.search(r"(0+|[XY]+)$", p) else 0
def pattern(p):
    return p[: len(p) - open_digits(p)] + "." * open_digits(p)
taken, content = set(), {}
allp = {p for v in parts.values() for p in v}
for level in (0, 1, 2, 3, 4):
    new = {p: [d for d in detailed if re.fullmatch(pattern(p), d) and d not in taken] for p in allp if open_digits(p) == level}
    content.update(new)
    taken |= {d for v in new.values() for d in v}
full = {k: sorted({d for p in v for d in content[p]}) for k, v in parts.items()}

# 3. Detailed codes that no PUMS code covers belong to the broad code just before them (29-1221 to 29-1229 sit under
#    the broad group 29-1210 in the 2018 SOC). They are listed so that a reader can see them.
covered = {d for v in full.values() for d in v}
left = [d for d in detailed if d not in covered]
broad = sorted(p for v in parts.values() for p in v if p.endswith("0") and p not in detailed)
owner = {p: k for k, v in parts.items() for p in v}
moved = []
for d in left:
    b = [p for p in broad if p < d and p[:5] == d[:5]]
    if b:
        full[owner[b[-1]]].append(d); moved.append((d, b[-1]))

# 4. The codes in the file, and what they reach.
g = pd.read_csv(f"{out}/acs_cells.csv", dtype={"SOCP": str, "OCCP": str}).groupby("SOCP")[["records", "weight"]].sum()
s10 = xs.groupby("soc18").soc10.apply(lambda s: sorted(set(s))).to_dict()
isc = xi.groupby("soc10").isco.apply(lambda s: sorted(set(s))).to_dict()
rows = []
for code, r in g.iterrows():
    k = code[:2] + "-" + code[2:]
    d18 = full.get(k, [])
    d10 = sorted({c for d in d18 for c in s10.get(d, [])})
    di = sorted({i for c in d10 for i in isc.get(c, [])})
    rows.append((code, "yes" if k in comb else "NO", "yes" if len(d18) > 1 or k not in detailed else "no", int(r.records),
                 int(r.weight), " ".join(d18), " ".join(d10), " ".join(di)))
t = pd.DataFrame(rows, columns=["SOCP", "in_census_list", "combined", "records", "weight", "soc18", "soc10", "isco"])
twice = pd.Series([d for v in t.soc18 for d in v.split()]).value_counts()
print("2018 codes that sit in more than one ACS code:", sorted(twice.index[twice > 1]))
print("components with open digits, as the Census prints them:", {k: [p for p in v if open_digits(p)] for k, v in parts.items() if any(open_digits(p) > 1 for p in v)})
t.to_csv(f"{out}/socp_inventory.tsv", sep="\t", index=False)
W = t.weight.sum()
sh = lambda m: f"{m.sum()} codes, {100 * t.weight[m].sum() / W:.2f} percent of employment"
print("codes in the file:", len(t))
print("not in the Census list:", sh(t.in_census_list == "NO"), list(t.SOCP[t.in_census_list == "NO"]))
print("combined codes:", sh(t.combined == "yes"))
print("reach no 2018 SOC code:", sh(t.soc18 == ""), list(t.SOCP[t.soc18 == ""]))
print("reach no ISCO code:", sh(t.isco == ""), list(t.SOCP[t.isco == ""]))
print("reach more than one ISCO code:", sh(t.isco.str.count(" ") > 0))
print("2018 codes assigned to the broad code before them:", moved)
print("2018 codes that no ACS code covers:", [d for d in left if d not in {m[0] for m in moved}])
