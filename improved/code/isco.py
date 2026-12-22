"""Bring an index by US SOC 2010 occupation to ISCO-08 four-digit codes, with simple averages.

Companion paper (IMF WP/23/216), page 17: the index is moved from SOC 2010 to ISCO-08 with a table of the Bureau of
Labor Statistics. Where one ISCO code links to several SOC codes, its score is the plain average of theirs.

Usage: python3 isco.py <AIOE_DataAppendix.xlsx> <isco_soc_crosswalk.xlsx> <out folder>
A second index by SOC 2010 code can be added as one more column of `idx` (function read_indexes); no rule changes.
"""
import sys
import pandas as pd


def read_indexes(aioe_path):
    a = pd.read_excel(aioe_path, sheet_name="Appendix A", dtype={"SOC Code": str})
    a["soc10"] = a["SOC Code"].str.strip()
    return a.set_index("soc10")[["AIOE"]].rename(columns={"AIOE": "aioe"})


def read_xisco(path):
    x = pd.read_excel(path, sheet_name="ISCO-08 to 2010 SOC", dtype=str)
    x = x.rename(columns={"ISCO-08 Code": "isco", "ISCO-08 Title EN": "isco_title", "occ_code": "soc10"})
    x = x.dropna(subset=["isco", "soc10"])
    x["isco"], x["soc10"] = x.isco.str.strip(), x.soc10.str.strip()
    return x[["isco", "isco_title", "soc10"]].drop_duplicates(["isco", "soc10"])


def to_isco(idx, x):
    j = x.merge(idx, left_on="soc10", right_index=True, how="left")
    g = j.groupby("isco")
    r = g[list(idx.columns)].mean()                 # simple mean over the SOC codes that have an index
    r["n_soc"] = g.size()
    r["n_soc_with_index"] = g[idx.columns[0]].count()
    r["title"] = g.isco_title.first()
    return r


def is_unit_group(codes):
    """True for a four-digit ISCO-08 code. The table of links also sends one SOC occupation each to the three-digit groups
    211 and 315. They are kept as a place a worker can reach, and are not occupations for the median or a percentile:
    companion page 18, "unique occupation titles (at the ISCO-08 4-digit level)"; note page 7, "the 436 unit groups"."""
    return pd.Index(codes).str.fullmatch(r"\d{4}")


if __name__ == "__main__":
    aioe_p, x_p, out = sys.argv[1:4]
    idx, x = read_indexes(aioe_p), read_xisco(x_p)
    r = to_isco(idx, x)
    r.to_csv(f"{out}/index_isco.csv")
    have, unit = r.aioe.notna(), is_unit_group(r.index)
    lines = [
        f"SOC 2010 occupations with an index\t{len(idx)}",
        f"SOC 2010 codes in the crosswalk\t{x.soc10.nunique()}",
        f"ISCO-08 codes in the crosswalk\t{len(r)}",
        f"of which four-digit codes (436 in the note)\t{unit.sum()}",
        f"of which three-digit groups, not counted in the median\t{'; '.join(f'{i} {t}' for i, t in r.title[~unit].items())}",
        f"four-digit codes with an index\t{(have & unit).sum()}",
        f"ISCO-08 codes without an index\t{'; '.join(f'{i} {t}' for i, t in r.title[~have].items())}",
        f"SOC codes with an index that reach no ISCO code\t{'; '.join(sorted(set(idx.index) - set(x.soc10)))}",
    ]
    open(f"{out}/isco_checks.tsv", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
