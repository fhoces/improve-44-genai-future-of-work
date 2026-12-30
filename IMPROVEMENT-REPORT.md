# Improvement report: Gen-AI: Artificial Intelligence and the Future of Work

| | |
|---|---|
| Study | Gen-AI: Artificial Intelligence and the Future of Work |
| Authors | Mauro Cazzaniga, Florence Jaumotte, Longji Li, Giovanni Melina, Augustus J. Panton, Carlo Pizzinelli, Emma Rockall and Marina M. Tavares, 2024 |
| Version used | IMF Staff Discussion Note SDN/2024/001, corrected edition of 1 March 2024, https://www.imf.org/en/Publications/Staff-Discussion-Notes/Issues/2024/01/14/Gen-AI-Artificial-Intelligence-and-the-Future-of-Work-542379 |
| Census score before | 2 of 6: method described in detail; no code or data published |
| Census score after | 5 of 6 since 29 December 2026 (matches, from processed data or inputs as printed), under the match rule of that date: within 10 percent of the printed number (note of 29 December 2026 below). Before: 4 of 6: the whole chain runs from public data and the main number misses; marks "our code" and "our choices for unstated parameters" |
| Date | 22 December 2026 |
| Done by | Fable 5.2 (plan, 21 November 2026) and Claude Opus 5.6 (code, checks, report), checked and corrected by a second agent of the same model, under the census project's improvement protocol |
| Cost | 5.06 dollars at API list prices: 2.48 for the searches, the code and its checks and 2.58 for the second check, both of 22 December |

## 1. Summary
The authors describe their method but published no code and no data. This work adds code that takes the published AI
exposure index and the public 2019 American Community Survey, and computes the share of US employment in high-exposure
occupations. It gives 55.9 percent, against "almost 60" in print (page 8) and 59.2 in the authors' own bar, so the
calculation runs but the number does not match.

## 2. What the authors published
- **The note**, at the address above, and **a companion paper** that sets out the method: "Labor Market Exposure to AI",
  IMF Working Paper 23/216, 2023, by five of the eight authors. No code, no data, no table by occupation.
- **A newer version of the companion**, dated 31 May 2024, is linked from the pages of two authors. It was opened on 22
  December 2026. It has no data statement and no link to files. The steps of the method read the same. For the US it prints
  29.5 and 30.2 percent for the two parts of the share (page 25), which add up to 59.7. The 2023 text prints 49.8 and 29.7
  (page 20). The 49.8 does not agree with its own Figure 5, where the two parts add up to 59.3.

Places searched for a package:

- 17 to 19 November 2026: the IMF page of the note and its list of files, GitHub, Zenodo, OSF, Harvard Dataverse, Hugging
  Face, the web, and the pages of three of the companion's authors. Nothing. ICPSR answered with a bot check.
- 22 December 2026: Crossref, GitHub, Zenodo (only the first 10 of a long list were read), OSF and Hugging Face.
  Nothing. Harvard Dataverse answered with an error (404), so it was not searched again. A later article by four of the authors (Economía, 2025, on job changes) has only a text annex.
- Not looked at: the IMF eLibrary page of the note, which asks for a check that a person is there. The pages of Jaumotte,
  Melina and Rockall.

## 3. What was improved
All code is in `code/`.

- `extract_acs.py` reads the survey file and keeps employed people aged 16 to 64: 1,409,984 records, which stand for 150
  million workers.
- `isco.py` brings the exposure index from US occupation codes to the international ones (ISCO-08), with simple averages, as
  the companion says (page 17).
- `acs_codes.py` finds which international codes each occupation code of the survey reaches. The authors do not say how they
  did this. The survey combines some occupations, and the Census Bureau prints what each combined code holds.
- `shares.py` computes the share of workers above the median exposure, four variants, and the checks.
- `compare.py` sets the results beside the printed numbers.

## 4. How it was checked
One agent wrote the code. A second agent ran everything again in a clean copy and got identical files. It then looked for an
error behind the miss, and reread the note and the companion on each step. The choices, the match rule and the four variants
were fixed before any share was computed (`log/frozen-before-main-number.txt`). The second agent's changes came after
(`log/second-check.txt`).

**Main number: does not match.** The rule was 57.6 to 62.4, which is 4 percent around 60.

| | Published | This work |
|---|---|---|
| US employment in high-exposure occupations (page 8) | almost 60 | **55.9** |
| The same, read from the bar of Figure 1, panel 2 | 59.2, within about 0.3 | 55.9 |

**One error found and corrected.** The table between the two code systems holds 436 four-digit international codes and two
three-digit groups (211 and 315). The first run counted all 438 as occupations when it took the median. The papers say
four-digit (note, page 7, "the 436 unit groups"; companion, page 18). The median now uses four-digit codes only. The main
number moved from 55.7 to 55.9. A test that fails on the first version was added (`test/unit_groups.py`).

**What else was examined, with no error found.**

| Point | What the papers say | Result |
|---|---|---|
| Sample | Employed, aged 16 to 64, self-employed included (companion, page 16). Nothing on the armed forces | As coded. Civilians only: 55.9. Only people at work that week: 56.0 |
| Exposure scores | The index published by Felten, Raj and Seamans (2021) | That file is used. Its authors' program counts some rows several times (https://github.com/fhoces/improve-264-language-modelers-occupations). Without the repeated rows the result is the same, 55.9, and no occupation changes side |
| High exposure | Above the median (note, page 6), over occupations at the four-digit level (companion, pages 18 and 21) | As coded, after the correction. The US line of the companion's Figure 4a (page 19) has 40.7 percent of employment in the lower half of occupations, so 59.3 above. This is the authors' bar, so the definition is the right one |
| Codes that fall out | Not stated | 0.45 percent of employment has no score, mostly military |
| Links between code systems | Scores are averaged when a code has several links (companion, page 17). Survey codes "are also converted to ISCO-08 using crosswalks" (page 18), with no detail | No repeated link. Each occupation of the 2018 classification sits in one survey code only |

**The four variants.** Each was named before the result. None was adopted.

| Variant | Result | Rule |
|---|---|---|
| a. Median over the 774 US occupations | 56.4 | misses |
| **b. No survey weights** | **58.6** | **meets it** |
| c. A worker split over all the international codes reached | 56.1 | misses |
| d. Employment-weighted averages between the two code systems | 55.4 | misses |

**What the papers say on weights.** Neither paper says if the US survey weights were used. The note speaks of a share of "US
employment", and a count without weights is a share of the people interviewed. The other weights named are for averages
across countries (note, page 8), for hours worked in a UK figure, and for a test of the averages between code systems
(companion, page 17). So weights stay. Variant b meets the rule, but to take it now would be to choose it after the miss.

**What the gaps in the other numbers mean for the main one.** The companion's Figure 6 (page 22) shows US employment by
occupation group. It was read in pixels, within about 0.2. Its high-exposure parts add up to 59.1, as they should. This work
is set beside it with workers split over the codes they reach (variant c), because a group needs a code:

| Occupation group | All, printed | All, this work | High exposure, printed | High exposure, this work |
|---|---|---|---|---|
| Professionals | 16.2 | 21.9 | 15.8 | 21.5 |
| Managers | 14.4 | 10.2 | 12.8 | 9.2 |
| Clerical support | 11.9 | 9.5 | 9.5 | 8.0 |
| Technicians | 16.1 | 15.1 | 9.5 | 10.7 |
| Services and sales | 17.7 | 17.2 | 10.3 | 6.2 |
| Craft | 9.1 | 8.9 | 1.2 | 0.5 |
| Machine operators | 3.1 | 6.6 | 0 | 0 |
| Agriculture | 0.2 | 0.5 | 0 | 0 |
| Elementary | 11.3 | 10.0 | 0 | 0 |

- The miss of 3 points is what is left after larger gaps of both signs cancel: 17 points in all. This work has 5.7 points too
  many professionals and 4.1 points too few exposed service and sales workers.
- So the two calculations place US workers in different occupations. A main number inside the rule would not have shown that
  the calculation was reproduced. This holds for variant b too: it has even more professionals (23.7).
- The step that differs is most likely the one the papers do not describe, from the survey's occupations to the
  international codes.

The other printed numbers say the same:

| Companion paper | Printed | With weights | Without weights |
|---|---|---|---|
| Women in high-exposure occupations (page 23) | 68 | 66.3 | 69.0 |
| Men in high-exposure occupations (page 23) | 51 | 46.4 | 48.8 |
| Managers, share of employment (page 21) | 14.4 | 10.2 | 10.9 |
| Professionals, share of employment (page 21) | just above 15 | 21.9 | 23.6 |
| Employment above the 80th percentile of exposure (page 18) | almost 30 (24.8 in Figure 4a) | 21.6 | 23.1 |

**A test of that step, made after the miss.** Nine ways to go from the survey to the international codes were run, each with
and without weights: 18 results, all in `out/after_routes.tsv`. None was adopted.

- The main number runs from 55.2 to 61.4. This one undescribed step is enough to cover the gap.
- The groups come closer to Figure 6 when the occupations that the survey combines are left out. The total distance falls from
  19 points to between 10 and 14 with weights. The third set of codes loses them too, and gives 12 to 16. Machine operators become 2.4 to 3.0 percent, against 3.1 in print.
- With weights, those three ways give 57.0, 57.2 and 58.9 for the main number. Their managers or their technicians still
  differ from Figure 6 by about 2 to 6 points, so no way tried reproduces it.
- This suggests, and does not show, that the authors' table lost the combined occupations. They hold 34 percent of US
  employment. Only the authors' code can settle it.
- Weights fit Figure 6 better than no weights in 8 of the 9 ways.

**Other checks.**

- **Sample size: explained in part.** The note prints 2,239,553 for the US (page 26). The survey file has 3,239,553 records.
  All digits but the first agree, which points to a slip in the note and to this file. The number counts everyone in the
  file, not only workers.
- **The file is complete.** Its weights add up to 328,239,523 people, the total the Census Bureau prints.
- **Coverage: passed.** 99.55 percent of employment reaches an exposure score. The limit was 95.
- **International codes: passed.** 436 four-digit codes, as in the note (page 7). 422 have a score.
- **The companion's Table A.6 (page 45): 54.60 printed, 56.4 here** (variant a). The table does not name its employment source.
- **A second computation that shares no code with the first: passed.** The default and variant b agree at six decimals
  (`test/second_route.py`). It had the same error on the median, because the same agent wrote both. It was corrected too.
- **A run in a clean copy after the correction: passed.** All result files are identical.

## 5. What it does not do
- It does not reproduce the authors' number, and it does not show that the number is wrong. The step the authors leave out
  can account for a gap of this size (section 4).
- It does not split the share by how much AI can complement workers (29.4 and 29.9 in the bar). That needs a second index
  and does not change the total.
- It does not make the world share of the note ("almost 40 percent"), the other five countries, the model or the
  preparedness index.
- "High exposure" means above the median occupation. It does not say how many jobs AI will change.

## 6. Choices the paper does not state
All are in `out/choices.tsv`. The ones that matter most:

- **From survey occupations to international codes.** Each code goes from the 2018 US classification to the 2010 one and
  then to ISCO-08, by the tables of the Bureau of Labor Statistics. When a code reaches several, the worker gets the simple
  average of their scores. This concerns 44 percent of employment.
- **Survey weights** are used.
- **The median** is taken over the international four-digit codes, unweighted. The papers say four-digit. They do not say
  unweighted in words, and Figure 4a agrees with it. The result is sensitive here: in that figure, the next twentieth of
  occupations above the median holds 12 percent of US employment.
- **A worker whose code reaches several** is placed once, by the average score. The companion speaks of workers "employed in
  (4-digit) occupations" (page 21), which is closer to variant c. It misses too (56.1).
- **Workers with no score** are left out of the total.
- **The match rule** of 4 percent around 60. The project lead has not confirmed it. The bar of 59.2 passes it.

## 7. How to get the data
All inputs are public. Addresses and checksums are in `inputs/SOURCES.tsv`. This repository holds no data.

- The survey file (568 MB) and the Census Bureau's list of occupation codes: www2.census.gov, no sign-in.
- The exposure index: https://github.com/AIOE-Data/AIOE.
- The two tables between occupation codes: Bureau of Labor Statistics, https://www.bls.gov/soc/. The site refused the script
  for the international table, and the other was not requested. Copies found in other authors' packages were used. The files
  carry the Bureau's name, but were not compared with the ones on its site. The copy of the international table was last saved
  by a research center in 2020, not by the Bureau. Its 436 four-digit codes are the number the note prints.
- The input files of the exposure index, for the test of the repeated rows only: the folder `Input` of the same repository.

## 8. How to run it
Python 3 with pandas, numpy and openpyxl. Run with Python 3.11.11, pandas 2.2.3, numpy 1.26.4 and openpyxl 3.1.5. It takes
about a minute.

From the folder `improved/`:

```
sh run_all.sh <csv_pus.zip> <Census occupation code list> <AIOE_DataAppendix.xlsx> <isco_soc_crosswalk.xlsx> <soc_2010_to_2018_crosswalk.xlsx>
python3 test/after_the_miss.py <csv_pus.zip> <AIOE_DataAppendix.xlsx> <isco_soc_crosswalk.xlsx> <folder Input of the AIOE repository> out
```

`run_all.sh` writes two files that are not in the repository: `out/index_isco.csv` (the index by ISCO-08 code, made by
`code/isco.py`) and `out/acs_isco.csv` (one row per survey occupation code with its score, made by `code/shares.py`). They
carry scores derived from the index of Felten, Raj and Seamans, whose repository states no licence. The second command
needs the folder `Input` of that repository and the first command's outputs in `out/`.

## 9. Files
- The authors published no files, so there are no original materials to point to but the papers.
- improved/ (the files of this work): `README.md`; `run_all.sh`; `code/`, the scripts and the printed numbers with the match
  rule; `test/`, the second computation, the checks without weights, the test of the median, the tests made after the miss and
  the values read from Figure 6; `out/`, the choices, the results and the comparisons (`after_*.tsv` came after the miss;
  `index_isco.csv` and `acs_isco.csv` are made by `run_all.sh` and left out, see section 8);
  `inputs/SOURCES.tsv`, the files to download; `log/`, the versions, the time the choices were fixed and the second check.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. This report was written under the earlier rule (within 4 percent, and in some cases rounding to the printed digits). Nothing in the code or the outputs changed. 55.9 percent against "almost 60" is 6.8 percent below: a match.

29 December 2026: level 4 to 5, match rule changed to within 10 percent of the printed number (was 4 percent and rounding).
