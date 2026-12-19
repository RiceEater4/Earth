#!/usr/bin/env bash
# Overlay a faded photo for a quick moment.  Usage: add_photo.sh in.mp4 photo.jpg start_seconds out.mp4 [opacity=0.45] [length=1.0]
set -euo pipefail
IN="$1"; IMG="$2"; T="$3"; OUT="$4"; A="${5:-0.45}"; LEN="${6:-1.0}"
FO=$(python3 -c "print($T+$LEN-0.3)")
ffmpeg -y -loglevel error -i "$IN" -loop 1 -t "$(python3 -c "print($T+$LEN+0.1)")" -i "$IMG" -filter_complex \
 "[1:v]scale=1080:1080,format=rgba,colorchannelmixer=aa=$A,fade=in:st=$T:d=0.15:alpha=1,fade=out:st=$FO:d=0.3:alpha=1[p];\
  [0:v][p]overlay=0:(H-h)/2-80:enable='between(t,$T,$(python3 -c "print($T+$LEN)"))':eof_action=pass[v]" \
 -map "[v]" -map 0:a? -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a copy -movflags +faststart "$OUT"
