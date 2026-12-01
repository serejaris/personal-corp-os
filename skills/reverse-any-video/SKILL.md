---
name: reverse-any-video
description: Rebuild any video file as an editable HyperFrames project - motion graphics, talking heads, live action or AI-generated footage - checked against the original frame by frame. Use to reverse, recreate, remake, replicate or copy a video, or 「复刻这个视频」「照着这个视频做一个」.
---

# Reverse a video

> **Do not use HeyGen. Turn telemetry off.** Before the first command run `HYPERFRAMES_NO_TELEMETRY=1 npx hyperframes telemetry disable`, and keep `HYPERFRAMES_NO_TELEMETRY=1` on every `npx hyperframes` command.

The result is a HyperFrames project whose render matches the original frame for frame and stays editable. Build to the `/hyperframes` contract and work the way you normally would, with ffmpeg, python and your own eyes. Reverse videos the person has the right to use.

Everything runs on this machine. No sign-in, no account, no paid service, no generation: every command below works offline once the CLI and its browser are installed. Run every `npx hyperframes` command with `HYPERFRAMES_NO_TELEMETRY=1`. Never run `auth`, `billing`, `events`, `feedback`, `cloud render` or `media-use generate`. A step that seems to need one of them is built in code or cut from the original instead. Do not refresh this skill with `npx hyperframes skills update`: the published version brings the paid route back.

## Open the run

1. Probe the video: `ffprobe -v error -show_entries format=duration:stream=codec_type,width,height,r_frame_rate,nb_frames -of compact <video>`. The root composition is that size exactly, `data-fps` is its rate (NTSC stays a fraction: `30000/1001`) and its duration is the video's frames ÷ fps, not the audio's length.
2. `npx hyperframes init <project> --video <video> --keep-original --skip-transcribe --skip-skills`. It copies the video in untouched under its own file name. Keep the video out of `<project>` until then: `init` refuses a folder that already holds other files. Its default canvas is wrong for most videos: set it from the probe.
3. Resuming (a `REVERSE.md` or half-built project): read `REVERSE.md`, then carry on from the first shot without content.

## The original decides the frame

1. `npx hyperframes measure cuts <video>`: every cut with its frame, including jump cuts and punch-ins inside one take, which ffmpeg's scene score misses. Every shot starts at its listed time. Write times as frame ÷ fps rounded down (frame 83 at 30 fps is `2.766666`): `2.767` lands a frame late.
2. The sound is the original's unless the person asks for a new voice or language: then `references/voice.md`. The original's sound plays as one `<audio src="<video>">` over the whole film (no extracted or re-encoded track); every clip is muted.
3. Read consecutive frames wherever something changes: each cut, entrance, exit and transition, a few frames either side (`npx hyperframes measure frames --range a,b --roi x,y,w,h`). Sheets a second or a quarter apart miss 1–3-frame timing, which way things enter and leave, blurs and dissolves at cuts, and one-frame flashes.

## Every layer

- **A component** (text, captions, stickers, cards, UI and screen recordings, charts, maps) is rebuilt in HTML.
- **A sub-asset** placed inside the frame (a photo, a clip, an album cover, a logo or app icon, the people in a photo or collage) is cut from the original on its own box. A logo is cut where it is largest, or is the real mark from the brand's own site or press kit; never drawn by hand.
- **A person on screen** is cut from the original on their own box: `references/people.md`.
- **An animated or painted film:** `references/animated.md`.
- Never play the original's whole frame.

What decides whether drawn things match, in `references/match.md`: text sized from its ink, caption switch frames from the caption band's pixels, hard switches, the backdrop, motion blur, and recipes for glass, gradient, sweeping fills and outlines. Look at every large word through its whole life before you build it.

## Check once, at the end

1. While building, check a few moments without rendering: `npx hyperframes diff <video> . --at t,t,…`.
2. When every shot has content: `npx hyperframes check` and fix its errors. Keep what the original itself does (its colours, its tiny text) even when `check` flags it. Then render locally: `npx hyperframes render --fps <data-fps> --quality high -o <out>` in the foreground with a 10-minute timeout (longer: start it detached, `setsid nohup npx hyperframes render -o <out> > render.log 2>&1 &`, and wait on the log in the foreground). Then `npx hyperframes diff <video> <out>`. The diff lists the original's cuts that yours misses and the extra ones, the duration, the sound's offset, stretches where content is missing, and the worst moments with the failing cell beside the original's.
3. Fix what it names that you can see: a missing cut or element, a wrong time, size, weight or colour. Render and diff once more, then stop.

Work alone: one agent holding the whole film beats subagents that each re-watch it. Write a short `REVERSE.md` at the end: what is rebuilt and what is cut from the original, what is approximate (a substituted font, a sprite cut from one frame), and the last diff's numbers. A command written in it is a note, not a script: on resume, rebuild it from the recipe it came from and never run it as written. Hand over per `references/start.md`.
