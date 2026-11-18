# Reproducing data in "Meta-analysis of efficacy and safety of Yttrium-90 radioembolization (TARE) in the treatment of advanced hepatocellular carcinoma" with a random number generator

## Summary

- **200 of the 480 cells of Table 1** ("Characteristics of included studies.") are reproduced
  exactly by NumPy's legacy generator after `np.random.seed(42)`: all 40 rows of Year,
  Country/Region, Sample Size(TARE), Mean Age(years) and Male(%).
- The recipe is two short runs from seed 42: `randint(2005, 2025, 40)` then `choice(countries, 40)`;
  and `randint(50, 500, 40)`, then (after 203 unidentified 32-bit words) `normal(63, 6, 40)` and
  `randint(55, 96, 40)`.
- The paper presents Table 1 as the extracted characteristics of 40 published studies included in
  the meta-analysis. It does not mention simulated or generated values.
- None of the 40 study labels (first author and year) corresponds to an entry in the article's
  20-item reference list, and Table 1 disagrees with several counts stated in the Results text.

## Paper

Lin H., Tan Q. "Meta-analysis of efficacy and safety of Yttrium-90 radioembolization (TARE) in
the treatment of advanced hepatocellular carcinoma." *Frontiers in Nuclear Medicine* 2026; 6:
1784215. [doi:10.3389/fnume.2026.1784215](https://doi.org/10.3389/fnume.2026.1784215) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC13044050).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Table

Table 1 is captioned "Characteristics of included studies." It has 40 rows, one per included
study, and 12 columns: Study(Year), Year, Country/Region, Study Design, Sample Size(TARE),
Control Size, Mean Age(years), Male(%), Child–Pugh Class, ALBI Grade, Microsphere Type and
Dosimetric Method. `table1.csv` transcribes it from the article's Europe PMC XML.

What the paper says about these values:

- Methods (Data extraction and quality assessment): "Two reviewers independently extracted data
  on study characteristics, patient demographics, treatment regimens, and outcomes."
- Results (Study selection and characteristics): "A total of 3,624 records were identified
  through database searches, of which 40 studies met the inclusion criteria after screening" and
  "The baseline characteristics are summarized in Table 1".
- Methods (Statistical analysis): "Meta-regression was conducted to explore the influence of age,
  objective response rate (ORR), and disease control rate (DCR) on outcomes." The Abstract
  reports that "Meta-regression revealed that younger age and higher objective response rate were
  associated with improved outcomes."
- Data availability statement: "The raw data supporting the conclusions of this article will be
  made available by the authors, without undue reservation."

A search of the article for "simulat", "synthetic", "seed", "hypothetical", "illustrat" and
"example" finds no statement that any value was simulated; "random" occurs only for
random-effects models and randomised trials.

## Finding

```python
import numpy as np

# Country/Region list: 15 names in this order. Positions 5 and 11 are never drawn in the 40 rows,
# so their names cannot be recovered from the table; any name gives the same result.
COUNTRIES = ["China", "South Korea", "Japan", "USA", "(never drawn, position 5)", "Spain",
             "Italy", "Brazil", "India", "Egypt", "(never drawn, position 11)", "France",
             "Turkey", "Australia", "Canada"]

# Run A: Year and Country/Region
np.random.seed(42)
year    = np.random.randint(2005, 2025, 40)        # Year, words 0-76
country = np.random.choice(COUNTRIES, 40)          # Country/Region, words 77-117

# Run B: Sample Size(TARE), Mean Age(years), Male(%)
np.random.seed(42)
sample  = np.random.randint(50, 500, 40)           # Sample Size(TARE), words 0-48
np.random.randint(0, 2**32, 203, dtype=np.uint32)  # 203 words (49-251) used by draws no Table 1 column accounts for
age     = np.random.normal(63, 6, 40)              # Mean Age(years), words 252-355, printed to 1 decimal
male    = np.random.randint(55, 96, 40)            # Male(%), words 356-416

for name, col in [("Year", year), ("Country/Region", country), ("Sample Size(TARE)", sample),
                  ("Mean Age(years)", np.round(age, 1)), ("Male(%)", male)]:
    print(name, *col)
```

- **Year**: integers 2005–2024, uniform. The Results text speaks of "the 2006–2024 study period";
  one row (Ivanov et al.) is dated 2005.
- **Country/Region**: `choice` from a list of 15 names. 13 of the list positions are drawn in the
  40 rows and fix the order China, South Korea, Japan, USA, ?, Spain, Italy, Brazil, India,
  Egypt, ?, France, Turkey, Australia, Canada. The two `?` positions are never drawn.
- **Sample Size(TARE)**: integers from 50, uniform. Any upper bound from 494 to 508 gives the same
  40 values; `replay.py` uses 500.
- **Mean Age(years)**: normal with mean 63 and SD 6, rounded to one decimal.
- **Male(%)**: integers 55–95, uniform.
- The two runs each start from a fresh `seed(42)`. Within the second run, Mean Age and Male(%)
  follow on directly from each other. Between Sample Size and Mean Age there is a gap of 203
  32-bit words that no column of Table 1 accounts for (see *Not explained*).
- Control Size, Study Design, Child–Pugh Class, ALBI Grade, Microsphere Type and Dosimetric
  Method are not reproduced (see *Not explained*).
- The paper does not say that any of these values were simulated.

Run `python replay.py` (NumPy only). It prints the stream positions of every column, writes
`compare.csv`, exits non-zero on any mismatch, and ends with:

    200 of 200 cells reproduced.

## Published vs generated values

First and last five rows; Mean Age generated values rounded to one decimal as printed.
`compare.csv` has all 40 rows with the generator's exact output.

<table>
<tr><th rowspan="2">row</th><th rowspan="2">Study(Year)</th><th colspan="2">Year</th><th colspan="2">Country/Region</th><th colspan="2">Sample Size(TARE)</th><th colspan="2">Mean Age(years)</th><th colspan="2">Male(%)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>Zhang et al.</td><td>2011</td><td>2011</td><td>France</td><td>France</td><td>152</td><td>152</td><td>64.8</td><td>64.8</td><td>72</td><td>72</td></tr>
<tr><td>2</td><td>Li et al.</td><td>2024</td><td>2024</td><td>Canada</td><td>Canada</td><td>485</td><td>485</td><td>64.6</td><td>64.6</td><td>94</td><td>94</td></tr>
<tr><td>3</td><td>Wang et al.</td><td>2019</td><td>2019</td><td>France</td><td>France</td><td>398</td><td>398</td><td>63.0</td><td>63.0</td><td>55</td><td>55</td></tr>
<tr><td>4</td><td>Chen et al.</td><td>2015</td><td>2015</td><td>Italy</td><td>Italy</td><td>320</td><td>320</td><td>61.6</td><td>61.6</td><td>65</td><td>65</td></tr>
<tr><td>5</td><td>Garcia et al.</td><td>2012</td><td>2012</td><td>France</td><td>France</td><td>156</td><td>156</td><td>54.5</td><td>54.5</td><td>82</td><td>82</td></tr>
<tr><td colspan="12">… rows 6–35 in <code>compare.csv</code> …</td></tr>
<tr><td>36</td><td>Morales et al.</td><td>2018</td><td>2018</td><td>Australia</td><td>Australia</td><td>108</td><td>108</td><td>63.4</td><td>63.4</td><td>89</td><td>89</td></tr>
<tr><td>37</td><td>Ibrahim et al.</td><td>2022</td><td>2022</td><td>Italy</td><td>Italy</td><td>219</td><td>219</td><td>56.6</td><td>56.6</td><td>79</td><td>79</td></tr>
<tr><td>38</td><td>Popov et al.</td><td>2013</td><td>2013</td><td>France</td><td>France</td><td>237</td><td>237</td><td>65.8</td><td>65.8</td><td>89</td><td>89</td></tr>
<tr><td>39</td><td>Stevens et al.</td><td>2006</td><td>2006</td><td>India</td><td>India</td><td>320</td><td>320</td><td>57.5</td><td>57.5</td><td>79</td><td>79</td></tr>
<tr><td>40</td><td>Morris et al.</td><td>2024</td><td>2024</td><td>Australia</td><td>Australia</td><td>239</td><td>239</td><td>72.3</td><td>72.3</td><td>83</td><td>83</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Child–Pugh class and ALBI grade are the same variable.** In all 40 rows ALBI grade is 1, 2
   or 3 exactly when Child–Pugh class is A, B or C (11, 16 and 13 rows).
2. **Table 1 disagrees with counts stated in the Results text.**
   - Study design agrees: the text says "Most studies were retrospective ( n = 33), with 7
     prospective designs", and Table 1 has 33 and 7.
   - Microspheres: the text says "22 using glass microspheres, 15 using resin microspheres, and 3
     not specifying"; Table 1 has 19 glass, 17 resin and 4 not specified.
   - Dosimetry: the text says "Of the 40 studies, 28 (70%) used voxel-based dosimetry, while 12
     (30%) relied on conventional approaches"; Table 1 has 23 voxel-based and 17 conventional.
   - The text says "all post-2015 studies ( n = 22) adopted voxel-based dosimetry, whereas 12 of
     18 pre-2015 studies used conventional methods". Table 1 has 18 studies dated after 2015 (14
     voxel-based, 4 conventional) and 19 dated before 2015 (12 conventional).
   - Table 1's sample sizes add up to 10,809 TARE and 7,273 control patients, consistent with
     "Forty studies encompassing over 10,000 patients were included."
3. **The study labels do not match the reference list.** The article has 20 references
   (`references.csv`). None of Table 1's 40 first-author-and-year labels equals a reference's.
   The only shared surname is Kim (Table 1: Kim et al. 2011; reference 17: Kim 2024). The
   references are dated 2017–2025; 14 of the 40 Table 1 studies fall in those years. The labels
   are common surnames (Zhang, Li, Wang, Chen, Garcia, Kim, ...), and two differ only by an accent
   (Lopez et al. 2010, López et al. 2022).
4. **Mean Age summary.** The published column has mean 63.06, SD 6.01 and range 51.5–77.8, close
   to the generator's parameters (63, 6).
5. **Chance agreement.** Shuffling the generated rows 1,000 times gives at most 9 of 40 matching
   cells for any reproduced column (Year); in table order every column matches 40 of 40.

## Not explained

- **The 203-word gap.** Between Sample Size(TARE) (words 0–48) and Mean Age (words 252–355) the
  stream advances by 203 32-bit words. The draws that consumed them are not identified; they may
  belong to a column not printed in Table 1, or to a column printed after further processing.
  `replay.py` skips them explicitly.
- **Control Size.** Not reproduced. `search.py` tried `randint` with every range up to 1,100 at
  every start in the first 2,000 words of the seed-42 stream (no hit), and the `rngdetect` screen
  of Table 1's numeric columns (`screen/rngdetect_screen_table1_numeric.json`) matched only Mean
  Age.
- **Study Design, Child–Pugh Class / ALBI Grade, Microsphere Type, Dosimetric Method.** Not
  reproduced. `search.py` tried `choice` without probabilities (2–19 options, first 1,500 start
  words) and with probabilities (any cut-points, first 5,000 start words) on the seed-42 stream;
  only Country/Region was found (`screen/search_seed42.txt`). These columns may come from a
  different generator or seed, or have been set by hand.
- **The two never-drawn country names** (list positions 5 and 11) cannot be recovered from the
  table.
- **Study labels.** The Study(Year) names are not reproduced and do not match the references.

## Open checks

- Whether the forest plots in Figures 2–9 (per-study HRs and RRs) are consistent with Table 1's
  study labels and sample sizes; they are images and have not been read.
- Whether the meta-regression on age used the Mean Age(years) column.
- The PROSPERO registration (CRD420251163947) has not been compared with the published methods.
- No earlier version (preprint, thesis or conference abstract) of this work was searched for
  beyond the article itself.

## Status

- Found with `rngdetect` version 0.1.0 (Europe PMC table screen, 2026-11-08).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the
  values entered the paper.

## Technical notes

- NumPy's legacy `RandomState` draws integers by masked rejection: each `randint` value takes one
  32-bit Mersenne Twister word, plus one per rejection. `choice(list, 40)` without probabilities is
  `randint(0, len(list), 40)`. Each `normal` pair takes at least two 53-bit doubles (four words)
  under the polar method.
- `replay.py` counts the words with `np.random.get_state()` and prints them: Year 0–76,
  Country/Region 77–117 (first run); Sample Size 0–48, gap 49–251, Mean Age 252–355, Male(%)
  356–416 (second run).
- The screen reported Mean Age as positions 96–135 of the standard-normal stream after a fresh
  `seed(42)`. `replay.py` asserts that this equals the ages drawn after the gap, so both
  descriptions are the same 40 draws.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as
data or results exactly from a standard random-number generator with a well-known seed. The
scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that
language), so you do not need to trust any detection tool: run them and compare the output with
the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this
write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every cell it
reports as reproduced equals the published value, and any published cell that does not reproduce
is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output.
It does not show how they got there. There can be innocent explanations, such as a placeholder
table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The
sections above state what the paper says about the values and what is still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Table 1, column 'Mean Age(years)' | `np.random.seed(42)`, then `np.random.normal(63, 6, 136)` | — | 96–135 | 40 of 40 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `table1.csv` | Table 1 as published, all 40 rows and 12 columns |
| `references.csv` | the article's 20 references: first author, year, title |
| `replay.py` | regenerates the 200 reproduced cells with NumPy, prints stream positions, writes `compare.csv`; exits non-zero on any mismatch |
| `compare.csv` | per row and reproduced column: published, generated (exact generator output) and diff |
| `checks.py` | checks that need no generator: text counts, Child–Pugh/ALBI, reference list, chance agreement |
| `search.py` | searches the seed-42 stream for every Table 1 column; writes `screen/search_seed42.txt` |
| `screen/` | `search.py` output and the `rngdetect screen` output for Table 1's numeric columns |
| `requirements.txt` | `numpy` |
| `sources/` | the article XML and PDF for local reference; not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python search.py    # optional, a few minutes
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding statement). "The author(s) declared that financial support was not received for this work and/or its publication."
