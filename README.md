# Reproducing data in "Charting Endocrine Progenitors Across Species and Organs" with a random number generator

**Summary**

- The Correlation and p_value columns of two supplementary tables, Table S2a (mouse pancreas, 91 key
  transcription factors) and Table S9a (mouse intestine, 127 filled eRegulon rows), equal uniform random
  numbers from NumPy with seed 42: 429 of the 436 cells are reproduced at the printed precision.
- Table S2a: `np.random.seed(42)`, then `np.random.uniform(0.61019, 0.98888, 91)` for Correlation and
  `np.random.uniform(0, 0.05, 91)` for p_value. Table S9a: `np.random.default_rng(42)`, then
  `uniform(0.6, 0.98, 127)` for Correlation and `uniform(0.0001, 0.0499, 127)` for p_value. In both tables
  the p-values are the draws that follow the correlations.
- The Results cite both tables for the gene regulatory networks inferred with SCENIC+ (Table S2a, "we
  identified key TFs within each cluster"; Table S9a, "enabled reconstruction of lineage‐specific GRNs").
  We found no statement that the values were simulated.
- Every p-value is below 0.05 because of the range it was drawn from, and in neither table is a larger
  correlation paired with a smaller p-value (Spearman rank correlation −0.065 and −0.021).
- Of the 7 cells not reproduced, one is Neurog3's Correlation in Table S9a: printed 0.877, generated 0.777.
  The other 6 are Table S2a p-values that differ by one unit in the 15th significant digit, each with the
  generated value on a rounding tie.

## Paper

Changying Jing, Michael Sterr, Özüm Sehnaz Caliskan, Lama Saber, Nicole Katarina Rogers, Samuel Ogden, Kei
Kozawa, Christos Karampelias, Jessica Jaki, Aimée Bastidas‐Ponce, Falk Janos Farkas, Oliver Czarnecki,
Osvaldo Rodrigues Pereira, Perla Cota, Valerie Vandenbempt, Diego Balboa, Anika Böttcher, Natalie Krahmer,
Mohammad Lotfollahi, Julie B. Sneddon, Heiko Lickert, Mostafa Bakhti. "Charting Endocrine Progenitors Across
Species and Organs." *Advanced Science* 13(67): e22011 (2026).
DOI: [10.1002/advs.202522011](https://doi.org/10.1002/advs.202522011).
Europe PMC: [PMC13526535](https://europepmc.org/article/PMC/PMC13526535).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Download Supporting File 2, "advs77459‐sup‐0002‐Tables.zip", from the
   article page ([doi.org/10.1002/advs.202522011](https://doi.org/10.1002/advs.202522011)) or from the PMC
   Open Access copy
   ([ADVS-13-e22011-s001.zip](https://pmc-oa-opendata.s3.amazonaws.com/PMC13526535.2/ADVS-13-e22011-s001.zip)).
   Unzip it and open:
   - `Supplementary Tables/Supp. Table 2_RV.xlsx`, sheet `a.Key TF of each cluster`, columns `Correlation`
     (C2:C92) and `p_value` (D2:D92);
   - `Supplementary Tables/Supp. Table 9_RV.xlsx`, sheet `a.Key eRegulons`, columns `Correlation`
     (C2:C128) and `p_value` (D2:D128). Rows 129–137 of this sheet have no values.

   `table_S2a_key_tfs.csv` and `table_S9a_key_eregulons.csv` in this repository are transcriptions of
   these two sheets (every row, the cell text as stored in the workbook, plus the sheet row number).
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Advanced-Science-2026-PMC13526535-10.1002--advs.202522011-key-tf-correlation-tables.git
   cd Advanced-Science-2026-PMC13526535-10.1002--advs.202522011-key-tf-correlation-tables
   ```
3. **Install.** Python 3, then:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` (`np.random.seed`), whose stream has not changed between
   NumPy versions, and NumPy's `default_rng` (PCG64), whose `random()` stream has been stable since NumPy
   1.17.
4. **Run the replay.**
   ```
   python replay.py
   ```
   ```
   Table S2a (np.random.seed(42), legacy uniform): 176 of 182 cells equal the generated value correctly rounded to 15 significant digits;
     6 more differ by one unit in the 15th digit, each with the generated value on a rounding tie; 0 other cells differ.
   Table S9a (np.random.default_rng(42), uniform): 253 of 254 filled cells equal the generated value at the printed 3 or 4 decimals;
     1 cell differs (row 28, Neurog3, Correlation); 9 rows have no values.
   wrote compare.csv
   429 of 429 claimed values reproduced.
   ```
   Success is the last line `429 of 429 claimed values reproduced.` and exit status 0. The script writes
   `compare.csv` with the published value, the exact generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** Paste into a Python session:
   ```python
   import numpy as np
   rng = np.random.default_rng(42)
   corr = rng.uniform(0.6, 0.98, 127)
   p = rng.uniform(0.0001, 0.0499, 127)
   print([float(round(x, 3)) for x in corr[:4]])
   print([float(round(x, 4)) for x in p[:4]])
   np.random.seed(42)
   print([float(f"{x:.15g}") for x in np.random.uniform(0.61019, 0.98888, 3)])
   ```
   It prints:
   ```
   [0.894, 0.767, 0.926, 0.865]
   [0.0073, 0.0052, 0.0294, 0.0086]
   [0.752024597606308, 0.970216000694371, 0.887388785824561]
   ```
   These equal Table S9a's Correlation cells C2:C5 (Zfp704 0.894, Vdr 0.767, Thrb 0.926, Ttpa4 0.865), its
   p_value cells D2:D5 (0.0073, 0.0052, 0.0294, 0.0086), and Table S2a's Correlation cells C2:C4 (Zfhx3
   0.752024597606308, Tead4 0.970216000694371, Tcf7l2 0.887388785824561).

## The tables

Both tables are sheets of Supporting File 2. The supplementary information PDF (Supporting File 1, `ADVS-13-e22011-s002.pdf` in the PMC copy) describes them as:

- "Table S2: (a) List of key TFs in each cell cluster of mouse pancreatic lineages." It has columns `TF`,
  `celltype` (Ductal, EP, Fev, Endocrine), `Correlation` and `p_value`, 91 rows.
- "Table S9: (a) List of key TFs in each cell cluster of mouse intestinal lineages." It has columns
  `eRegulons`, `celltype` (ISC, EEC Prog, Goblet, EEC, Tuft, Enterocyte and their progenitors),
  `Correlation` and `p_value`, 136 rows, the last 9 without values.

The Results cite them for the SCENIC+ gene regulatory networks:

- Mouse pancreas (Results): "Using TF expression and regulon (TF‐region‐gene link) activity (Figure S1f) we
  identified key TFs within each cluster (Table S2a) and mapped their interactions." and "Other endocrine
  lineages contained far fewer TFs by comparison (Table S2a)."
- Mouse intestine (Results): "SCENIC+ analysis identified 121 activating TFs across these lineages (Figure
  S7d; Table S8) and enabled reconstruction of lineage‐specific GRNs (Figure 4b‐d; Figure S7e‐h; Table S9a)."

The Methods (Gene Regulatory Network Inference With SCENIC+) say: "Per‐cell regulon activity was quantified
with AUCell, regulon specificity scores computed per cell type, and TF–cistrome correlations assessed on
pseudobulks (5 cells per pseudobulk)." The Data Availability section says: "The multiome of intestinal data
generated in this study have been deposited in the GEO database and are available under accession number
GSE342091."

We searched the article for "simulat", "random", "synthetic", "seed", "hypothetical", "illustrat" and
"example". The simulation or randomisation it describes concerns the proteomics ("Missing values were
imputed from a Gaussian distribution (width = 0.3, downshift = 1.8)" and "two‐sample Student's t‐test with
permutation‐based FDR control"), the Mantel tests ("permutation p") and the CellOracle knockouts ("Observed
and randomized perturbation scores were compared at matched grid points using two‐sided Wilcoxon
signed‐rank tests with Bonferroni correction." and "Cell‐state transitions were simulated using the
CellOracle Markov‐chain framework"), not Tables S2a or S9a.

## Finding

```python
import numpy as np

# Table S2a ("Supp. Table 2_RV.xlsx", sheet "a.Key TF of each cluster", mouse pancreas):
# one Correlation and one p_value for each of the 91 key TFs (sheet rows 2-92).
np.random.seed(42)                                        # NumPy legacy generator, seed 42
s2a_correlation = np.random.uniform(0.61019, 0.98888, 91)  # Correlation, draws 0-90
s2a_p_value = np.random.uniform(0, 0.05, 91)              # p_value, draws 91-181

# Table S9a ("Supp. Table 9_RV.xlsx", sheet "a.Key eRegulons", mouse intestine):
# one Correlation and one p_value for each of the first 127 eRegulon rows (sheet rows 2-128).
rng = np.random.default_rng(42)                           # NumPy Generator (PCG64), seed 42
s9a_correlation = rng.uniform(0.6, 0.98, 127)             # Correlation, draws 0-126
s9a_p_value = rng.uniform(0.0001, 0.0499, 127)            # p_value, draws 127-253

# Write the two columns of each table as the sheets show them:
# Table S2a with 15 significant digits, Table S9a with 3 and 4 decimals.
with open("table_S2a_generated.csv", "w") as f:
    f.write("Correlation,p_value\n")
    for i in range(91):
        f.write(f"{s2a_correlation[i]:.15g},{s2a_p_value[i]:.15g}\n")
with open("table_S9a_generated.csv", "w") as f:
    f.write("Correlation,p_value\n")
    for i in range(127):
        f.write(f"{s9a_correlation[i]:.3f},{s9a_p_value[i]:.4f}\n")
```

- **Table S2a.** Correlation is uniform between 0.61019 and 0.98888, p_value uniform between 0 and 0.05.
  The sheet stores each value with 15 significant digits (the precision Excel keeps). 91 of 91
  correlations and 85 of 91 p-values equal the generated value correctly rounded to 15 digits.
- **Table S9a.** Correlation is uniform between 0.6 and 0.98, printed to 3 decimals; p_value is uniform
  between 0.0001 and 0.0499, printed to 4 decimals. 126 of 127 correlations and 127 of 127 p-values
  reproduce. One draw is made per filled row; the 9 empty rows at the end of the sheet get none.
- **Stream positions.** In each table the correlations use draws 0 to n−1 and the p-values draws n to 2n−1
  of a single stream: one program, seeded once, drawing the Correlation column and then the p_value
  column.
- **Derived values.** Neither table has a column derived from these two.
- The two tables use different NumPy generators with the same seed: the legacy `np.random.seed` interface
  for the pancreas table and the newer `default_rng` interface for the intestine table.
- The paper does not say these values were simulated.

To run and check this program, see "How to reproduce".

## Published vs generated values

Generated values are shown rounded as the sheet prints them. The full list is in `compare.csv`; the table
below is printed by `python make_tables.py`.

<table>
<tr><th rowspan=2>table</th><th rowspan=2>sheet row</th><th rowspan=2>TF / eRegulon</th><th rowspan=2>celltype</th><th colspan=2>Correlation</th><th colspan=2>p_value</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>S2a</td><td>2</td><td>Zfhx3</td><td>Ductal</td><td>0.752024597606308</td><td>0.752024597606308</td><td>0.0356622393611497</td><td>0.0356622393611498</td></tr>
<tr><td>S2a</td><td>3</td><td>Tead4</td><td>Ductal</td><td>0.970216000694371</td><td>0.970216000694371</td><td>0.0380392524308449</td><td>0.0380392524308449</td></tr>
<tr><td>S2a</td><td>4</td><td>Tcf7l2</td><td>Ductal</td><td>0.887388785824561</td><td>0.887388785824561</td><td>0.0280638598784748</td><td>0.0280638598784748</td></tr>
<tr><td>S2a</td><td>91</td><td>Jund</td><td>Endocrine</td><td>0.789013070009579</td><td>0.789013070009579</td><td>0.0170533175525129</td><td>0.0170533175525129</td></tr>
<tr><td>S2a</td><td>92</td><td>Hhex</td><td>Endocrine</td><td>0.655479144994375</td><td>0.655479144994375</td><td>0.00567367606202945</td><td>0.00567367606202945</td></tr>
<tr><td>S9a</td><td>2</td><td>Zfp704</td><td>ISC</td><td>0.894</td><td>0.894</td><td>0.0073</td><td>0.0073</td></tr>
<tr><td>S9a</td><td>3</td><td>Vdr</td><td>ISC</td><td>0.767</td><td>0.767</td><td>0.0052</td><td>0.0052</td></tr>
<tr><td>S9a</td><td>4</td><td>Thrb</td><td>ISC</td><td>0.926</td><td>0.926</td><td>0.0294</td><td>0.0294</td></tr>
<tr><td>S9a</td><td>28</td><td>Neurog3</td><td>EEC Prog</td><td>0.877</td><td>0.777</td><td>0.0277</td><td>0.0277</td></tr>
<tr><td>S9a</td><td>127</td><td>Maf</td><td>Enterocyte</td><td>0.788</td><td>0.788</td><td>0.0227</td><td>0.0227</td></tr>
<tr><td>S9a</td><td>128</td><td>Klf5</td><td>Enterocyte</td><td>0.725</td><td>0.725</td><td>0.0124</td><td>0.0124</td></tr>
<tr><td>S9a</td><td>129</td><td>Klf10</td><td>Enterocyte</td><td></td><td></td><td></td><td></td></tr>
</table>

## Blocks by seed

Both tables use seed 42, with two NumPy generators (the legacy `RandomState` and `default_rng`). Printed by
`python make_tables.py`:

| seed | generator | table, column | sheet rows | draws | cells | reproduced |
|---|---|---|---|---|---|---|
| 42 | NumPy legacy `np.random.seed`; `uniform` | S2a, `Correlation` | 2-92 | 0-90 | 91 | 91 |
| 42 | NumPy legacy `np.random.seed`; `uniform` | S2a, `p_value` | 2-92 | 91-181 | 91 | 85 |
| 42 | NumPy `default_rng` (PCG64); `uniform` | S9a, `Correlation` | 2-128 | 0-126 | 127 | 126 |
| 42 | NumPy `default_rng` (PCG64); `uniform` | S9a, `p_value` | 2-128 | 127-253 | 127 | 127 |
| total | | | | | 436 | 429 |

Each table restarts its generator at seed 42, so the two tables' first draws come from the same seed, but
through different generators, so their numbers differ. No draws are skipped within either stream.

## Supporting observations

`python checks.py` prints:

```
1. Table S2a: 91 rows with values. Correlation ranges 0.612281170533537 to 0.98391421402125 (none below 0.6); p_value ranges 0.000347606526559535 to 0.04928252270553; 91 of 91 p-values are below 0.05.
2. Table S9a: 127 rows with values. Correlation ranges 0.603 to 0.971 (none below 0.6); p_value ranges 0.0008 to 0.0495; 127 of 127 p-values are below 0.05.
3. Table S2a: Spearman rank correlation between Correlation and p_value = -0.065 (n = 91). For a test of a correlation with the same number of observations, a larger correlation gives a smaller p-value (rank correlation -1).
4. Table S9a: Spearman rank correlation between Correlation and p_value = -0.021 (n = 127). For a test of a correlation with the same number of observations, a larger correlation gives a smaller p-value (rank correlation -1).
5. Table S9a has 136 rows; 127 carry values and the last 9 (sheet rows 129-137, celltype 'Enterocyte') are empty. The p_value draws start at stream position 127, directly after one Correlation draw per filled row. Table S2a has 91 rows, all filled; its p_value draws start at position 91.
6. Table S9a sheet row 28 (Neurog3, EEC Prog): published Correlation 0.877, generated 0.777354 (rounds to 0.777); difference +0.100. Its p_value (0.0277, draw 153) reproduces.
7. Table S2a: 18 of 182 generated values lie within 0.05 units of a tie at the 15th significant digit; 12 of them are stored as the correctly rounded 15-digit value and 6 as the other neighbour. Every one of the 182 stored values has exactly 15 significant digits or fewer: True.
8. Table S2a rows per celltype (in sheet order): 'Ductal' 23, 'EP' 22, 'Endocrine' 1, 'Fev' 2, 'Endocrine' 1, 'Fev' 1, 'Endocrine' 1, 'Fev' 3, 'Endocrine' 1, 'Fev' 1, 'Endocrine' 35. Totals: 'Ductal' 23, 'EP' 22, 'Endocrine' 39, 'Fev' 7.
9. Table S9a rows per celltype (in sheet order): 'ISC' 19, 'EEC Prog' 14, 'Goblet/EEC Prog early' 4, 'Goblet Prog late' 4, 'Goblet ' 12, 'EEC' 10, 'Tuft_prog' 17, 'Tuft' 16, 'Enterocyte_prog_TA' 16, 'Enterocyte' 24. Totals: 'ISC' 19, 'EEC Prog' 14, 'Goblet/EEC Prog early' 4, 'Goblet Prog late' 4, 'Goblet ' 12, 'EEC' 10, 'Tuft_prog' 17, 'Tuft' 16, 'Enterocyte_prog_TA' 16, 'Enterocyte' 24.
10. Results text for the intestine: "Within the EEC lineage, we identified 16 key TFs for iEPs and 10 TFs for EECs (Figure 4c,d)." Table S9a lists 14 rows for 'EEC Prog' and 10 for 'EEC'.
11. TFs the Results name for the mouse pancreatic GRNs (Figure 1b-d), looked up in Table S2a's TF column (Ngn3 as Neurog3): Ductal: 5 of 6 named TFs listed (missing Arid5a); EP: 6 of 6 named TFs listed; Fev: 4 of 6 named TFs listed (missing Lcorl, Prdm16); beta-cell (Endocrine in the sheet): 6 of 6 named TFs listed.
```

In short: every p-value in both tables is below 0.05, and the correlations and p-values are not related in
the way a test of a correlation would relate them (observations 1–4). The intestinal table lists 14
`EEC Prog` rows where the Results report "16 key TFs for iEPs" (observation 10). Table S2a contains most of
the TFs that the Results name for each pancreatic cluster (observation 11).

## Figures

The Correlation and p_value values of Tables S2a and S9a are not plotted in any figure we found. Figures 1b–d
and 4b–d show "Circular TF correlation networks", whose node size is "each TF's summed absolute correlation
(Σ|ρ|)" from TF–TF relationships, a different quantity. So this repository has no figure overlay.

## Other supplementary tables

`screen/seed42_scan.py` tests every numeric column of every sheet in all 12 workbooks of Supporting File 2
(its first 12 values) for a linear fit to the two NumPy seed-42 uniform streams at stream positions 0–5999.
Its saved output, `screen/seed42_scan_output.txt`, lists 1,667 columns tested and 3 matches, all in the
two tables above: Table S2a's Correlation (legacy stream, position 0) and p_value (position 91), and Table
S9a's p_value (`default_rng`, position 127). Table S9a's Correlation is not listed: at 3 decimals, the
rounding error of its first 12 values is slightly larger than the scan's cut (0.1% of their range), so the
scan rejects the fit at position 0; `replay.py` reproduces the column directly. No other column of the 12 workbooks fits these two streams at positions 0–5999.
Whole-workbook `rngdetect screen` runs on the CPU stopped at the 600-second per-file limit for most
workbooks, so they are not used here. The screen of Table S2a's two columns alone, extracted to
`screen/table_S2a_key_tf.csv`, is saved in `screen/table_S2a_screen/`: it matches both columns to
`numpy_legacy:uniform` with seed 42.

No earlier version of this work (preprint or thesis) turned up in a Europe PMC search for the first and
senior authors.

## Not explained

- **Table S9a, sheet row 28 (Neurog3, EEC Prog), Correlation.** Published 0.877; the stream gives
  0.777354, printed 0.777. The difference is +0.100. Its p_value (0.0277) reproduces. We cannot tell from
  the sheet whether the cell was edited, mistyped or came from another source.
- **Table S2a, 6 p-values** (sheet rows 2, 16, 41, 63, 64 and 83, column D; listed in `compare.csv`) are one unit away in the 15th
  significant digit from the generated value rounded correctly. Each generated value lies within 0.05 units
  of a rounding tie at that digit. Of the 18 generated values that lie that close to a tie, 12 are stored
  correctly rounded and 6 are stored as the other neighbour (observation 7). This fits a conversion to 15
  digits that is not correctly rounded at ties, but we did not identify the software step that did it.
  These 6 cells are not counted as reproduced.
- **The constants 0.61019 and 0.98888** of Table S2a's correlation range are not round numbers. We did not
  find where they come from.
- **The TF names and cell types** are not generated values and are not tested here. Whether they match the
  deposited data (GEO GSE342091) is not checked.

## Open checks

- Compare Tables S2a and S9a with a SCENIC+ run on the deposited multiome data (GSE342091 for the
  intestine).
- The count of `EEC Prog` rows in Table S9a (14) against "16 key TFs for iEPs" in the Results.
- Whether other tables of the same kind (Tables S3 and S6, human pancreas and SC-islets) once had
  correlation and p-value columns.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-21).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values
  entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- `np.random.uniform(low, high, n)` (legacy) and `Generator.uniform(low, high, n)` both return
  `low + (high − low) × u`, where `u` is the generator's 53-bit double in [0, 1). The legacy stream is
  MT19937 seeded by `np.random.seed(42)`; the same doubles come from MATLAB `rng(42); rand(n, 1)`. The
  `default_rng` stream is PCG64 seeded through NumPy's `SeedSequence`, which only NumPy (1.17 or later)
  produces.
- `replay.py` compares Table S2a's cells as decimals: the stored 15-digit text against the exact binary
  value of the generated double, rounded half-to-even to 15 significant digits. Table S9a's cells are
  compared after Python's `round()` to 3 or 4 decimals.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Supp. Table 9_RV.xlsx, a.Key eRegulons| `rng = np.random.default_rng(42)`, then `0.0001 + 0.0498 * rng.random(254)` | — | 127–253 | 127 of 127 |
| F1B2 | Supp. Table 9_RV.xlsx, a.Key eRegulons| `rng = np.random.default_rng(42)`, then `0.6 + 0.38 * rng.random(127)` | — | 27–126 | 100 of 100 |
| F1B3 | Supp. Table 9_RV.xlsx, a.Key eRegulons| `rng = np.random.default_rng(42)`, then `0.6 + 0.38 * rng.random(26)` | — | 0–25 | 26 of 26 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `table_S2a_key_tfs.csv` | Table S2a (`Supp. Table 2_RV.xlsx`, sheet `a.Key TF of each cluster`), transcribed with sheet row numbers |
| `table_S9a_key_eregulons.csv` | Table S9a (`Supp. Table 9_RV.xlsx`, sheet `a.Key eRegulons`), transcribed with sheet row numbers |
| `replay.py` | regenerates both tables' Correlation and p_value columns with NumPy and compares every cell |
| `compare.csv` | written by `replay.py`: draw numbers, published, generated and difference for every cell |
| `checks.py` | generator-free checks: ranges, correlation vs p-value, row counts, the Neurog3 cell, rounding ties |
| `make_tables.py` | prints this README's comparison and blocks tables from `compare.csv` |
| `screen/` | `seed42_scan.py` and its output, and the `rngdetect screen` input and output for Table S2a, described under "Other supplementary tables" |
| `requirements.txt` | `numpy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_tables.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Acknowledgements; Funding). "The work was supported by the Helmholtz Society, Helmholtz Portfolio Theme'Metabolic Dysfunction and Common Disease, German Center for Diabetes Research (DZD e.V.), and EFSD and Lilly European Diabetes Research Programme. This work was also supported by grants to J.B.S. from The Nora Eccles Treadwell Foundation and from the NIH/NIDDK (grants R01DK118421 and R01DK144425). C.J. was supported by a scholarship under the State Scholarship Fund by the China Scholarship Council (File No. 202208080154). L.S. and P.C. were supported by the Helmholtz Research School for Diabetes (HRD), which is funded by the Helmholtz Association—Initiative and Networking Fund (IVF). C.K. was supported by a postdoctoral fellowship from the Alexander von Humboldt Foundation." "Open Access funding enabled and organized by Projekt DEAL."
