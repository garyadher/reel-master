# Credits and licenses

Reel Master was created by **Giridhar Venkateswaran**. Its own code is MIT (`LICENSE`). It stands on other people's work:

| Project | How it is used | License |
|---|---|---|
| [Lemo-Opuscar](https://github.com/lemomo-ai/lemo-opuscar) (LemoLab) | `engine/lib.js`, `paper.js`, `post.js` and `stage.js` are copied from its Paper-cut Lightbox demo. Its renderer, audio helpers, narration and loudness scripts are called from your own install. | MIT for code, see `LICENSES/Lemo-Opuscar-MIT.txt` |
| [video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) | Craft principles only (hold key text, one hero, few impacts, music first), restated in our own words. No code or text copied. | Apache-2.0 |
| [pixelfx](https://github.com/patch-gg/pixelfx) | Optional. Effects are exported from your own install. Not bundled. | MIT |
| [Manim Community](https://github.com/ManimCommunity/manim) | Optional. Transparent clips you render can be imported. Not bundled. | MIT |
| [librosa](https://github.com/librosa/librosa) | Optional check that impacts land on the beat. Not bundled. | ISC |
| [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) | Narration voice, through Lemo-Opuscar. Not bundled. | Apache-2.0 |
| [three.js](https://github.com/mrdoob/three.js) r170 | Real 3D objects. Bundled as `story/three.module.min.js`. | MIT, see `LICENSES/three.js-MIT.txt` |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | Caption timing and narration check. Not bundled. | MIT |
| [Praat](https://www.praat.org) through [Parselmouth](https://github.com/YannickJadoul/Parselmouth) | Optional: emotion in the voice. Installed separately. Not bundled. | GPL-3.0 |
| [OpenMontage](https://github.com/OpenMontageInc/OpenMontage) | Two ideas only: studying a reference video, and using archive film. No code or text copied. | AGPL-3.0 |
| Abril Fatface, Playfair Display | Bundled fonts | SIL OFL 1.1, see `LICENSES/Fonts-OFL-1.1.txt` |

This project is not affiliated with or endorsed by any of them.
