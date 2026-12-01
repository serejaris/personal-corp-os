# A new voice or language

When the person asks for the film in another language, the picture keeps the original's timing and only the voice is replaced. Everything runs on this machine, free.

1. **The words.** Transcribe the original's voice locally (`npx hyperframes transcribe <video> --json`, or `whisper` / `parakeet-mlx` where installed) and translate phrase by phrase. A phrase keeps its start time; the translation keeps the meaning and is cut to fit the original phrase's length, since Russian runs about 15% longer than English.
2. **Split the music from the voice.** Demucs, local and open source: `~/tools/demucs/.venv/bin/python -I -m demucs --two-stems=vocals -n htdemucs -o <dir> <audio.wav>`. Its `no_vocals.wav` is the bed. The first run fetches the model weights once; after that it works offline. Install, when missing: `uv venv --python 3.11 ~/tools/demucs/.venv && VIRTUAL_ENV=~/tools/demucs/.venv uv pip install demucs soundfile torchaudio`.
3. **Voice each phrase.** Russian: Silero, offline (`~/tools/silero/.venv/bin/python -I ~/tools/silero/scripts/synth.py --model ~/tools/silero/models/v5_cis_base_nostress.pt --speaker ru_dmitriy --rate fast --text "…" --out <phrase>.wav`; stress marks with `+` before the vowel, numbers and Latin words written out in Cyrillic). Fallback: macOS `say -v Milena`. Kokoro (`npx hyperframes tts`) has no Russian.
4. **Fit each phrase to its slot.** A phrase longer than its slot is sped with `atempo` up to 1.15; longer still, shorten the words. Place each at its original start with `adelay`.
5. **Mix.** Bed plus voice phrases into one file (`amix`, voice on top, bed around 0.8 of the original level, true peak −1 dBTP, about −16 LUFS), played as one `<audio>` over the whole film. The original's own soundtrack is not played.
6. **Captions and drawn words** are translated too and resized from their ink (`match.md`); a number stays a number.
