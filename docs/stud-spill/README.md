# Stud spill — approved motion (product page add-ons, studs tile)

Approved 30 Nov 2026. `motion-preview.mp4` is the signed-off motion (forward, then scrolled back).
`motion-reference.html` is the exact choreography as code: `render(p)` draws scroll position `p`
(0–1). Open it in a browser and call `render(0.5)` etc. to see any moment.

The drawing is only a blocking reference. The real tile uses photoreal footage (Higgsfield),
turned into an image sequence and scrubbed by scroll.

## Live footage (Nike, black)
- Source: `footage-nike-take3.mp4` (Seedance 2.5, take 3, 30 Nov 2026): the client's exact studs (12),
  background lifted to pure #FFFFFF in post (curves 0.955 -> 1).
- On the page: `snippets/stud-film.liquid` + the `<stud-film>` element in `blocks/product-addons.liquid`.
  257 frames `assets/stud-film-000..256.webp` (1024x576, ~3.2 MB total): the 24fps clip with two
  optical-flow in-betweens per frame (OpenCV DIS, scratch script interp_dis.py) over source frames
  0-22 (pull-back) and 60-120 (cap, tip, pour); the static hover in between is just source frames
  26-58, every 4th. ffmpeg minterpolate was tried and rejected: it smears the tube and studs.
- Scroll: 0 once the whole tile is on screen, 1 as its top reaches 10% from the top; lerp 0.14.
  The title is live text, scale 1.35 -> 1 over frames 0-66.
- Adidas (green): `assets/stud-film-adidas-000..256.webp`, the same footage recoloured (scratch script
  recolor.py, copied here): the rubber is found as dark blobs with a near-black core (the cap's dark
  inside never gets that dark), shading mapped onto a green ramp from the client's green studs photo.
  The 121 real frames are recoloured first, then the in-betweens are rebuilt from them.
- The drawn SVG version (snippets/stud-spill.liquid) was removed once both films were live; its
  choreography is still in motion-reference.html.

## Frame and layout
- Tile aspect **16:9** (landscape; changed from 16:11 on 30 Nov). Pure white seamless background, soft contact shadows only.
- Title top-left, left-aligned, Inter 750, opsz 32, tracking -0.04em, two lines:
  "Nike FG/AG" / "Studs:" (Adidas: "Adidas FG/AG" / "Studs:"). Rendered as live text over the
  footage (never baked into the video) and scaled in step with the camera.
- The whole tube stays in frame at every moment.

## Timeline (p = scroll progress, 0 → 1)
| p | What happens |
|---|---|
| 0 | Close framing. Tube floats, full of studs, at 75° from vertical, cap end low-left. |
| 0.02–0.22 | Camera pulls out fast and far (scale 1 → 0.58), speed-ramped: slow start, fast middle, soft landing. Title shrinks with it. |
| 0.20–0.38 | Cap unscrews, about 2.2 turns, spinning faster as it goes, creeping off the thread. |
| 0.38–0.415 | Cap pops off with a spring (small overshoot). |
| 0.40–0.52 | Tube flicks steeper, 75° → 36° from vertical, overshoots slightly and settles. |
| 0.415–0.505 | Cap falls and lands to the right of the pile with a small squash. |
| 0.44–0.73 | 11 studs leave in small irregular clumps. Each slips out of the mouth, flies a gravity arc while tumbling at its own spin, lands with a squash, hops once and slides to rest. The tube kicks slightly at each release. |
| → 1 | Loose round mound (front row, second row, one on top) under the mouth, centre of frame; empty tube hovering above. |

Drop height from mouth to floor is about 35% of the frame height (shortened on request).

## Rules for scroll-scrubbing
- Pure function of scroll: scrolling up runs everything in reverse (studs fly back into the tube,
  cap screws back on). No randomness at runtime, nothing appears or disappears.
- Checked: stepping 4,000 positions, no element jumps between neighbouring positions.
- On the page the scroll is smoothed (lerp 0.14 per frame) so flicks glide.
- Footage: export every frame as an image sequence (WebP) and draw to a canvas by scroll. Never
  scrub an `<video>` element: mobile Safari stutters when seeking backwards.

## Generation prompt (Higgsfield, 16:9)
Start frame: the client's photo of the tube standing cap-down (black studs; green studs photo for
the Adidas version, same angle and background).

> Photoreal product commercial, Apple-style. Pure white seamless studio background, soft diffused
> top light, gentle contact shadows. A clear plastic test tube full of black screw-in football boot
> studs with silver metal threads, aluminium knurled screw cap at the bottom, floats in mid-air
> tilted about 75 degrees. Locked-off camera, no cuts. The camera pulls back quickly and smoothly.
> The aluminium cap unscrews by itself, spinning faster, then pops off and drops to the white floor
> on the right with a small bounce. The tube tips steeper to about 36 degrees and the studs pour
> out of its mouth in small irregular bursts, tumbling naturally under gravity, falling a short
> distance and landing on the white floor with small bounces, settling into a loose rounded pile
> beneath the tube. The empty tube stays floating above. Crisp focus, realistic plastic, metal and
> glass, no hands, no text, no extra objects.

Settings: Seedance 2.5, `omni_reference` with `start_image`, 5 s, 1080p, `generate_audio: false`.
About 80 credits per clip.
