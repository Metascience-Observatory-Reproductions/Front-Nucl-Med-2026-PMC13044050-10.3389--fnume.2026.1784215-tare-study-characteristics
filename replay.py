"""Regenerate five columns of Table 1 of PMC13044050 from np.random.seed(42).

Paper: Lin H., Tan Q. "Meta-analysis of efficacy and safety of Yttrium-90 radioembolization (TARE)
in the treatment of advanced hepatocellular carcinoma". Front. Nucl. Med. 2026; 6: 1784215.
https://doi.org/10.3389/fnume.2026.1784215

Table 1 ("Characteristics of included studies.", transcribed in table1.csv) has 40 rows. This
script regenerates, with NumPy's legacy generator and seed 42, all 40 rows of:
  run A (seed 42):  Year, Country/Region
  run B (seed 42):  Sample Size(TARE), Mean Age(years), Male(%)
200 cells in all. It writes compare.csv and exits non-zero if any cell differs from the table.

Run:  python replay.py      (needs only numpy)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N = 40

# --- run A: study year and country ----------------------------------------------------------
# Country list: 15 entries in this order. Positions 5 and 11 are never drawn in the 40 rows, so
# their names cannot be recovered from the table; any name gives the same result.
COUNTRIES = ["China", "South Korea", "Japan", "USA", "(never drawn, position 5)", "Spain",
             "Italy", "Brazil", "India", "Egypt", "(never drawn, position 11)", "France",
             "Turkey", "Australia", "Canada"]

def word():
    """Number of 32-bit Mersenne Twister words consumed since seeding (first 624-word block)."""
    return int(np.random.get_state()[2])


positions = []  # (column, first word, last word)
np.random.seed(42)
year = np.random.randint(2005, 2025, N)            # 32-bit words 0-76
positions.append(("run A  Year", 0, word() - 1))
country = np.random.choice(COUNTRIES, N)           # words 77-117
positions.append(("run A  Country/Region", positions[-1][2] + 1, word() - 1))

# --- run B: TARE sample size, mean age, male percentage -------------------------------------
np.random.seed(42)
sample = np.random.randint(50, 500, N)             # words 0-48
positions.append(("run B  Sample Size(TARE)", 0, word() - 1))
# The stream then advances by 203 32-bit words (words 49-251) before the age draws. What
# consumed them is not identified (see README, "Not explained"); this skips them explicitly.
state = list(np.random.get_state())
state[2] += 203
np.random.set_state(tuple(state))
positions.append(("run B  (not identified, skipped)", positions[-1][2] + 1, word() - 1))
age = np.random.normal(63, 6, N)                   # words 252-355, printed to 1 decimal
positions.append(("run B  Mean Age(years)", positions[-1][2] + 1, word() - 1))
male = np.random.randint(55, 96, N)                # words 356-416
positions.append(("run B  Male(%)", positions[-1][2] + 1, word() - 1))

# Cross-check: the age draws are also positions 96-135 of the normal stream of a fresh seed 42.
assert np.array_equal(age, 63 + 6 * np.random.RandomState(42).standard_normal(136)[96:])

# --- compare with the table -----------------------------------------------------------------
rows = list(csv.DictReader(open(HERE / "table1.csv", encoding="utf-8")))
assert len(rows) == N
COLS = [  # (column, generated values, kind)
    ("Year", year, "int"),
    ("Country/Region", country, "cat"),
    ("Sample Size(TARE)", sample, "int"),
    ("Mean Age(years)", age, "1dp"),
    ("Male(%)", male, "int"),
]

out, tally = [], {c: 0 for c, _, _ in COLS}
for i, r in enumerate(rows):
    rec = {"row": r["row"], "Study(Year)": r["Study(Year)"]}
    for col, gen, kind in COLS:
        pub = r[col]
        g = gen[i]
        if kind == "cat":
            gtxt, ok, diff = str(g), pub == str(g), ""
        elif kind == "int":
            gtxt = str(int(g))
            ok = pub == gtxt
            d = float(pub) - float(g)
            diff = "0" if d == 0 else f"{d:.2e}"
        else:
            gtxt = repr(float(g))
            ok = pub == f"{float(g):.1f}"
            d = float(pub) - float(g)
            diff = "0" if d == 0 else f"{d:.2e}"
        tally[col] += ok
        rec[f"{col}_published"] = pub
        rec[f"{col}_generated"] = gtxt
        rec[f"{col}_diff"] = diff
    out.append(rec)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print("Stream positions (32-bit words after np.random.seed(42)):")
for name, a, b in positions:
    print(f"  {name}: words {a}-{b} ({b - a + 1} words)")
print()
total = 0
for col, _, _ in COLS:
    print(f"{col}: {tally[col]} of {N} cells reproduced")
    total += tally[col]
print(f"\n{total} of {N * len(COLS)} cells reproduced.")
sys.exit(0 if total == N * len(COLS) else 1)
