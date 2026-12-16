# What If… pixel-art Shorts toolkit (@WhatIfDaily000)

Everything used to make the "What if Earth was…" videos: narrator, pixel-art renderer,
word-by-word captions, custom soundtrack + sound effects, and the final MP4.
All free and open-source. No video editor, no paid tools.

```
engine/      tts.py (narrator) · render.py (pixel art + captions + video) · soundlib.py (synths & SFX)
examples/    trex/  — a complete, working video: script.json, scenes.py, sound.py, rexshape.py, capfix.json
scripts/     all 14 past scripts, as a reference library
assets/      fonts (included) + tts/ (put the 2 voice-model files here)
make_video.sh  builds one video end to end
```

## 1. One-time setup (≈10 min)

1. **Python 3.10+** and **ffmpeg** installed.
2. `pip install numpy scipy pillow onnxruntime`
3. **espeak-ng** (pronunciation):
   - Mac: `brew install espeak-ng` · Linux: `sudo apt install espeak-ng`
   - Windows: installer from github.com/espeak-ng/espeak-ng/releases, then set
     `ESPEAK="C:\Program Files\eSpeak NG\espeak-ng.exe"`
4. **Voice model** (≈350 MB, Kokoro): download both into `assets/tts/`
   - https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx → rename `kokoro.onnx`
   - https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin → rename `voices.bin`

Test it: `./make_video.sh examples/trex` → `examples/trex/trex.mp4` (≈3 min on a laptop).
(Windows: run the 4 commands inside make_video.sh by hand, or use Git Bash / WSL.)

## 2. Making a new video

1. `cp -r examples/trex examples/my_topic`
2. **script.json** — 10–12 lines, ids are scene names. Follow the script formula in the playbook.
3. Run only the narrator first: `cd examples/my_topic && python3 ../../engine/tts.py am_michael 1.12`
   → total should land ≈ 55–60 s (the video adds ≈ 5 s of gaps).
4. **scenes.py** — one function per script line id, plus `SCENES = {...}` and `events()` at the bottom.
   Time animations to words with `word_time("line_id", "word")` so things happen ON the word.
5. Check stills: `SCENES=scenes.py python3 ../../engine/render.py stills` → `still_<id>.png`. Fix overlaps.
6. **sound.py** — pick a music style per scene (`STYLE` dict) and a sound for every event.
7. `./make_video.sh examples/my_topic`

## 3. Knobs

| What | How |
|---|---|
| Voice / speed | `./make_video.sh folder am_michael 1.12` (other voices: am_adam, am_echo, bm_george, af_heart…) |
| Wrong pronunciation | `PHONFIX="sˈaɪnɛstʃə=>sɪnˈɛstiə"` (IPA from `espeak-ng -q --ipa "word"`) |
| Numbers in captions | `capfix.json`: `{"twenty nineteen": "2019"}` |
| Gap between lines | `GAP=0.30` (seconds), end hold `TAIL=1.2` |
| Music / SFX loudness | `MG=0.36 FG=0.45 DUCK=0.55` — sound.py prints "music vs voice"; aim for −8 to −10 dB |

## Licences
Fonts: Press Start 2P & Silkscreen (SIL Open Font License, see assets/fonts).
Voice: Kokoro-82M (Apache-2.0) via kokoro-onnx (MIT). Everything else: yours.
