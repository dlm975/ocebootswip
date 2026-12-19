# OCEBOOTS wordmark on the studs tube

Black ink only (client's choice, 2 Dec 2026), centred along the glass body (lip to dome tip), wrapped
round the tube (letters span ±38° of the circumference, ink thins slightly toward the edges, alpha 0.94).
Over the black Nike studs it reads only faintly; on the empty tube and over the green studs it is clear.

- Wordmark: the header logo (store file OCE.png, white on black, used as a mask).
- Tube pose per frame (`pose_final.json`: lip centre x,y, dome tip x,y, radius) — hand-marked keyframes
  (`keys.json`), nudged across the axis by a fit to the glass edges, PCHIP-interpolated, radius fixed
  at 44 px once the camera has pulled back (frame 64 on).
- The Nike and Adidas films share the pose exactly (same footage), so the logo sits identically.
- Re-render: run `renderall.py` against the un-logoed frames (`git show <commit before logo>:assets/stud-film-NNN.webp`),
  then save as WebP quality 72, method 6.
