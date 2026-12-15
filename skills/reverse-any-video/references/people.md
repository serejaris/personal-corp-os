# People on Screen

Cut each person from the original on their own box so their muted clip plays inside your rebuilt frame while surrounding graphics stay editable code. Never generate faces or re-shoot people.

## Recipe

1. **One clip per shot:** align each person clip to the shot cut frames from `measure cuts`.
2. **Tight crop box:** measure the smallest box holding the person across shot start, middle, and end frames. Crop with ffmpeg (`crop=w:h:x:y`, same fps, no re-timing) and place at original pixel coordinates.
3. **Text over the person:** burned-in text travels with the crop. Note it in `REVERSE.md`, rebuild editable text in code on top, and paint out small marks underneath per frame with `cv2.inpaint` when needed.
4. **Text behind the person:** extract a local matte with `npx hyperframes remove-background <clip> -o <cutout>.webm` and stack clip, text, cutout.
5. **Framing:** move the crop only when the original camera moves, and jump only on cuts.

Never clone voices or synthesize avatars.
