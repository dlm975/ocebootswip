"""Pull the yellow cast out of the boot's knit so it reads crisp white; leave the pink, teal, purple
and blue untouched. whiten.py IN OUT  (files or directories of PNGs)

Pixels that are light and only slightly coloured with a yellow/cream hue (the knit, laces, sock) are
desaturated towards neutral and lifted a touch. Strongly coloured pixels and other hues are left.
"""
import sys, os
import cv2
import numpy as np


def grade(bgr):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
    h, s, v = hsv[..., 0] * 2, hsv[..., 1] / 255, hsv[..., 2] / 255  # h in degrees
    # the cast: yellow / cream / greenish-cream hues (about 20-100 deg) at low-mid saturation
    cast = np.clip(1 - np.abs(h - 58) / 42, 0, 1) * np.clip(1 - (s - 0.18) / 0.22, 0, 1)
    # already-neutral greys (the knit in shade); hue is meaningless for these
    neutral = np.clip(1 - s / 0.06, 0, 1)
    # light-ish areas only (the knit), not the dark soleplate shadows or scissor handles
    light = np.clip((v - 0.42) / 0.22, 0, 1)
    # soften the masks so graded and ungraded areas blend (no hard edge where the pink fades out)
    cast = cv2.GaussianBlur(cast, (0, 0), 2.5)
    light = cv2.GaussianBlur(light, (0, 0), 2.5)
    w = cv2.GaussianBlur(np.maximum(cast, neutral) * light, (0, 0), 2.5)
    # drop the tint, then lift towards white keeping the shading (compressed, not flattened)
    s2 = s * (1 - 0.95 * cast * light)
    v2 = v + w * np.clip(0.97 - v, 0, None) * 0.6
    hsv[..., 1] = np.clip(s2, 0, 1) * 255
    hsv[..., 2] = np.clip(v2, 0, 1) * 255
    return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)


src, dst = sys.argv[1], sys.argv[2]
if os.path.isdir(src):
    os.makedirs(dst, exist_ok=True)
    files = sorted(f for f in os.listdir(src) if f.endswith('.png'))
    for f in files:
        cv2.imwrite(os.path.join(dst, f), grade(cv2.imread(os.path.join(src, f))))
    print('graded', len(files))
else:
    cv2.imwrite(dst, grade(cv2.imread(src)))
    print('graded 1')
