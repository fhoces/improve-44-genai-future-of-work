"""Set the results beside the printed numbers. The match rule was fixed before the share was computed (targets.tsv).
Usage: python3 compare.py <targets.tsv> <out folder>"""
import csv, sys
t_p, out = sys.argv[1:3]
T = list(csv.DictReader(open(t_p), delimiter="\t"))
main = float(list(csv.reader(open(f"{out}/us_high_exposure.csv")))[1][2])
var = {r["run"]: float(r["share_percent"]) for r in csv.DictReader(open(f"{out}/variants.csv"))}
chk = {r["check"]: float(r["ours"]) for r in csv.DictReader(open(f"{out}/checks_ours.csv"))}
va = next(v for k, v in var.items() if k.startswith("a:"))
lo, hi = float(T[0]["low"]), float(T[0]["high"])
ok = lambda x: "match" if lo <= x <= hi else "miss"
rows = [("item", "printed", "this work", "result")]
for r in T:
    k = r["item"]
    if k.startswith("main"):
        rows.append((k, "almost 60 (rule: 57.6 to 62.4)", f"{main:.2f}", ok(main)))
    elif k.startswith("bar"):
        rows.append((k, r["printed"], f"{main:.2f}", f"distance {main - float(r['printed']):+.2f}"))
    else:
        x = va if k.startswith("C5") else chk[k]
        p = r["printed"]
        rows.append((k, p, f"{x:.2f}", f"distance {x - float(p):+.2f}" if p.replace(".", "").isdigit() else "reported"))
for k, x in var.items():
    if k != "default":
        rows.append((f"variant {k}", "almost 60 (rule: 57.6 to 62.4)", f"{x:.2f}", ok(x) + ", not adopted"))
csv.writer(open(f"{out}/checks.tsv", "w"), delimiter="\t", lineterminator="\n").writerows(rows)
for r in rows: print(" | ".join(r))
