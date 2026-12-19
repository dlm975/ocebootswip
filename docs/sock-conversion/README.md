# Sock conversion — add-on film (product page add-ons)

The sock conversion tile plays a photoreal film: the boot (with its knit sock collar) floats, the
camera eases back, a pair of scissors snips round the collar just above the heel counter, the cut
knit frays with loose threads, the severed collar lifts off and leaves the frame, the scissors go,
then the boot drops and lands firmly on the floor as the low-cut version, the fray settled into a
clean finished edge (the client's cut photo).

## Footage (take 3, 1 Dec 2026)
- Higgsfield, Seedance 2.5, omni_reference, 6 s, 1080p, no audio (96 credits; job
  c8246c52-6853-4fea-966e-7159d1c5cc9e). Asked for: bright, even high-key studio light (no dark heel),
  crisp white knit, small scissors in frame from the first frame that visibly open and close and bite
  through the base of the collar, a very slight fluff on the cut, the collar lifting off only once
  cut, then the drop and a clean landing. The model followed the client's medial-side reference
  photo, so the boot faces right (its medial side) rather than the pinned first/last frames.
  (Takes 1 and 2 are in the client's Higgsfield account: 1 had long frayed threads and a cream boot,
  2 had dull, grey lighting.)
- Post, per frame: `flatfield.py` divides out the studio backdrop (vignette, horizon) estimated from
  all frames, so the backdrop is pure white and the contact shadow stays; `whiten.py` removes any
  cream cast from the knit; tone `curves=0/0 0.25/0.23 0.5/0.57 0.75/0.87 0.92/0.965 1/1` +
  saturation 1.05; frames 0-128 kept (still after ~5.3 s); one optical-flow in-between per frame
  (`docs/stud-spill/interp_dis.py`, factor 3); `clean_bg.py` snaps near-white to white; then the
  picture is mirrored (toe to the left, as in the client's photos; the small "AIR ZOOM" print reads
  backwards) and zoomed 1.2x about a point right of centre (frame centre moved to 68% / 54%), so the
  boot is big, stays clear of the live title but for a few light touches, and leaves the bottom-left
  corner free for the button. -> 385 frames `assets/sock-film-000..384.webp` (WebP q66). In the
  popup it plays in 3.6 s, the same as the studs (about 107 fps).

## On the page
- `snippets/addon-film.liquid` (kind 'sock'): scrubbed by scroll like the studs; in the add-ons popup
  it plays once on open in 3.6 s, like the studs. Title "Sock / Conversion:" scales 1.08 -> 1 over
  frames 0–60 (the boot only brushes the title's box for a moment during the bounce).
- Add to cart: bottom-left, lined up with the title. Over all 385 frames nothing enters that box
  (x 7–31%, y 81–96%).

## Earlier version
The first take was a drawn/cut-out motion (`build.py`, `split.py`, `geom.json`, `render_all.js`): photo
A cut along P1 (796,900) – P2 (1300,584), the collar flicked off, the boot dropped and cross-faded to
photo B. Kept for reference; its two end frames are the pinned frames above.
