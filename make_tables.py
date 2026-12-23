"""Print the README's two tables (published vs generated, and blocks by seed) from compare.csv.
Run replay.py first."""
import csv
from decimal import ROUND_HALF_EVEN, Decimal

rows = list(csv.DictReader(open("compare.csv", newline="")))


def shown(row, col):
    """Generated value rounded as the sheet prints it."""
    gen = row[f"{col}_generated"]
    if gen == "":
        return ""
    if row["table"] == "S9a":
        return f"{float(gen):.{3 if col == 'Correlation' else 4}f}".rstrip("0")
    d = Decimal(float(gen))
    q = Decimal(1).scaleb(d.adjusted() - 14)
    return str(d.quantize(q, rounding=ROUND_HALF_EVEN).normalize())


def pick(table, sheet_rows):
    return [r for r in rows if r["table"] == table and int(r["sheet_row"]) in sheet_rows]


print("<table>")
print("<tr><th rowspan=2>table</th><th rowspan=2>sheet row</th><th rowspan=2>TF / eRegulon</th>"
      "<th rowspan=2>celltype</th><th colspan=2>Correlation</th><th colspan=2>p_value</th></tr>")
print("<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>")
for table, sel in (("S2a", [2, 3, 4, 91, 92]), ("S9a", [2, 3, 4, 28, 127, 128, 129])):
    for r in pick(table, sel):
        print(f"<tr><td>{table}</td><td>{r['sheet_row']}</td><td>{r['name']}</td><td>{r['celltype'].strip()}</td>"
              f"<td>{r['Correlation_published']}</td><td>{shown(r, 'Correlation')}</td>"
              f"<td>{r['p_value_published']}</td><td>{shown(r, 'p_value')}</td></tr>")
print("</table>")
print()

blocks = [
    ("42", "NumPy legacy `np.random.seed`; `uniform`", "S2a", "Correlation"),
    ("42", "NumPy legacy `np.random.seed`; `uniform`", "S2a", "p_value"),
    ("42", "NumPy `default_rng` (PCG64); `uniform`", "S9a", "Correlation"),
    ("42", "NumPy `default_rng` (PCG64); `uniform`", "S9a", "p_value"),
]
print("| seed | generator | table, column | sheet rows | draws | cells | reproduced |")
print("|---|---|---|---|---|---|---|")
total = total_ok = 0
for seed, gen, table, col in blocks:
    sel = [r for r in rows if r["table"] == table and r[f"{col}_draw"] != ""]
    draws = [int(r[f"{col}_draw"]) for r in sel]
    srows = [int(r["sheet_row"]) for r in sel]
    ok = sum(shown(r, col) == (r[f"{col}_published"] if table == "S2a" else
                                 f"{float(r[f'{col}_published']):.{3 if col == 'Correlation' else 4}f}".rstrip("0"))
             for r in sel)
    total += len(sel)
    total_ok += ok
    print(f"| {seed} | {gen} | {table}, `{col}` | {min(srows)}-{max(srows)} | {min(draws)}-{max(draws)} | {len(sel)} | {ok} |")
print(f"| total | | | | | {total} | {total_ok} |")
