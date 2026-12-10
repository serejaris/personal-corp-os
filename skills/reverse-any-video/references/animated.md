# Animated and Painted Films

In hand-painted or 3D-animated films, characters, world, and camera form one image. Decide shot by shot what code can carry and what is cut from the original. Never generate new footage.

Tell the user before starting in their language, for example:

> This film is painted, so I will rebuild what I can in code and cut the rest from its own frames, shot by shot. The code parts stay editable and the cut parts remain replaceable clips or sprites.

## Code vs Cut

- **Code:** text and handwriting, end cards, lighting overlays (flashes, glows, portal rings), simple flat shapes (planets, suns, rings, dashed orbits), and camera moves over still backgrounds (measure the camera and rebuild the world as separate layers, never the whole frame).
- **Cut sprites:** logos (cut from their largest clean frame or sourced from the brand's official mark, never rebuilt in code) and detailed drawn objects code would distort (cartoon characters, textured planets). Crop from the cleanest frame, mask the outline (circle mask or `npx hyperframes remove-background`), and animate in code.
- **Cut clips:** acting characters or morphing imagery as muted shot clips on their own box per [`people.md`](people.md).

## Retime and Frame

Compare a stable shape at shot start and end with `npx hyperframes diff <video> . --at t,t,...`, then set scale and position. Keep original timing on cut clips: set `data-media-start` to the shot's first frame and leave playback rate at `1`.
