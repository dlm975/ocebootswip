import numpy as np, cv2, json
A = '/home/user/ocebootswip/assets/stud-film-%03d.webp'
# rough hand marks: frame: (lip centre M, dome tip C) ; early close-ups: C extrapolated
K = {0: ((195, 445), (1180, -25)), 8: ((205, 426), (1110, 40)), 16: ((220, 385), (1015, 159)),
     24: ((255, 361), (968, 181)), 32: ((275, 335), (925, 232)), 40: ((283, 311), (878, 251)),
     48: ((308, 300), (842, 278)), 56: ((315, 296), (826, 291)), 64: ((318, 292), (818, 291)),
     72: ((318, 292), (818, 290)), 88: ((293, 292), (818, 294)), 100: ((322, 300), (852, 245)),
     106: ((358, 306), (866, 220)), 112: ((403, 320), (888, 160)), 118: ((428, 326), (893, 126)),
     124: ((460, 318), (895, 85)), 132: ((468, 321), (895, 81)), 152: ((468, 320), (895, 80)),
     184: ((470, 321), (896, 79)), 216: ((470, 318), (895, 80)), 256: ((470, 321), (896, 76))}
def refine(f, M, C):
    g = cv2.imread(A % f, cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255
    h, w = g.shape
    M = np.array(M, float); C = np.array(C, float)
    a = (C - M) / np.linalg.norm(C - M); n = np.array([-a[1], a[0]])
    L = np.linalg.norm(C - M)
    res = []
    for t0 in (0.3, 0.42, 0.55, 0.68):
        ts = np.linspace(t0, t0 + 0.08, 12)
        ds = np.arange(-L * 0.16, L * 0.16, 0.5)
        P = M[None, None] + (ts[:, None, None] * L) * a + ds[None, :, None] * n
        vals = cv2.remap(g, P[..., 0].astype(np.float32), P[..., 1].astype(np.float32), cv2.INTER_LINEAR, borderValue=1.0)
        ok = (P[..., 0] >= 0) & (P[..., 0] < w) & (P[..., 1] >= 0) & (P[..., 1] < h)
        if ok.mean() < 0.9: continue
        prof = np.median(vals, 0)
        dark = np.where(prof < 0.9)[0]
        if len(dark) < 4: continue
        lo, hi = ds[dark[0]], ds[dark[-1]]
        res.append((t0 + 0.04, (lo + hi) / 2, (hi - lo) / 2))
    return res
out = {}
for f, (M, C) in K.items():
    r = refine(f, M, C)
    out[f] = r
    print(f, [(round(t, 2), round(c, 1), round(R, 1)) for t, c, R in r])
json.dump({'keys': {k: v for k, v in K.items()}, 'fit': out}, open('keys.json', 'w'))
