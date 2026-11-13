"""Search NumPy's legacy seed-42 stream for every Table 1 column, including those replay.py
does not reproduce. Writes screen/search_seed42.txt. Takes a few minutes; needs only numpy.

The stream is taken as raw 32-bit Mersenne Twister words (what legacy randint and choice
consume). Three recipes are tried at every start word:
  1. randint(lo, hi, 40) for integer columns, for every range hi - lo up to 1,100
     (masked rejection, one word per attempt), starts 0-1999;
  2. choice(list, 40) without p for categorical columns: randint(0, n) with n = 2-19, any
     mapping of the n slots to the printed labels (repeats allowed), starts 0-1499;
  3. choice(list, 40, p=...) for categorical columns: one 53-bit double per row; the labels must
     fall into non-overlapping intervals of [0, 1), any p and any label order, starts 0-4999.
The columns replay.py reproduces serve as positive controls: they must be found.
"""

import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "table1.csv", encoding="utf-8")))
col = lambda c: [r[c] for r in rows]
W = np.random.RandomState(42).randint(0, 2**32, size=6000, dtype=np.uint32).astype(np.int64)
lines = []


def say(s):
    print(s)
    lines.append(s)


def randint_search(name, vals, starts=range(0, 2000), max_range=1100):
    vals = [int(v) for v in vals]
    d = np.diff(vals)
    hits = []
    for start in starts:
        for rng in range(max(vals) - min(vals), max_range):
            mask = (1 << rng.bit_length()) - 1
            out, p = [], start
            while len(out) < len(vals):
                v = int(W[p] & mask)
                p += 1
                if v <= rng:
                    out.append(v)
                    k = len(out)
                    if k >= 2 and out[-1] - out[-2] != d[k - 2]:
                        break
            if len(out) == len(vals):
                lo = vals[0] - out[0]
                hits.append(f"randint({lo}, {lo + rng + 1}) at words {start}-{p - 1}")
    say(f"{name}: {len(hits)} hit(s)" + "".join(f"\n    {h}" for h in hits))


def choice_search(name, vals, starts=range(0, 1500), ns=range(2, 20)):
    hits = []
    for start in starts:
        for n in ns:
            mask = (1 << (n - 1).bit_length()) - 1
            m, p, k, ok = {}, start, 0, True
            while k < len(vals):
                v = int(W[p] & mask)
                p += 1
                if v < n:
                    if m.setdefault(v, vals[k]) != vals[k]:
                        ok = False
                        break
                    k += 1
            if ok:
                hits.append(f"choice of {n} at words {start}-{p - 1}: "
                            + ", ".join(f"{i}={m.get(i, '?')}" for i in range(n)))
    say(f"{name}: {len(hits)} hit(s) for choice() without p" + "".join(f"\n    {h}" for h in hits))


def interval_search(name, vals, starts=range(0, 5000)):
    v = np.array(vals)
    cats = sorted(set(vals))
    hits = []
    for s in starts:
        u = ((W[s:s + 80:2] >> 5) * 67108864.0 + (W[s + 1:s + 81:2] >> 6)) / 9007199254740992.0
        iv = sorted((u[v == c].min(), u[v == c].max(), c) for c in cats)
        if all(iv[k][1] < iv[k + 1][0] for k in range(len(iv) - 1)):
            hits.append(f"doubles from word {s}: " + ", ".join(f"{c} in [{a:.3f}, {b:.3f}]" for a, b, c in iv))
    say(f"{name}: {len(hits)} hit(s) for choice() with p" + "".join(f"\n    {h}" for h in hits))


say("NumPy legacy RandomState(42), raw 32-bit word stream\n")
for c in ["Year", "Sample Size(TARE)", "Male(%)", "Control Size"]:
    randint_search(c, col(c))
for c in ["Country/Region", "Study Design", "Child–Pugh Class", "ALBI Grade", "Microsphere Type",
          "Dosimetric Method"]:
    choice_search(c, col(c))
for c in ["Study Design", "Child–Pugh Class", "Microsphere Type", "Dosimetric Method"]:
    interval_search(c, col(c))
(HERE / "screen").mkdir(exist_ok=True)
(HERE / "screen" / "search_seed42.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
