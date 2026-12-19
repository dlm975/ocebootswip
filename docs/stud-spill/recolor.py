"""Recolour the black studs in the stud-film frames to the Adidas slime green.

recolor.py IN_DIR OUT_DIR [i i i ...]   (IN_DIR: f-%04d.png, any size; output 1024x576 PNG)
The rubber is the big dark, unsaturated blobs. Thin dark lines (thread grooves, cap knurl, glass
edges) are removed from the mask by a morphological opening, so the metal and glass keep their
colour. Shading is kept: the rubber's own brightness drives a dark-green -> neon -> lime ramp.
"""
import sys, os
import cv2
import numpy as np

src, out = sys.argv[1], sys.argv[2]
idx = [int(x) for x in sys.argv[3:]] or sorted(int(f[2:6]) for f in os.listdir(src) if f.startswith('f-'))
os.makedirs(out, exist_ok=True)

# Ramp stops (BGR), sampled from the client's green studs photo: deep shade, body, glow, highlight
STOPS = np.array([
    [0, 70, 20],
    [10, 175, 50],
    [25, 235, 95],
    [150, 255, 205],
], np.float32)
POS = np.array([0.0, 0.28, 0.62, 1.0], np.float32)


def ramp(t):
    t = np.clip(t, 0, 1)
    outc = np.empty(t.shape + (3,), np.float32)
    for c in range(3):
        outc[..., c] = np.interp(t, POS, STOPS[:, c])
    return outc


for i in idx:
    img = cv2.imread(os.path.join(src, f'f-{i:04d}.png'))
    img = cv2.resize(img, (1024, 576), interpolation=cv2.INTER_AREA)
    f = img.astype(np.float32)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    L = f.mean(2)
    sat = hsv[..., 1].astype(np.float32)

    dark = ((L < 95) & (sat < 90)).astype(np.uint8)
    # drop thin dark structures (threads, knurl, glass edges); keep the rubber bodies
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    body = cv2.morphologyEx(dark, cv2.MORPH_OPEN, k)
    # Rubber always has a near-black core; the cap's dark inside never gets below ~L 25
    n, lab, stats, _ = cv2.connectedComponentsWithStats(body, 8)
    for c in range(1, n):
        x, y, w, h, area = stats[c]
        sub = lab[y:y + h, x:x + w] == c
        v = L[y:y + h, x:x + w][sub]
        if np.percentile(v, 5) > 22 and (v < 20).sum() < 15:
            body[y:y + h, x:x + w][sub] = 0
    # grow into the rubber's lighter rim and highlights, but only over not-too-bright, unsaturated pixels
    grown = cv2.dilate(body, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    rim = (grown > 0) & (L < 175) & (sat < 60)
    mask = (body > 0) | rim
    # silver: bright, cool-neutral pixels inside the grown area stay metal
    m = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 1.2)

    # brightness of the rubber -> position on the ramp (black rubber spans ~5..150)
    t = np.power(np.clip((L - 4) / 150, 0, 1), 0.75)
    green = ramp(t)
    res = f * (1 - m[..., None]) + green * m[..., None]
    cv2.imwrite(os.path.join(out, f'g-{i:04d}.png'), np.clip(res, 0, 255).astype(np.uint8))
print('done', len(idx))
