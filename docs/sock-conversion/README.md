# Sock conversion — add-on film (product page add-ons)

The sock conversion tile plays a short film: the boot (with its sock collar) floats, the camera eases
back, scissors snip the collar off along the client's marked line, the collar flicks up and away,
the boot winds up, drops and slams down with a squash and two small bounces, landing as the low-cut
version (the client's second photo).

- Built as a pure function of progress `render(p)` (`build.py` writes `sock.html`; `split.py` cut
  the collar from photo A along P1 (796,900) – P2 (1300,584); `geom.json` holds the pieces' boxes).
  Timeline: camera 1.1 -> 1 over p 0.02–0.20, scissors 0.16–0.52, collar off 0.46–0.60, wind-up
  0.56–0.62, fall 0.62–0.70, impact 0.70–0.82, cross-fade to photo B at 0.695.
- Frames: `render_all.js` renders p = k/256 for k = 0..256 at 1024x576 (title hidden; it is live text
  on the page) -> `assets/sock-film-000..256.webp` (WebP q62, ~3.8 MB).
- On the page: `snippets/addon-film.liquid` (kind 'sock'), scrubbed by scroll like the studs; in the
  add-ons popup it plays once on open. Title "Sock / Conversion:" scales 1.1 -> 1 over frames 0–51.
- Add to cart: bottom-left, lined up with the title. The boot never comes within ~27% of the left
  edge over the whole film (checked on every frame).
