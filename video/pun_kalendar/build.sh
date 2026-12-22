#!/usr/bin/env bash
# build.sh  (from the reel folder): renders every shot in parallel, concatenates, muxes with audio/mix.wav
set -euo pipefail
KIT=/root/.claude/plugins/synced/539d4bd1-35ae-4e84-9736-a3d590823bfe_d50a65c4-b84a-46bc-8b5c-b76c0b09f694/stickman-likovi/skills/stickman-likovi
cd "$(dirname "$0")"; export NODE_PATH=$KIT/kit/node_modules CHROME=/opt/pw-browsers/chromium
WORKERS="${WORKERS:-4}"; rm -rf seg; mkdir -p seg
N=$(grep -c "^SHOTS.push" web/shots.js); pids=()
for ((w=0; w<WORKERS; w++)); do ids=""; for ((i=w; i<N; i+=WORKERS)); do ids="${ids:+$ids,}$i"; done
  [ -n "$ids" ] && { node $KIT/engine/tools/render.js segments "$ids" > seg/log$w.txt 2>&1 & pids+=($!); }; done
for p in "${pids[@]}"; do wait "$p"; done
[ "$(ls seg/shot_??.mp4 | wc -l)" -eq "$N" ] || { echo "shot failed"; exit 1; }
for f in seg/shot_??.mp4; do echo "file '$PWD/$f'"; done > seg/list.txt
ffmpeg -v error -y -f concat -safe 0 -i seg/list.txt -c copy silent.mp4
ffmpeg -v error -y -i silent.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v copy -af "alimiter=limit=0.8:attack=2:release=60,loudnorm=I=-14:TP=-1.5:LRA=9" -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart pun_kalendar.part.mp4
mv pun_kalendar.part.mp4 pun_kalendar.mp4; echo done
