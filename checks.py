"""Consistency checks on Tables S2a and S9a that need no random-number generator,
plus two that read compare.csv (written by replay.py)."""
import csv
from collections import Counter, OrderedDict
from decimal import Decimal

import numpy as np


def read(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def ranks(x):
    order = np.argsort(x, kind="mergesort")
    r = np.empty(len(x))
    r[order] = np.arange(len(x))
    return r


def spearman(x, y):
    return float(np.corrcoef(ranks(np.asarray(x)), ranks(np.asarray(y)))[0, 1])


s2a = read("table_S2a_key_tfs.csv")
s9a = read("table_S9a_key_eregulons.csv")
s9f = [r for r in s9a if r["Correlation"] != ""]
cmp_rows = read("compare.csv")

n = 0


def obs(text):
    global n
    n += 1
    print(f"{n}. {text}")


# 1-2. ranges and p-values
for name, rows in (("S2a", s2a), ("S9a", s9f)):
    c = np.array([float(r["Correlation"]) for r in rows])
    p = np.array([float(r["p_value"]) for r in rows])
    obs(f"Table {name}: {len(rows)} rows with values. Correlation ranges {c.min()} to {c.max()} "
        f"(none below 0.6); p_value ranges {p.min()} to {p.max()}; {int((p < 0.05).sum())} of "
        f"{len(p)} p-values are below 0.05.")

# 3. relation between Correlation and p_value
for name, rows in (("S2a", s2a), ("S9a", s9f)):
    c = [float(r["Correlation"]) for r in rows]
    p = [float(r["p_value"]) for r in rows]
    obs(f"Table {name}: Spearman rank correlation between Correlation and p_value = "
        f"{spearman(c, p):+.3f} (n = {len(c)}). For a test of a correlation with the same number "
        f"of observations, a larger correlation gives a smaller p-value (rank correlation -1).")

# 4. stream layout
obs(f"Table S9a has {len(s9a)} rows; {len(s9f)} carry values and the last "
    f"{len(s9a) - len(s9f)} (sheet rows {s9a[len(s9f)]['sheet_row']}-{s9a[-1]['sheet_row']}, celltype "
    f"'{s9a[-1]['celltype']}') are empty. The p_value draws start at stream position {len(s9f)}, "
    f"directly after one Correlation draw per filled row. Table S2a has {len(s2a)} rows, all filled; "
    f"its p_value draws start at position {len(s2a)}.")

# 5. the one S9a cell that differs
for r in cmp_rows:
    if r["table"] == "S9a" and r["Correlation_diff"] not in ("", "0"):
        gen = float(r["Correlation_generated"])
        pub = float(r["Correlation_published"])
        if round(gen, 3) != pub:
            obs(f"Table S9a sheet row {r['sheet_row']} ({r['name']}, {r['celltype']}): published "
                f"Correlation {r['Correlation_published']}, generated {gen:.6f} (rounds to "
                f"{round(gen, 3)}); difference {pub - round(gen, 3):+.3f}. Its p_value "
                f"({r['p_value_published']}, draw {r['p_value_draw']}) reproduces.")

# 6. 15-digit rounding ties in Table S2a
near, flipped, kept = 0, 0, 0
for r in cmp_rows:
    if r["table"] != "S2a":
        continue
    for col in ("Correlation", "p_value"):
        gen = Decimal(float(r[f"{col}_generated"]))
        unit = Decimal(1).scaleb(gen.adjusted() - 14)
        frac = float((gen / unit) % 1)
        if abs(frac - 0.5) < 0.05:
            near += 1
            correct = (gen / unit).quantize(Decimal(1)) * unit
            if Decimal(r[f"{col}_published"]) == correct:
                kept += 1
            else:
                flipped += 1
obs(f"Table S2a: {near} of 182 generated values lie within 0.05 units of a tie at the 15th "
    f"significant digit; {kept} of them are stored as the correctly rounded 15-digit value and "
    f"{flipped} as the other neighbour. Every one of the 182 stored values has exactly 15 "
    f"significant digits or fewer: "
    f"{all(len(Decimal(r[c]).normalize().as_tuple().digits) <= 15 for r in s2a for c in ('Correlation', 'p_value'))}.")

# 7. rows per cell type, against the text
for name, rows in (("S2a", s2a), ("S9a", s9a)):
    runs = []
    for r in rows:
        if runs and runs[-1][0] == r["celltype"]:
            runs[-1][1] += 1
        else:
            runs.append([r["celltype"], 1])
    tot = Counter(r["celltype"] for r in rows)
    obs(f"Table {name} rows per celltype (in sheet order): "
        + ", ".join(f"'{k}' {v}" for k, v in runs) + f". Totals: "
        + ", ".join(f"'{k}' {v}" for k, v in tot.items()) + ".")
obs("Results text for the intestine: \"Within the EEC lineage, we identified 16 key TFs for iEPs "
    "and 10 TFs for EECs (Figure 4c,d).\" Table S9a lists "
    f"{sum(r['celltype'] == 'EEC Prog' for r in s9a)} rows for 'EEC Prog' and "
    f"{sum(r['celltype'] == 'EEC' for r in s9a)} for 'EEC'.")

# 8. TFs named in the Results for Table S2a's clusters
named = OrderedDict([
    ("Ductal", ["Sox9", "Hes1", "Rest", "Grhl2", "Arid5a", "Nr5a2"]),
    ("EP", ["Neurog3", "Nkx2-2", "Pax4", "Zbtb18", "Nfix", "Mxi1"]),
    ("Fev", ["Fev", "Neurod1", "Rfx6", "Klf12", "Lcorl", "Prdm16"]),
    ("beta-cell (Endocrine in the sheet)", ["Pdx1", "Nkx6-1", "Mafa", "Meis2", "Zbtb20", "Nr3c1"]),
])
listed = {(r["TF"]) for r in s2a}
parts = []
for cl, tfs in named.items():
    found = [t for t in tfs if t in listed]
    parts.append(f"{cl}: {len(found)} of {len(tfs)} named TFs listed"
                 + (f" (missing {', '.join(t for t in tfs if t not in listed)})" if len(found) < len(tfs) else ""))
obs("TFs the Results name for the mouse pancreatic GRNs (Figure 1b-d), looked up in Table S2a's TF "
    "column (Ngn3 as Neurog3): " + "; ".join(parts) + ".")
