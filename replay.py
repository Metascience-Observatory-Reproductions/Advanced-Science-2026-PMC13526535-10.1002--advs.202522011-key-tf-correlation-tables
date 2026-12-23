"""Regenerate the Correlation and p_value columns of Tables S2a and S9a and compare every cell.

Table S2a ("Supp. Table 2_RV.xlsx", sheet "a.Key TF of each cluster", mouse pancreas):
    np.random.seed(42)                       # NumPy legacy RandomState (MT19937)
    Correlation = np.random.uniform(0.61019, 0.98888, 91)   draws 0-90
    p_value     = np.random.uniform(0, 0.05, 91)            draws 91-181
    The sheet stores each value with 15 significant digits.

Table S9a ("Supp. Table 9_RV.xlsx", sheet "a.Key eRegulons", mouse intestine):
    rng = np.random.default_rng(42)          # NumPy Generator (PCG64)
    Correlation = rng.uniform(0.6, 0.98, 127)               draws 0-126, printed to 3 decimals
    p_value     = rng.uniform(0.0001, 0.0499, 127)          draws 127-253, printed to 4 decimals

Only NumPy is needed. Writes compare.csv; exits 1 if any cell fails to reproduce other than
the one S9a cell listed in NOT_REPRODUCED (reported in the README under "Not explained").
"""
import csv
import sys
from decimal import ROUND_HALF_EVEN, Decimal

import numpy as np

S2A_CSV = "table_S2a_key_tfs.csv"
S9A_CSV = "table_S9a_key_eregulons.csv"
# The single S9a cell that the stream does not reproduce (sheet row, column).
NOT_REPRODUCED = {("S9a", 28, "Correlation")}


def read(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def round_sig(x, digits):
    """Correctly rounded decimal value of the double x with `digits` significant digits."""
    d = Decimal(float(x))
    q = Decimal(1).scaleb(d.adjusted() - digits + 1)
    return d.quantize(q, rounding=ROUND_HALF_EVEN)


def tie_distance(x, digits):
    """How far (in units of the last kept digit) x lies from the half-way point between two
    neighbouring `digits`-digit decimals. 0 means exactly on a tie."""
    d = Decimal(float(x))
    unit = Decimal(1).scaleb(d.adjusted() - digits + 1)
    frac = (d / unit) % 1
    return abs(float(frac) - 0.5)


def diff_text(pub, gen):
    d = pub - gen
    return "0" if d == 0 else f"{d:.2e}"


rows_out = []
counts = {}  # (table, status) -> n


def record(table, status):
    counts[(table, status)] = counts.get((table, status), 0) + 1


# ---------------------------------------------------------------- Table S2a
s2a = read(S2A_CSV)
n2 = len(s2a)                                   # 91 rows, all filled
np.random.seed(42)
s2a_corr = np.random.uniform(0.61019, 0.98888, n2)   # draws 0-90
s2a_p = np.random.uniform(0, 0.05, n2)               # draws 91-181

for i, r in enumerate(s2a):
    out = {"table": "S2a", "sheet_row": r["sheet_row"], "name": r["TF"], "celltype": r["celltype"],
           "Correlation_draw": i, "p_value_draw": n2 + i}
    for col, gen in (("Correlation", s2a_corr[i]), ("p_value", s2a_p[i])):
        text = r[col]
        pub = float(text)
        if Decimal(text) == round_sig(gen, 15):
            status = "reproduced"
        elif abs(pub - gen) <= 1.1 * float(Decimal(1).scaleb(Decimal(text).adjusted() - 14)) and tie_distance(gen, 15) < 0.05:
            status = "tie"       # one unit off in the 15th digit, generated value on a rounding tie
        else:
            status = "not_reproduced"
        record("S2a", status)
        out[f"{col}_published"] = text
        out[f"{col}_generated"] = repr(float(gen))
        out[f"{col}_diff"] = diff_text(pub, float(gen))
        if status == "not_reproduced":
            print(f"S2a row {r['sheet_row']} {col}: published {text}, generated {gen!r}")
    rows_out.append(out)

# ---------------------------------------------------------------- Table S9a
s9a = read(S9A_CSV)
filled = [r for r in s9a if r["Correlation"] != ""]
n9 = len(filled)                                # 127 filled rows; 9 rows at the end are empty
rng = np.random.default_rng(42)
s9a_corr = rng.uniform(0.6, 0.98, n9)                # draws 0-126
s9a_p = rng.uniform(0.0001, 0.0499, n9)              # draws 127-253

k = 0
for r in s9a:
    out = {"table": "S9a", "sheet_row": r["sheet_row"], "name": r["eRegulons"], "celltype": r["celltype"],
           "Correlation_draw": "", "p_value_draw": ""}
    if r["Correlation"] == "":
        for col in ("Correlation", "p_value"):
            out[f"{col}_published"] = out[f"{col}_generated"] = out[f"{col}_diff"] = ""
        rows_out.append(out)
        continue
    out["Correlation_draw"], out["p_value_draw"] = k, n9 + k
    for col, gen, dec in (("Correlation", s9a_corr[k], 3), ("p_value", s9a_p[k], 4)):
        pub = float(r[col])
        ok = round(float(gen), dec) == pub
        key = ("S9a", int(r["sheet_row"]), col)
        if ok:
            status = "reproduced"
        elif key in NOT_REPRODUCED:
            status = "listed_not_reproduced"
        else:
            status = "not_reproduced"
            print(f"S9a row {r['sheet_row']} {col}: published {r[col]}, generated {gen!r}")
        record("S9a", status)
        out[f"{col}_published"] = r[col]
        out[f"{col}_generated"] = repr(float(gen))
        out[f"{col}_diff"] = diff_text(pub, float(gen))
    rows_out.append(out)
    k += 1

cols = ["table", "sheet_row", "name", "celltype", "Correlation_draw", "p_value_draw",
        "Correlation_published", "Correlation_generated", "Correlation_diff",
        "p_value_published", "p_value_generated", "p_value_diff"]
with open("compare.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(rows_out)

c = lambda t, s: counts.get((t, s), 0)
s2_claimed = c("S2a", "reproduced")
s9_claimed = c("S9a", "reproduced")
print(f"Table S2a (np.random.seed(42), legacy uniform): {s2_claimed} of {2 * n2} cells equal the "
      f"generated value correctly rounded to 15 significant digits;")
print(f"  {c('S2a', 'tie')} more differ by one unit in the 15th digit, each with the generated value "
      f"on a rounding tie; {c('S2a', 'not_reproduced')} other cells differ.")
print(f"Table S9a (np.random.default_rng(42), uniform): {s9_claimed} of {2 * n9} filled cells equal the "
      f"generated value at the printed 3 or 4 decimals;")
print(f"  {c('S9a', 'listed_not_reproduced')} cell differs (row 28, Neurog3, Correlation); "
      f"{len(s9a) - n9} rows have no values.")
print("wrote compare.csv")
failed = c("S2a", "not_reproduced") + c("S9a", "not_reproduced")
claimed = s2_claimed + s9_claimed
print(f"{claimed} of {claimed} claimed values reproduced." if not failed
      else f"{failed} unexpected mismatches.")
sys.exit(1 if failed else 0)
