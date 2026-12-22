"""The median is taken over the four-digit ISCO-08 codes only. Fails on the first version of code/, which also counted the
three-digit groups 211 and 315 of the table of links (438 codes against the 436 the note prints on page 7).

Usage: python3 test/unit_groups.py <AIOE_DataAppendix.xlsx> <isco_soc_crosswalk.xlsx> <out folder>"""
import csv, statistics, sys
import openpyxl
sheet = lambda p, s: list(openpyxl.load_workbook(p, read_only=True, data_only=True)[s].iter_rows(values_only=True))[1:]
aioe = {r[0].strip(): float(r[2]) for r in sheet(sys.argv[1], "Appendix A") if r[0]}
links = {(str(r[0]).strip(), r[2].strip()) for r in sheet(sys.argv[2], "ISCO-08 to 2010 SOC") if r[0]}
codes = {i for i, _ in links if len(i) == 4 and i.isdigit()}
score = [statistics.mean(v) for v in ([aioe[s] for i, s in links if i == c and s in aioe] for c in codes) if v]
want = statistics.median(score)
used = {r["run"]: float(r["median_used"]) for r in csv.DictReader(open(f"{sys.argv[3]}/variants.csv"))}
ok = [("four-digit codes in the table of links", len(codes), 436, len(codes) == 436),
      ("median used by the default", used["default"], want, abs(used["default"] - want) < 1e-9)]
for what, got, exp, good in ok:
    print(f"{what}: {got} (expected {exp}): {'passed' if good else 'FAILED'}")
sys.exit(0 if all(g for *_, g in ok) else 1)
