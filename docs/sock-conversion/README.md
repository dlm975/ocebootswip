# Sock conversion — add-on film (product page add-ons)

The sock conversion tile plays a photoreal film: the boot (with its knit sock collar) floats, the
camera eases back, a pair of scissors snips round the collar just above the heel counter, the cut
knit frays with loose threads, the severed collar lifts off and leaves the frame, the scissors go,
then the boot drops and lands firmly on the floor as the low-cut version, the fray settled into a
clean finished edge (the client's cut photo).

## Footage (30 Nov 2026)
- Higgsfield, Seedance 2.5, omni_reference, 6 s, 1080p, no audio (96 credits). First frame and last
  frame pinned: `start.png` / `end.png` here, rendered from the earlier motion preview (`build.py` ->
  sock.html, `render(0)` and `render(1)`), so the boot's start and end poses match the brief. Two
  of the client's photos of this exact boot (lateral and medial sides) as image references.
- Prompt: see the generation in the client's Higgsfield account (job a5921160-01ff-4a55-8643-
  cdbae5c40061); in short, the above, white seamless background, no hands, no text.
- Post: background lifted to pure white (curves 0.935 -> 1), scaled to 1024x576, frames 0-120 kept
  (it is still after ~5 s), one optical-flow in-between per frame (`docs/stud-spill/interp_dis.py`,
  factor 2) -> 241 frames `assets/sock-film-000..240.webp` (WebP q68, ~4.2 MB).

## On the page
- `snippets/addon-film.liquid` (kind 'sock'): scrubbed by scroll like the studs; in the add-ons popup
  it plays once on open at 48 fps (about 5 s). Title "Sock / Conversion:" scales 1.08 -> 1 over
  frames 0–60.
- Add to cart: bottom-right like the studs. Over all 241 frames nothing enters the bottom-right box
  (19% wide, 15% high).

## Earlier version
The first take was a drawn/cut-out motion (`build.py`, `split.py`, `geom.json`, `render_all.js`): photo
A cut along P1 (796,900) – P2 (1300,584), the collar flicked off, the boot dropped and cross-faded to
photo B. Kept for reference; its two end frames are the pinned frames above.
