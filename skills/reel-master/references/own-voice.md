# Your own voice as the narrator
Any speech program on your computer that answers in the OpenAI format (`POST /v1/audio/speech`, returns WAV) can read a reel.

**No voice yet?** The free [voice trainer](https://github.com/garyadher/instagram-video-skill/tree/main/voice-trainer) records, trains and speaks your voice on your own computer. Its voice is `service:my_voice`. Start it with `python3 start.py` before you make a reel.

1. Start your voice service. The kit looks at `http://127.0.0.1:8765/v1/audio/speech`. For another address set `VOICE_SERVICE`, or write `~/.config/reel-master-voice.json`:
```json
{"url": "http://127.0.0.1:8765/v1/audio/speech", "model": "my-voice", "start": ["/path/to/your/start-command", "start"]}
```
`start` is optional: the kit runs it when the service is not answering, so it must return once the service is ready.
2. In story.json use `"voice": "service:NAME"`, for the whole reel or for one line. NAME is the voice name your service expects.
3. Build as usual. Captions follow the real words, as with the built-in voices.

A cloned or trained voice already has its own melody, so lines default to `speed` 1.0 and the "flat voice" check is off. Leave out `feel` and `pitch`: they reshape the sound and make it less like the real person. A whole number in `take` asks for another reading of that line, if the service supports `seed`.
Use only your own voice, or one you have clear permission to use. Keep recordings and voice models out of public folders.
