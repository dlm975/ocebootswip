# OCEBOOTS motion

## Library and setup  [`CLAUDE.md`, `scripts/motion-entry.js`, `snippets/scripts.liquid`]

- **Motion** (motion.dev), bundled as `assets/motion.js` and mapped as `motion` in the import map.
  It is the mini `animate` (runs on the browser's Web Animations) plus `spring` and `stagger`,
  about 6KB gzipped:
  ```js
  import { animate, spring, stagger } from 'motion';      // module scripts
  const { animate } = await import('motion');              // classic scripts
  ```
- Need something else from Motion? Add it to `scripts/motion-entry.js` and rebuild with
  `npm run build:motion`. Keep it small.
- Simple state changes (colour, opacity on hover) stay as CSS transitions.

## Timing

| Moment | Value |
|---|---|
| Things moving into place (house timing) | **0.55s `cubic-bezier(0.3, 0.7, 0.3, 1)`** |
| Fades on the way out | **~0.18–0.25s** |
| Menu drawer items (`assets/header-drawer.js`) | `{ duration: 550, easing: 'cubic-bezier(0.3, 0.7, 0.3, 1)' }` |
| Key button hover / press (`assets/base.css`) | `transform 0.2s cubic-bezier(0.3, 0.7, 0.3, 1)`, border 0.12s |
| Filter chips / size switch | colours 0.18–0.2s ease |
| Foil drift | 14s (rims, fills), 16s (disks), 24s (disk back layer), all linear, infinite |
| Key glint | every 4.5s `cubic-bezier(0.45, 0, 0.25, 1)`; once on hover over 1.8s |
| Boot Match window | opens: scale 0.86 → 1 and fade in, 0.45s, from its centre; closes: scale 0.94 and fade, 0.2s |

In Motion, write the house curve as `ease: [0.3, 0.7, 0.3, 1]`. For playful pops use
`{ type: spring, visualDuration: 0.3–0.45, bounce: 0.3–0.45 }`; for a premium, no-wobble settle
keep bounce low.

## The quality bar (the menu drawer)

Every animation should meet it, first time, so it never needs revisiting:
1. **Smooth** — no one-frame flash of the end state, no jump at the start or end.
2. **Interruptible** — tapping again mid-way reverses from where it is (cancel or re-target the
   running animation; don't queue).
3. **Measured and started in the same frame** — read sizes, set the start state and start the
   animation together, so nothing renders in between.
4. **Heights eased**, not snapped, when content changes size.
5. **`prefers-reduced-motion` respected** — jump to the end state (or a plain fade); stop foil
   drifts, glints and looping video.

## Lessons from this theme (what broke, and the fix)

- **Animating `backdrop-filter` is expensive** and made Boot Match judder on phones. Animate the
  scrim's opacity only; add the blur when the window has settled (an `.is-settled` class with a
  short linear blur transition).
- **iPhone rubber-banding drags the top layer.** While a full-screen dialog is open, pin the page:
  `body { position: fixed; top: -<scrollY>px; width: 100% }` and restore the scroll on close
  (guard against double-locking).
- **Translating by `calc(100% + 40px)` from off-screen** caused a visible jump on iPhone; opening
  by **scaling from the centre** (no measuring) is smooth.
- **Hand-offs between overlays** (Boot Match welcome → game): use the same scrim values in both and
  swap them in the same frame so nothing flashes.
- **Blur the siblings** rather than hiding them when one choice is focused; it keeps context.
- Animate `transform` and `opacity`; avoid animating layout properties except eased heights.

## Off-site motion (social / launch videos)

The same feel carries over: glide in with a long soft ease (e.g. `cubic-bezier(0.16, 1, 0.3, 1)`),
leave with a smooth in-out, springs tuned to settle without wobble, words rising ~28px with light
blur, one continuous move for drags and swipes (no stall at release). Keep foil and gold drifting
slowly, never flashing.
