# Matching Drawn Layers

## Timing

- Set graphics on exact frames. Place elements that appear fully formed on frame 241 with `set`, not a fade. Tween only motion observed across multiple frames. Single-frame camera landings use `set`.
- Captions: measure each group's first and last frame from caption-band pixels (`npx hyperframes measure events <video> --roi <band>` or per-frame diffs). Take wording from `npx hyperframes transcribe` (verify names manually), take switch times from pixels because captions often lead or lag voice, and hard-switch unless the original fades.
- Rebuild cut transitions (blur flash, dissolve, wipe) over their exact measured frames.

## Size, Type, and Position

- Size text from ink rather than by eye: crop the same line from an original frame and your snapshot, compare ink bounding boxes, and tune font size then `letter-spacing` within a few pixels (check numerals too because substitute fonts often run wider). Match weight from ink darkness and check for outlines or shadows.
- Match typeface traits (geometry, contrast, x-height, terminals) across 2-3 candidates at measured size. Prefer a bundled font, then download a Google Fonts family into `assets/fonts/`.
- Apply measured original pixel coordinates directly since the canvas matches original dimensions.

## Look

- Motion graphics backdrops: sample an empty backdrop grid at several timestamps and match gradient and brightness over time.
- Motion blur: fast-moving elements are blurred in the original, so sharp tiles at speed score poorly. Apply directional blur while moving fast.
- Dots and pixel textures: measure pitch, offset, and color from a frame and render from that grid.
- Camera-tracked flat plates (maps, scrolling diagrams): trace each plate into flat-color shapes and fit the camera move rather than redrawing from external data.

## Large-Word Lifecycle

Inspect consecutive frames across the word's box (`measure frames --range a,b --roi <box> --max 16`). Record arrival (pop, scale, fade, type-on, word-by-word, wipe), mid-life changes (sweeping fill, sheen, counter, color shift with direction and duration), and exit. Zoom to full size to identify letter treatment: solid, gradient, glass, outline, glow, or knockout.

## Seekable Timeline Recipes

- **Sweeping fill:** stack a lit copy above the base word and tween `clip-path: inset(0 100% 0 0)` to `inset(0 0 0 0)` across the measured time and direction.
- **Gradient type:** `background: linear-gradient(<direction>, <end colors>)` with `background-clip: text` and transparent fill.
- **Glass type over footage:** clip a second copy of the shot inside an SVG `<clipPath>` containing `<text>`, displace with `feTurbulence` (`baseFrequency` near `0.02`, fixed seed) into `feDisplacementMap` (scale `40-60`), multiply a darker text copy at `15-35%`, and add a `2-3` px dark stroke plus light top edge inside the shot's camera group.
- **Outline type:** `-webkit-text-stroke` at measured width with transparent fill.
- **Directional motion blur:** tween SVG `<feGaussianBlur stdDeviation="0 0">` on the moving wrapper (for example `"24 0"` horizontally). Avoid symmetric CSS `blur()`.
- **Ghost trail:** 2-4 trailing clones at roughly `0.5`, `0.3`, `0.15` opacity.
- **Glow:** stacked `text-shadow` or `drop-shadow` with tweened radius and alpha.
- **Masks and wipes:** `clip-path` or `mask-image` with a tweened stop.
- **Flash:** full-frame layer active for the exact measured frames.
- **Grain:** fixed-seed SVG `feTurbulence` stepped per frame. Match visual texture rather than pixel SSIM.
