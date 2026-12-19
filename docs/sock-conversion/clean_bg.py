import sys, os, cv2, numpy as np
src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
for f in sorted(os.listdir(src)):
    im = cv2.imread(os.path.join(src, f)).astype(np.float32)
    lo = im.min(2)
    # near-white (every channel above ~232) eases to pure white; fully white above ~246
    k = np.clip((lo - 232) / 14, 0, 1)[..., None]
    out = im * (1 - k) + 255 * k
    cv2.imwrite(os.path.join(dst, f), out.astype(np.uint8))
print('cleaned', len(os.listdir(dst)))
