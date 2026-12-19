import numpy as np, json
from scipy.interpolate import PchipInterpolator
d = json.load(open('keys.json'))
K = {int(k): v for k, v in d['keys'].items()}; F = {int(k): v for k, v in d['fit'].items()}
rows = []
lastR = 44
for f in sorted(K):
    M, C = np.array(K[f][0], float), np.array(K[f][1], float)
    a = (C - M) / np.linalg.norm(C - M); n = np.array([-a[1], a[0]])
    fit = [x for x in F[f] if x[0] < 0.65 and x[2] > 20]
    if fit:
        off = np.median([x[1] for x in fit]); R = np.median([x[2] for x in fit])
        if abs(off) > 15: off = 0
        lastR = R
    else:
        off, R = 0, lastR
    M2, C2 = M + n * off, C + n * off
    rows.append([f, *M2, *C2, R])
rows = np.array(rows)
fr = np.arange(257)
P = np.stack([PchipInterpolator(rows[:, 0], rows[:, i])(fr) for i in range(1, 6)], 1)
json.dump(P.tolist(), open('pose.json', 'w'))
for f in (0, 40, 64, 100, 112, 124, 200, 256): print(f, np.round(P[f], 1))
