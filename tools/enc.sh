#!/bin/bash
# Two-pass HEVC encode to a target size, with loudness normalisation.
# usage: tools/enc.sh <in.mp4> <out.mp4> <target_MB>
set -euo pipefail
IN=$1; OUT=$2; MB=$3
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
VB=$(python3 -c "print(int(($MB*8*1024*1024/$D - 160000)/1000))")
cd "$(dirname "$OUT")"
ffmpeg -nostdin -v error -y -i "$IN" -c:v libx265 -preset medium -b:v ${VB}k -pix_fmt yuv420p -x265-params pass=1:log-level=error -an -f null /dev/null
ffmpeg -nostdin -v error -y -i "$IN" -c:v libx265 -preset medium -b:v ${VB}k -pix_fmt yuv420p -x265-params pass=2:log-level=error -tag:v hvc1 \
  -af loudnorm=I=-16:TP=-1.2:LRA=9 -c:a aac -b:a 160k -ar 48000 -movflags +faststart "$OUT"
echo "ENC_DONE $OUT $(du -m "$OUT" | cut -f1) MB"
