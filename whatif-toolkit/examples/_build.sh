#!/bin/bash
# usage: _build.sh <example-dir> <step: tts|stills|final> [output-name]
set -e
cd "$(dirname "$0")/$1"
E="ENGINE=../../engine"
case "$2" in
  tts) ENGINE=../../engine python3 ../../engine/tts.py am_michael 1.12 >/dev/null 2>&1
       python3 -c "
import json;m=json.load(open('vo_meta.json'))
for s in m: print(s['id'], round(s['dur'],2), ' '.join('%s@%.2f'%(w[0],w[1]) for w in s['words']))
print('TOTAL', round(sum(s['dur'] for s in m),1))" ;;
  stills) SCENES=scenes.py ENGINE=../../engine python3 ../../engine/render.py stills 2>&1 | tail -2
       FR=${FR:-0.45,0.92} COLS=${COLS:-10} ENGINE=../../engine python3 /tmp/claude-0/s/884595797287/scratchpad/sheet.py >/dev/null ;;
  final) cp ../_sound_base.py sound.py
       SCENES=scenes.py ENGINE=../../engine python3 sound.py
       SCENES=scenes.py ENGINE=../../engine python3 ../../engine/render.py 2>&1 | tail -1
       ffmpeg -y -loglevel error -i video_noaudio.mp4 -i mix.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$1.mp4"
       cp "$1.mp4" "/home/user/Earth/$3.mp4"
       ffmpeg -y -loglevel error -i "$1.mp4" -vf "fps=1/4,scale=180:-1,tile=8x2" -frames:v 1 /tmp/claude-0/s/884595797287/scratchpad/sheet.png ;;
esac
