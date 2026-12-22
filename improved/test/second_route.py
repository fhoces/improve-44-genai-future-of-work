"""Second computation of the default share and of variant b, sharing no code with code/. Plain Python and openpyxl.

It starts again from the zip of the Census Bureau, and finds the content of the combined codes by the Census occupation
code (OCCP) where code/ goes by the SOC code (SOCP).
Usage: python3 second_route.py <csv_pus.zip> <PUMS code list xlsx> <AIOE xlsx> <isco_soc_crosswalk.xlsx> <soc_2010_to_2018_crosswalk.xlsx> <us_high_exposure.csv> <variants.csv>
"""
import csv, io, re, statistics, sys, zipfile
from collections import defaultdict
import openpyxl

zp, lst, aioe_p, xi_p, xs_p, ours_p, var_p = sys.argv[1:8]
sheet = lambda p, s: list(openpyxl.load_workbook(p, read_only=True, data_only=True)[s].iter_rows(values_only=True))

aioe = {r[0].strip(): float(r[2]) for r in sheet(aioe_p, "Appendix A")[1:] if r[0]}
isco_soc, soc_isco = defaultdict(set), defaultdict(set)
for r in sheet(xi_p, "ISCO-08 to 2010 SOC")[1:]:
    if r[0] and r[2]:
        isco_soc[str(r[0]).strip()].add(r[2].strip()); soc_isco[r[2].strip()].add(str(r[0]).strip())
ix = {}
for i, socs in isco_soc.items():
    have = [aioe[s] for s in socs if s in aioe]
    if have:
        ix[i] = sum(have) / len(have)
four = [i for i in ix if len(i) == 4]             # 211 and 315 are three-digit groups, not occupations
cut = statistics.median(ix[i] for i in four)
to10 = defaultdict(set)
for r in sheet(xs_p, "Sorted by 2010")[9:]:
    if r[0] and r[2]:
        to10[r[2].strip()].add(r[0].strip())

# Blocks of the Census list, by OCCP: every SOC code printed from one four-digit code to the next.
block, cur = defaultdict(list), None
for r in sheet(lst, "ACS")[10:]:
    a = str(r[0]).strip() if r[0] is not None else ""
    b = str(r[1]).strip() if r[1] is not None else ""
    if a:
        cur = a.zfill(4) if re.fullmatch(r"\d{3,4}", a) else None
    if cur and re.fullmatch(r"\d\d-\w{4}", b):
        block[cur].append(b)
owner = {}
for size in range(7, 2, -1):                      # longest prefix first
    for occ, codes in block.items():
        for c in codes:
            p = c if c in to10 else re.sub(r"(0+|[XY]+)$", "", c)
            if len(p) == size:
                for d in to10:
                    if d.startswith(p) and d not in owner:
                        owner[d] = occ
score = {}
reach = defaultdict(set)
for d, occ in owner.items():
    for s in to10[d]:
        reach[occ] |= soc_isco.get(s, set())
for occ, iscos in reach.items():
    have = [ix[i] for i in iscos if i in ix]
    if have:
        score[occ] = sum(have) / len(have)

hi = tot = n_hi = n = skipped = 0
with zipfile.ZipFile(zp) as z:
    for name in ("psam_pusa.csv", "psam_pusb.csv"):
        rd = csv.reader(io.TextIOWrapper(z.open(name), "utf-8"))
        h = next(rd); A, E, W, O = (h.index(c) for c in ("AGEP", "ESR", "PWGTP", "OCCP"))
        for r in rd:
            if r[E] in ("1", "2", "4", "5") and 16 <= int(r[A]) <= 64:
                w, s = int(r[W]), score.get(r[O].strip().zfill(4))
                if s is None:
                    skipped += w; continue
                tot += w; n += 1
                if s > cut:
                    hi += w; n_hi += 1
a, b = 100 * hi / tot, 100 * n_hi / n
o = float(list(csv.reader(open(ours_p)))[1][2]); v = {r[0][:2]: r[1] for r in csv.reader(open(var_p))}
print(f"share, weighted: {a:.6f}   code/: {o:.6f}   {'passed' if abs(a - o) < 1e-6 else 'FAILED'}")
print(f"share, no weights: {b:.6f}   code/: {float(v['b:']):.6f}   {'passed' if abs(b - float(v['b:'])) < 1e-6 else 'FAILED'}")
print(f"left out: {skipped} weighted workers; median {cut:.8f} over {len(four)} four-digit ISCO codes")
