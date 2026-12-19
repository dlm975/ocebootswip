import numpy as np, json, os, sys
from PIL import Image
from scipy.ndimage import gaussian_filter1d
import wrap
P = np.array(json.load(open('pose.json')))
R = P[:, 4].copy(); R[64:] = 44.0
R[:64] = gaussian_filter1d(np.concatenate([R[:64], [44.0] * 8]), 3)[:64]
P[:, 4] = R
for c in range(4): P[:, c] = gaussian_filter1d(P[:, c], 0.8)  # take out hand-marking jitter
json.dump(P.tolist(), open('pose_final.json', 'w'))
sets = sys.argv[1:] or ['stud-film-', 'stud-film-adidas-']
for s in sets:
    od = 'out/' + s; os.makedirs(od, exist_ok=True)
    for f in range(257):
        im = np.array(Image.open('/home/user/ocebootswip/assets/%s%03d.webp' % (s, f)).convert('RGB')).astype(np.float32)
        M, C, Rr = P[f, :2], P[f, 2:4], P[f, 4]
        L = np.linalg.norm(C - M)
        o, _ = wrap.render(im, M, C, Rr, (22, 22, 22), center=True)
        Image.fromarray(o.clip(0, 255).astype(np.uint8)).save(od + '%03d.png' % f)
    print('done', s)
