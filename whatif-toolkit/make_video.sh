#!/usr/bin/env bash
# Build one video end to end.   Usage:  ./make_video.sh examples/trex  [voice] [speed]
# The folder needs: script.json, scenes.py, sound.py (copy examples/trex and edit).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
DIR="$(cd "$1" && pwd)"
VOICE="${2:-am_michael}"
SPEED="${3:-1.12}"
NAME="$(basename "$DIR")"
cd "$DIR"
export ENGINE="$ROOT/engine"

echo "1/4 narration ($VOICE x$SPEED)";   python3 "$ROOT/engine/tts.py" "$VOICE" "$SPEED"
echo "2/4 stills (check these!)";        SCENES=scenes.py python3 "$ROOT/engine/render.py" stills
echo "3/4 soundtrack";                   SCENES=scenes.py python3 sound.py
echo "4/4 frames -> video";              SCENES=scenes.py python3 "$ROOT/engine/render.py"
ffmpeg -y -loglevel error -i video_noaudio.mp4 -i mix.wav -c:v copy -c:a aac -b:a 192k -shortest \
       -movflags +faststart "$NAME.mp4"
echo "done -> $DIR/$NAME.mp4"
