"""Test every numeric column (first 12 values) of every sheet in the 12 supplementary workbooks for an
affine fit (value = a + b * u, max residual <= 0.1% of the range of the 12 values) to the NumPy seed-42
uniform streams (legacy RandomState and default_rng), at stream offsets 0-5999.
Usage: python screen/seed42_scan.py "sources/zip/Supplementary Tables" (needs openpyxl; sources/ is not published)."""
import sys, glob, numpy as np, openpyxl
from numpy.lib.stride_tricks import sliding_window_view as sw
d = sys.argv[1]
N = 6000; K = 12
streams = {"legacy42": np.random.RandomState(42).random_sample(N + K),
           "pcg42": np.random.default_rng(42).random(N + K)}
W = {k: sw(v, K)[:N] for k, v in streams.items()}
ncols = 0; hits = []
for f in sorted(glob.glob(d + "/*.xlsx")):
    wb = openpyxl.load_workbook(f, read_only=True)
    for ws in wb:
        cols = {}
        for r in ws.iter_rows(values_only=True):
            for j, v in enumerate(r):
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    cols.setdefault(j, []).append(float(v))
                elif v not in (None, ""):
                    cols.setdefault(j, [])
        for j, v in cols.items():
            v = np.array(v)
            if len(v) < K or np.ptp(v[:K]) == 0 or len(set(v[:K])) < K - 2:
                continue
            ncols += 1
            x = v[:K]
            for name, w in W.items():
                um = w.mean(1, keepdims=True); xm = x.mean()
                b = ((w - um) * (x - xm)).sum(1) / ((w - um) ** 2).sum(1)
                a = xm - b * um[:, 0]
                res = np.abs(x - (a[:, None] + b[:, None] * w)).max(1)
                o = int(np.argmin(res))
                if res[o] <= 1e-3 * np.ptp(x):
                    hits.append((f.split('/')[-1], ws.title, j, name, o, a[o], b[o], res[o]))
print("columns tested:", ncols)
for h in hits: print(h)
