"""Consistency checks on Table 1 of PMC13044050 that need no random-number generator.

Compares Table 1 (table1.csv) with the counts stated in the article's Results, checks the
Child-Pugh / ALBI columns, compares the 40 study labels with the reference list (references.csv,
transcribed from the article XML), and measures chance agreement for the columns replay.py
reproduces (reads compare.csv; run replay.py first).

Run:  python checks.py      (needs only numpy)
"""

import csv
import unicodedata
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "table1.csv", encoding="utf-8")))
col = lambda c: [r[c] for r in rows]
year = np.array([int(v) for v in col("Year")])
tare = np.array([int(v) for v in col("Sample Size(TARE)")])
ctrl = np.array([int(v) for v in col("Control Size")])
age = np.array([float(v) for v in col("Mean Age(years)")])
dosi = np.array(col("Dosimetric Method"))


def head(n, s):
    print(f"\n{n}. {s}")


head(1, "Child-Pugh class and ALBI grade")
pairs = Counter(zip(col("Child–Pugh Class"), col("ALBI Grade")))
print("   (Child-Pugh, ALBI) pairs:", dict(sorted(pairs.items())))
same = sum(n for (cp, al), n in pairs.items() if {"A": "1", "B": "2", "C": "3"}[cp] == al)
print(f"   ALBI grade = 1/2/3 exactly when Child-Pugh = A/B/C: {same} of {len(rows)} rows")

head(2, "Counts stated in the Results text vs Table 1")
d = Counter(col("Study Design"))
print(f'   Text: "retrospective ( n = 33), with 7 prospective". Table 1: retrospective {d["Retrospective"]},'
      f' prospective {d["Prospective"]}')
m = Counter(col("Microsphere Type"))
print(f'   Text: "22 using glass microspheres, 15 using resin microspheres, and 3 not specifying".'
      f' Table 1: glass {m["Glass"]}, resin {m["Resin"]}, not specified {m["Not specified"]}')
v = Counter(col("Dosimetric Method"))
print(f'   Text: "28 (70%) used voxel-based dosimetry, while 12 (30%) relied on conventional approaches".'
      f' Table 1: voxel-based {v["Voxel-based"]}, conventional {v["Conventional"]}')
post, post_inc = year > 2015, year >= 2015
print('   Text: "all post-2015 studies ( n = 22) adopted voxel-based dosimetry, whereas 12 of 18 pre-2015'
      ' studies used conventional methods".')
print(f"     Table 1, year > 2015: {post.sum()} studies, {(dosi[post] == 'Voxel-based').sum()} voxel-based,"
      f" {(dosi[post] == 'Conventional').sum()} conventional")
print(f"     Table 1, year >= 2015: {post_inc.sum()} studies, {(dosi[post_inc] == 'Voxel-based').sum()} voxel-based")
pre = year < 2015
print(f"     Table 1, year < 2015: {pre.sum()} studies, {(dosi[pre] == 'Conventional').sum()} conventional")
print(f'   Text: "the 2006–2024 study period". Table 1 years: {year.min()}-{year.max()}'
      f" ({(year == 2005).sum()} study from 2005)")
print(f'   Text: "over 10,000 patients". Table 1: TARE {tare.sum()}, control {ctrl.sum()}, total {tare.sum() + ctrl.sum()}')
print('   Text: "A total of 3,624 records were identified". Figure 1 alt text (written by the publisher, per the article): "initial identification of'
      ' 3,114 papers".')

head(3, "Table 1 study labels vs the reference list")
refs = list(csv.DictReader(open(HERE / "references.csv", encoding="utf-8")))
fold = lambda s: "".join(c for c in unicodedata.normalize("NFKD", s.lower()) if not unicodedata.combining(c))
ref_keys = {(fold(r["first_author_surname"]), r["year"]) for r in refs}
ref_names = {fold(r["first_author_surname"]) for r in refs}
labels = [(fold(r["Study(Year)"].replace(" et al.", "")), r["Year"]) for r in rows]
same_key = [l for l in labels if l in ref_keys]
same_name = sorted({l[0] for l in labels if l[0] in ref_names})
print(f"   The article cites {len(refs)} references; Table 1 lists {len(rows)} included studies.")
print(f"   Table 1 studies whose first author and year equal a reference's: {len(same_key)}")
print(f"   Table 1 first-author surnames that occur as a reference's first author (any year): {same_name}")
print(f"   Reference years: {dict(sorted(Counter(r['year'] for r in refs).items()))}")
print(f"   Table 1 studies dated 2017-2025 (the reference years): {((year >= 2017)).sum()}")
dup = Counter(r["Study(Year)"] for r in rows)
print(f"   Repeated labels in Table 1: {[k for k, n in dup.items() if n > 1] or 'none'};"
      f" labels differing only by accents: {sorted(k for k, n in Counter(l[0] for l in labels).items() if n > 1)}")

head(4, "Mean Age(years) against the generator's parameters (normal, mean 63, sd 6)")
print(f"   Published column: mean {age.mean():.2f}, SD {age.std(ddof=1):.2f}, range {age.min()}-{age.max()}")

head(5, "Chance agreement: published vs generated after shuffling the generated rows")
cmp_rows = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
rng = np.random.default_rng(0)
for c, kind in [("Year", "int"), ("Country/Region", "cat"), ("Sample Size(TARE)", "int"),
                ("Mean Age(years)", "1dp"), ("Male(%)", "int")]:
    pub = [r[f"{c}_published"] for r in cmp_rows]
    gen = [r[f"{c}_generated"] for r in cmp_rows]
    if kind == "1dp":
        gen = [f"{float(g):.1f}" for g in gen]
    in_order = sum(p == g for p, g in zip(pub, gen))
    shuf = []
    for _ in range(1000):
        perm = rng.permutation(len(gen))
        shuf.append(sum(pub[i] == gen[j] for i, j in enumerate(perm)))
    print(f"   {c}: {in_order} of {len(pub)} in table order; shuffled: mean {np.mean(shuf):.1f}, max {max(shuf)}"
          " (1,000 shuffles)")
