# New Voice or Language

When translating or re-voicing a film, keep the picture timing identical and replace only the voice using local compute with no cloud AI APIs.

1. **Transcribe and translate:** transcribe locally (`npx hyperframes transcribe <video> --json`, or `whisper` / `parakeet-mlx`). Translate phrase by phrase, keeping original start times and trimming text to slot length (Russian runs roughly 15% longer than English).
2. **Separate vocals from music:** run local Demucs (`~/tools/demucs/.venv/bin/python -I -m demucs --two-stems=vocals -n htdemucs -o <dir> <audio.wav>`) and use `no_vocals.wav` as the music bed. The first run downloads model weights once, then runs locally. Install if missing: `uv venv --python 3.11 ~/tools/demucs/.venv && VIRTUAL_ENV=~/tools/demucs/.venv uv pip install demucs soundfile torchaudio`.
3. **Synthesize locally:** for Russian use Silero (`~/tools/silero/.venv/bin/python -I ~/tools/silero/scripts/synth.py --model ~/tools/silero/models/v5_cis_base_nostress.pt --speaker ru_dmitriy --rate fast --text "..." --out <phrase>.wav`, marking stress with `+` before the vowel and spelling numbers and Latin terms in Cyrillic). Fallback: macOS `say -v Milena`. Kokoro (`npx hyperframes tts`) does not support Russian.
4. **Fit each slot:** speed up overflowing phrases with `atempo` up to `1.15`, or shorten wording if still long. Position each phrase at its original start with `adelay`.
5. **Mix:** combine music bed and voice phrases via `amix` (voice forward, bed near `0.8` of original level, true peak `-1 dBTP`, loudness near `-16 LUFS`) as a single `<audio>` track while muting the original audio.
6. **Translate visuals:** translate captions and on-screen text and resize from ink per [`match.md`](match.md). Keep numbers numeric.
