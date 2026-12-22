"""The checks C2 to C4 on variant b (no survey weights), run after the results, to see if the variant that meets the
rule also meets the other printed numbers. Usage: python3 checks_without_weights.py <out folder>"""
import sys
import numpy as np
import pandas as pd
out = sys.argv[1]
t = pd.read_csv(f"{out}/acs_isco.csv", dtype={"SOCP": str, "isco": str}).set_index("SOCP")
c = pd.read_csv(f"{out}/acs_cells.csv", dtype={"SOCP": str})
v = pd.read_csv(f"{out}/index_isco.csv", dtype={"isco": str})
v = v.aioe[v.isco.str.len() == 4]                 # the median and the percentile are over four-digit codes
med, p80 = v.median(), v.quantile(0.8)
for w in ("weight", "records"):
    r = t[t.isco.notna()]
    grp = lambda d: 100 * sum(n * np.mean([i[0] == d for i in s.split()]) for n, s in zip(r[w], r.isco)) / r[w].sum()
    s = c.SOCP.map(t.aioe); ok = s.notna()
    sh = lambda m, cut: 100 * c[w][ok & m & (s > cut)].sum() / c[w][ok & m].sum()
    every = c.SEX > 0
    print(w, "| share %.2f | managers %.2f | professionals %.2f | women %.2f | men %.2f | above 80th percentile %.2f" % (
        sh(every, med), grp("1"), grp("2"), sh(c.SEX == 2, med), sh(c.SEX == 1, med), sh(every, p80)))
