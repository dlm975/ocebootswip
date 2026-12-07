import numpy as np, cv2, sys
from PIL import Image
L = np.array(Image.open('oce.png').convert('RGBA')).astype(np.float32)
m = (L[..., :3].mean(-1) / 255) * (L[..., 3] / 255)
ys, xs = np.where(m > 0.5); m = m[ys.min():ys.max()+1, xs.min():xs.max()+1]
LOGO = m  # 1 = ink
ASP = LOGO.shape[1] / LOGO.shape[0]
ANG = np.radians(38)

def render(img, M, C, R, ink, t0=0.22, ss=3, center=False, alpha=0.94):
    """img float RGB 0..255; M mouth centre, C closed-end tip; R tube radius (px)."""
    h, w = img.shape[:2]
    M = np.array(M, float); C = np.array(C, float)
    ax = C - M; Lax = np.linalg.norm(ax); a = ax / Lax
    n = np.array([-a[1], a[0]])          # normal
    if n[1] < 0: n = -n                   # letters' "down" points down the screen
    hgt = 2 * R * np.sin(ANG)             # apparent letter height across the tube
    length = hgt * ASP * 0.92
    s0 = Lax * t0 + (Lax * (1 - t0) - R - Lax * t0 - length) / 2 + Lax * t0 * 0  # centred between t0 and dome
    s0 = Lax * t0 + ((Lax - R) - Lax * t0 - length) / 2
    if center: s0 = (Lax - length) / 2
    yy, xx = np.mgrid[0:h*ss, 0:w*ss].astype(np.float32) / ss
    px = xx - M[0]; py = yy - M[1]
    s = px * a[0] + py * a[1]; d = px * n[0] + py * n[1]
    u = (s - s0) / length
    sinth = np.clip(d / R, -1, 1); th = np.arcsin(sinth)
    v = th / ANG
    ok = (u >= 0) & (u <= 1) & (np.abs(v) <= 1)
    lu = np.clip(u * (LOGO.shape[1] - 1), 0, LOGO.shape[1] - 1).astype(np.float32)
    lv = np.clip((v + 1) / 2 * (LOGO.shape[0] - 1), 0, LOGO.shape[0] - 1).astype(np.float32)
    al = cv2.remap(LOGO, lu, lv, cv2.INTER_LINEAR) * ok
    al = al * (0.75 + 0.25 * np.cos(th))  # ink catches less light toward the edges
    al = cv2.resize(al, (w, h), interpolation=cv2.INTER_AREA)[..., None] * alpha
    col = np.array(ink, np.float32)
    return img * (1 - al) + col * al, al

if __name__ == '__main__':
    out = []
    for f, M, C, R in [(64, (318, 292), (818, 291), 44), (240, (472, 318), (893, 82), 42)]:
        im = np.array(Image.open('/home/user/ocebootswip/assets/stud-film-%03d.webp' % f).convert('RGB')).astype(np.float32)
        row = []
        for ink in [(250, 250, 250), (18, 18, 18)]:
            o, _ = render(im, M, C, R, ink)
            row.append(o)
        out.append(np.concatenate(row, 1))
    Image.fromarray(np.concatenate(out, 0).clip(0, 255).astype(np.uint8)).save('mock.png')
