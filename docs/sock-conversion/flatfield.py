"""Flatten a near-static studio backdrop (vignette, horizon) to pure white.

flatfield.py IN_DIR OUT_DIR
The empty backdrop is estimated per pixel as a high percentile over all frames (the subject moves,
the backdrop does not), smoothed heavily, and every frame is divided by it: the backdrop goes to
255 everywhere, the subject keeps its own shading, a contact shadow stays as a relative darkening.
"""
import sys, os
import cv2
import numpy as np

src, dst = sys.argv[1], sys.argv[2]
files = sorted(f for f in os.listdir(src) if f.endswith('.png'))
stack = np.stack([cv2.imread(os.path.join(src, f)).astype(np.float32) for f in files[::2]])
plate = np.percentile(stack, 92, axis=0)
del stack
# smooth: the backdrop is a soft gradient; remove any subject left in the estimate
plate = cv2.GaussianBlur(plate, (0, 0), 25)
plate = np.maximum(plate, 60)
os.makedirs(dst, exist_ok=True)
cv2.imwrite(os.path.join(dst, '_plate.png'), plate.astype(np.uint8))
for f in files:
    im = cv2.imread(os.path.join(src, f)).astype(np.float32)
    out = np.clip(im / plate * 255 * 1.01, 0, 255)
    cv2.imwrite(os.path.join(dst, f), out.astype(np.uint8))
print('flattened', len(files))
