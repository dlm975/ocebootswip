"""Optical-flow frame interpolation (OpenCV DIS, Super-SloMo style flow mixing).

interp_dis.py SRC_DIR OUT_DIR FACTOR [first last]
SRC_DIR holds src-%04d.png (0-based). Writes out-%05d.png: for each source pair, the source frame
then FACTOR-1 in-betweens; the last source frame closes the run.
"""
import sys, os
import cv2
import numpy as np

src, out, k = sys.argv[1], sys.argv[2], int(sys.argv[3])
files = sorted(f for f in os.listdir(src) if f.startswith('src-'))
first = int(sys.argv[4]) if len(sys.argv) > 4 else 0
last = int(sys.argv[5]) if len(sys.argv) > 5 else len(files) - 1
os.makedirs(out, exist_ok=True)

dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
dis.setFinestScale(0)
dis.setPatchSize(12)
dis.setPatchStride(4)
dis.setGradientDescentIterations(25)
dis.setVariationalRefinementIterations(10)


def load(i):
    return cv2.imread(os.path.join(src, f'src-{i:04d}.png'))


def warp(img, flow):
    h, w = flow.shape[:2]
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    return cv2.remap(img, gx + flow[..., 0], gy + flow[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


n = 0
for i in range(first, last):
    a, b = load(i), load(i + 1)
    ga, gb = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)
    f01 = dis.calc(ga, gb, None)
    f10 = dis.calc(gb, ga, None)
    cv2.imwrite(os.path.join(out, f'out-{n:05d}.png'), a); n += 1
    for j in range(1, k):
        t = j / k
        ft0 = -(1 - t) * t * f01 + t * t * f10
        ft1 = (1 - t) * (1 - t) * f01 - t * (1 - t) * f10
        wa, wb = warp(a, ft0), warp(b, ft1)
        # where the two warps disagree strongly (occlusion / bad flow), lean on the nearer frame
        diff = np.abs(wa.astype(np.int16) - wb.astype(np.int16)).max(2).astype(np.float32)
        conf = cv2.GaussianBlur(np.clip((diff - 30) / 60, 0, 1), (0, 0), 6)[..., None]
        near = wa if t < 0.5 else wb
        mid = (1 - t) * wa.astype(np.float32) + t * wb.astype(np.float32)
        img = mid * (1 - conf) + near.astype(np.float32) * conf
        cv2.imwrite(os.path.join(out, f'out-{n:05d}.png'), np.clip(img, 0, 255).astype(np.uint8)); n += 1
cv2.imwrite(os.path.join(out, f'out-{n:05d}.png'), load(last))
print('wrote', n + 1)
