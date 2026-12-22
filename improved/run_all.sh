#!/bin/sh
# Usage: sh run_all.sh <csv_pus.zip> <Census PUMS occupation code list xlsx> <AIOE_DataAppendix.xlsx> <isco_soc_crosswalk.xlsx> <soc_2010_to_2018_crosswalk.xlsx>
set -e
[ $# -eq 5 ] || { echo "five files are needed, see the first lines of this script"; exit 1; }
here=$(cd "$(dirname "$0")" && pwd); out="$here/out"; mkdir -p "$out"
python3 "$here/code/extract_acs.py" "$1" "$out"
python3 "$here/code/isco.py" "$3" "$4" "$out"
python3 "$here/code/acs_codes.py" "$2" "$5" "$4" "$out" | tee "$out/socp_inventory_checks.txt"
python3 "$here/code/shares.py" "$3" "$4" "$out"
python3 "$here/code/compare.py" "$here/code/targets.tsv" "$out"
python3 "$here/test/second_route.py" "$1" "$2" "$3" "$4" "$5" "$out/us_high_exposure.csv" "$out/variants.csv" | tee "$out/second_route.txt"
python3 "$here/test/checks_without_weights.py" "$out" | tee "$out/checks_without_weights.txt"
python3 "$here/test/unit_groups.py" "$3" "$4" "$out" | tee "$out/unit_groups.txt"
