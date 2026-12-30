# Improvement of "Gen-AI: Artificial Intelligence and the Future of Work" (Cazzaniga and others, IMF, 2024)

IMF Staff Discussion Note SDN/2024/001, corrected edition of 1 March 2024.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

**Level since 29 December 2026: 5 of 6.** The census project's match rule changed that day to within 10 percent of the printed number, with no rounding condition; see the note of that date at the end of the report. 29 December 2026: level 4 to 5, match rule changed to within 10 percent of the printed number (was 4 percent and rounding).

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code,
written from the authors' description, that computes the share of US employment in occupations with high exposure to AI
from public files. The result, 55.9 percent, misses the published "almost 60". The repository holds none of the authors'
materials and no input data. Everything is in `improved/`.

## Where to get the original materials

- **The note**: https://www.imf.org/en/Publications/Staff-Discussion-Notes/Issues/2024/01/14/Gen-AI-Artificial-Intelligence-and-the-Future-of-Work-542379
- **The companion paper that sets out the method**: "Labor Market Exposure to AI: Cross-country Differences and Distributional
  Implications", IMF Working Paper 23/216, 2023 (a newer version of 31 May 2024 is linked from the pages of two authors).
- **The authors' code and data**: none published. Section 2 of the report lists the places searched.
- **Public inputs** (addresses and checksums in `improved/inputs/SOURCES.tsv`):
  - 2019 American Community Survey 1-year person file (568 MB), https://www2.census.gov/programs-surveys/acs/data/pums/2019/1-Year/csv_pus.zip
  - The Census Bureau's list of occupation codes: https://www2.census.gov/programs-surveys/demo/guidance/industry-occupation/2018-ACS-PUMS-and-2018-SIPP-Public-Use-Occupation-Code-List.xlsx
  - The exposure index of Felten, Raj and Seamans (2021): https://github.com/AIOE-Data/AIOE, file `AIOE_DataAppendix.xlsx`
    (and the folder `Input`, for one test only). The repository states no licence, so scores derived from it are not
    kept here.
  - The two tables between occupation codes of the Bureau of Labor Statistics, https://www.bls.gov/soc/ and
    https://www.bls.gov/soc/2018/. See section 7 of the report for the copies used.

## Running

Python 3 with pandas, numpy and openpyxl. From `improved/`, with the five input files downloaded (the first command takes about a minute):

    sh run_all.sh <csv_pus.zip> <Census occupation code list> <AIOE_DataAppendix.xlsx> <isco_soc_crosswalk.xlsx> <soc_2010_to_2018_crosswalk.xlsx>
    python3 test/after_the_miss.py <csv_pus.zip> <AIOE_DataAppendix.xlsx> <isco_soc_crosswalk.xlsx> <folder Input of the AIOE repository> out

`run_all.sh` writes `out/index_isco.csv` (made by `code/isco.py`) and `out/acs_isco.csv` (made by `code/shares.py`). Both
carry scores derived from the exposure index, and `.gitignore` keeps them out of the repository. Run the script to make them.
