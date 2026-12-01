# Sock conversion — add-on film (product page add-ons)

The sock conversion tile plays a photoreal film: the boot (with its knit sock collar) floats, the
camera eases back, a pair of scissors snips round the collar just above the heel counter, the cut
knit frays with loose threads, the severed collar lifts off and leaves the frame, the scissors go,
then the boot drops and lands firmly on the floor as the low-cut version, the fray settled into a
clean finished edge (the client's cut photo).

## Footage (take 2, 1 Dec 2026)
- Higgsfield, Seedance 2.5, omni_reference, 6 s, 1080p, no audio (96 credits; job
  709a2ea8-988b-4fef-8d90-fc8497468639). First and last frames pinned (`start.png` / `end.png`, the
  earlier motion preview's `render(0)` / `render(1)`, whitened with `whiten.py`), plus two of the
  client's photos of this exact boot as image references.
- Asked for: crisp white knit in neutral light; small scissors fully in frame from the first frame;
  only a very slight soft fluff on the cut (take 1's long frayed threads were too much); collar lifts
  away out of frame; boot drops and lands with a clean finished edge.
- Post, per frame: background lifted to white (curves 0.935 -> 1), 1024x576; `whiten.py` takes any
  yellow/cream cast out of the knit; tone lift `curves=0/0 0.2/0.17 0.5/0.62 0.75/0.88 0.92/0.955 1/1`
  + saturation 1.1 so the knit reads crisp white (the floor shadow kept); `clean_bg.py` snaps the
  near-white vignette to pure white. Frames 0-120 kept (still after ~5 s), one optical-flow
  in-between per frame (`docs/stud-spill/interp_dis.py`, factor 2) -> 241 frames
  `assets/sock-film-000..240.webp` (WebP q68, ~3.7 MB).

## On the page
- `snippets/addon-film.liquid` (kind 'sock'): scrubbed by scroll like the studs; in the add-ons popup
  it plays once on open at 48 fps (about 5 s). Title "Sock / Conversion:" scales 1.08 -> 1 over
  frames 0–60.
- Add to cart: bottom-right like the studs. Over all 241 frames nothing enters the bottom-right box
  (22% wide, 15% high).

## Earlier version
The first take was a drawn/cut-out motion (`build.py`, `split.py`, `geom.json`, `render_all.js`): photo
A cut along P1 (796,900) – P2 (1300,584), the collar flicked off, the boot dropped and cross-faded to
photo B. Kept for reference; its two end frames are the pinned frames above.
