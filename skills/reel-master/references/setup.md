# Setup (once, about 2 GB of downloads)
Tested on macOS with Apple silicon. Linux should work but is untested. Rendering needs a real computer: this does not run in a phone app or a chat without a shell.

Needed: Git, Node 20+, Python 3.10+, ffmpeg 7+, and the free Lemo-Opuscar library with its core and voice packages.
```sh
git clone https://github.com/lemomo-ai/lemo-opuscar ~/lemo-opuscar
sh ~/lemo-opuscar/plugin/skills/lemo-opuscar/scripts/setup.sh deps voice
```
Somewhere else? Set `LIB` to that folder. Tell the user what will be downloaded and get a yes before running it.

Check: `python3 <skill>/scripts/story.py new /tmp/test --quiz`, then `draft /tmp/test`. It should end with a line like `29.1s -> .../draft.jpg`. The first draft also downloads the speech-timing model.

Optional, for the older 10-second loop only: `librosa` for its beat check (`~/lemo-opuscar/.venv/bin/python -m pip install librosa`), and the pixelfx plugin.

Optional, for emotion in the voice: `~/lemo-opuscar/.venv/bin/python -m pip install praat-parselmouth` (or `uv pip install --python ~/lemo-opuscar/.venv/bin/python praat-parselmouth`). Without it, `feel` only raises or lowers the line.
