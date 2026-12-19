#!/bin/bash
# Render Main composition in chunks (muted), concat, then mux VO + music.
set -e
ENG=/home/user/Bukky-1/engine; OUT=$1; CH=3600
cd $ENG
TOTAL=$(python3 -c "import json,math;print(math.ceil(json.load(open('public/data/timeline.json'))['total']*30))")
NAME=$(basename $OUT .mp4); RT=${RTMP:-out}; CHD=$RT/chunks_$NAME; mkdir -p $CHD
i=0; : > $CHD/list.txt
for ((s=0; s<TOTAL; s+=CH)); do
  e=$((s+CH-1)); [ $e -ge $TOTAL ] && e=$((TOTAL-1))
  f=$CHD/c_$(printf %03d $i).mp4
  if [ ! -s $f ]; then
    npx remotion render src/index.ts Main $f --frames=$s-$e --concurrency=4 --muted --crf=20 --log=error > /dev/null 2>&1
    rm -rf /tmp/remotion-webpack-bundle-* ${TMPDIR:-/tmp}/remotion-webpack-bundle-*
  fi
  echo "file '$(realpath $f)'" >> $CHD/list.txt
  echo "chunk $i done ($s-$e of $TOTAL) $(date +%T)"
  i=$((i+1))
done
ffmpeg -v error -y -f concat -safe 0 -i $CHD/list.txt -c copy $RT/video_only.mp4
rm -f $CHD/c_*.mp4
DUR=$(python3 -c "import json;print(json.load(open('public/data/timeline.json'))['total'])")
ffmpeg -v error -y -i public/audio/vo.mp3 -i public/audio/music.mp3 \
  -filter_complex "[1]atrim=0:$DUR,afade=t=in:d=2,afade=t=out:st=$(python3 -c "print($DUR-4)"):d=4[m];[0][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]" \
  -map "[a]" -ar 48000 -b:a 192k out/audio_mix.m4a
ffmpeg -v error -y -i $RT/video_only.mp4 -i out/audio_mix.m4a -map 0:v -map 1:a -c:v copy -c:a copy -shortest -movflags +faststart $OUT
rm -f $RT/video_only.mp4
echo "FINAL DONE $OUT"
