#!/bin/bash
# Render the full-screen Remotion timeline in chunks, add the sound mix, then the subscribe/bell overlays.
# usage: tools/render_fs.sh <episode dir> <work dir> <mix.wav> [preview_seconds]
set -euo pipefail
EP=$(realpath "$1"); WORK=$2; MIX=$3; PREV=${4:-}
ENG=/home/user/Bukky-1/engine; FPS=30; CH=3600
mkdir -p "$WORK/chunks"
TOTAL=$(python3 -c "import json;print(json.load(open('$ENG/public/data/timeline.json'))['total'])")
if [ -n "$PREV" ]; then LAST=$(python3 -c "print(int($PREV*$FPS)-1)"); else LAST=$(python3 -c "import math;print(math.ceil($TOTAL*$FPS)-1)"); fi
cd "$ENG"; : > "$WORK/chunks/list.txt"; a=0; n=0
while [ $a -le $LAST ]; do
  b=$((a + CH - 1)); [ $b -gt $LAST ] && b=$LAST
  f="$WORK/chunks/c$(printf %03d $n).mp4"
  if [ ! -s "$f" ]; then
    npx remotion render src/index.ts Main "$f.tmp.mp4" --frames=$a-$b --muted --crf 16 --concurrency 4 --log=error
    mv "$f.tmp.mp4" "$f"
  fi
  echo "file '$f'" >> "$WORK/chunks/list.txt"; echo "chunk $n ($a-$b) done"
  a=$((b + 1)); n=$((n + 1))
done
DUR=$(python3 -c "print(($LAST+1)/$FPS)")
ffmpeg -nostdin -v error -y -f concat -safe 0 -i "$WORK/chunks/list.txt" -i "$MIX" -map 0:v -map 1:a -c:v copy -c:a pcm_s16le -t "$DUR" "$WORK/master.mov"
if [ -n "$PREV" ]; then
  python3 /home/user/Bukky-1/tools/desk/post_cta.py "$EP" "$WORK/master.mov" "$WORK/post.mp4" --preview "$PREV"
  ffmpeg -nostdin -v error -y -i "$WORK/post.mp4" -c:v libx264 -crf 20 -preset medium -pix_fmt yuv420p -af loudnorm=I=-16:TP=-1.2:LRA=9 -c:a aac -b:a 160k "$WORK/preview.mp4"
  echo "PREVIEW_DONE $WORK/preview.mp4"
else
  python3 /home/user/Bukky-1/tools/desk/post_cta.py "$EP" "$WORK/master.mov" "$WORK/post.mp4"
  echo "RENDER_DONE $WORK/post.mp4"
fi
