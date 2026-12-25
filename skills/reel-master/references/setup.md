# Setup
Needed: Node 20+, Python 3, ffmpeg 7+, and the Lemo-Opuscar library with its core and voice packages at `~/lemo-opuscar` (or set `LIB`).
```sh
git clone https://github.com/lemomo-ai/lemo-opuscar ~/lemo-opuscar
sh ~/lemo-opuscar/plugin/skills/lemo-opuscar/scripts/setup.sh deps voice
```
Optional: `librosa` for the beat-sync check (`~/lemo-opuscar/.venv/bin/python -m pip install librosa`, or put the path of a Python that has it in `LIBROSA_PY` or in the file `~/.config/reel-master-librosa`), the pixelfx Claude Code plugin, Manim.
Without librosa the build works and leaves out that one check line.
