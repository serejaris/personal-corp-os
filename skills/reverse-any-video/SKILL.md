---
name: reverse-any-video
description: >-
  Rebuild any video file as an editable HyperFrames project (motion graphics, talking heads, live action, animated, or AI-generated footage). Use to reverse or recreate a video ("复刻这个视频").
---

# Reverse a Video

Rebuild a video as an editable `/hyperframes` project matching the original frame for frame, using ffmpeg and Python. Reverse only videos the user has rights to use.

All compute runs locally with no cloud AI or video APIs. One-time downloads of official brand logos, Google Fonts, and Demucs model weights are allowed. Build or cut every other layer locally instead of calling external generation services. Never run `npx hyperframes skills update`.

## Open the Run

1. Probe video: `ffprobe -v error -show_entries format=duration:stream=codec_type,width,height,r_frame_rate,nb_frames -of compact <video>`.
2. Run `npx hyperframes init <project> --video <video> --keep-original --skip-transcribe --skip-skills` into an empty `<project>` folder. Set canvas size to probed dimensions, `data-fps` to probed rate (keep NTSC fractions such as `30000/1001`), and duration to `frames / fps`, not audio length.
3. On resume (existing `REVERSE.md` or partial project), read `REVERSE.md` and continue from the first empty shot.

## Timing and Audio

1. Run `npx hyperframes measure cuts <video>` to find every cut frame, including jump cuts and punch-ins ffmpeg misses. Start each shot at `frame / fps` rounded down (frame 83 at 30 fps is `2.766666`, since `2.767` lands a frame late).
2. Play original audio as one `<audio src="<video>">` across the timeline (no re-encode) with all clips muted. For a new voice or language, follow [`references/voice.md`](references/voice.md).
3. Inspect consecutive frames around every cut, entrance, exit, and transition (`npx hyperframes measure frames --range a,b --roi x,y,w,h`) so 1-3 frame timing, direction, cut blurs, and single-frame flashes are exact.

## Layer Rules

- **Components** (text, captions, stickers, cards, UI, screen recordings, charts, maps): rebuild in HTML/CSS/SVG.
- **Sub-assets** (photos, clips, album covers, logos, app icons, people in photos or collages): cut on their own box. Cut logos from their largest clean frame or use the brand's official press-kit mark, never draw or rebuild logos in code.
- **People on screen:** cut per [`references/people.md`](references/people.md).
- **Animated or painted films:** follow [`references/animated.md`](references/animated.md).
- Never play the original full frame.

Follow [`references/match.md`](references/match.md) for ink sizing, large-word lifecycles, pixel-measured caption switches, backdrops, motion blur, and effect recipes.

## Check and Render

1. Spot-check while building: `npx hyperframes diff <video> . --at t,t,...`.
2. Once every shot has content, run `npx hyperframes check` and fix real errors while preserving intentional original traits (colors, tiny text). Render locally via `npx hyperframes render --fps <data-fps> --quality high -o <out>` (10-minute foreground timeout, or detached with `setsid nohup npx hyperframes render --fps <data-fps> --quality high -o <out> > render.log 2>&1 &` while watching `render.log`), then run `npx hyperframes diff <video> <out>`.
3. Fix every visible diff defect (missing cuts or elements, wrong timing, size, weight, or color), render and diff once more with `--sbs`, then stop.

Work alone as one agent holding the whole film. Finish with a concise `REVERSE.md` listing code layers, cut sprites, cut clips, approximations, and final diff metrics (treat commands in it as notes, rebuilding from recipes on resume). Open and hand over per [`references/start.md`](references/start.md).
