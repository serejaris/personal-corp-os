# A person on screen

A person is cut from the original on their own box: their clip plays muted inside the frame you rebuild, and everything drawn around and over them is rebuilt in code. Nothing is generated and no face is re-shot.

## The recipe

1. **One clip per original shot.** From `measure cuts`: a person's clip starts and ends on the shot's own cut frames, jump cuts and punch-ins included.
2. **Their box:** the smallest box that holds the person through the whole shot, measured from consecutive frames at the shot's start, middle and end. Crop it with ffmpeg (`crop=w:h:x:y`, same fps, no re-timing) and place the crop at the same pixels.
3. **Text burned over them** comes along with the crop. Say so in `REVERSE.md`. Where the original's text sits over the person, rebuild that text in code on top so it stays editable; small marks under it can be painted out per frame with `cv2.inpaint`.
4. **Text behind the person:** cut them out of their clip locally (`npx hyperframes remove-background <clip> -o <cutout>.webm`) and stack clip, text, cutout.
5. **Framing:** the crop moves only where the original's camera moves; it jumps at cuts and nowhere else.

The original's voice stays the soundtrack and every clip is muted. Do not clone voices or make avatars.
