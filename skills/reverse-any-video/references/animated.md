# Animated and painted films

In a hand-painted or 3D-animated film the character, the world and the camera are one picture, so the layers do not come apart. Decide shot by shot what code can carry and what is cut from the original. Nothing is generated.

Say so before starting, in the person's language. For example:

> This film is painted, so I'll rebuild what I can in code and cut the rest from its own frames, shot by shot. The code parts stay editable; the cut parts come back as clips or sprites you can replace.

## What is code and what is cut

- **Code:** text and handwriting, logos, the end card, light that sits on the picture (flashes, glows, a portal's ring), simple flat shapes (a planet, a sun, a ring, a dashed orbit), and a camera moving over a still world: measure the camera and rebuild the world as separate layers, never the whole frame.
- **Cut sprites:** a drawn object with detail code would get wrong (a cartoon character, a textured planet): crop it from the frame where it is largest and cleanest, mask its outline (a circle mask for a planet, `npx hyperframes remove-background` for a character), and move, scale and fade it in code.
- **Cut clips:** a character acting or a picture that morphs: the shot's own frames on their own box, muted, as in `people.md`.

## Retime and frame

Compare a stable shape at the shot's start and end with `npx hyperframes diff <video> . --at t,t,…`, then set scale and position. A cut clip keeps the original's timing: set `data-media-start` to the shot's first frame and leave the playback rate at 1.

`REVERSE.md` lists which layers are code, which are sprites and which are clips.
