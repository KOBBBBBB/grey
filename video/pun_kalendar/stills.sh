#!/usr/bin/env bash
# stills.sh t1,t2,...  (from the reel folder)
KIT=/root/.claude/plugins/synced/539d4bd1-35ae-4e84-9736-a3d590823bfe_d50a65c4-b84a-46bc-8b5c-b76c0b09f694/stickman-likovi/skills/stickman-likovi
cd "$(dirname "$0")"; NODE_PATH=$KIT/kit/node_modules CHROME=/opt/pw-browsers/chromium node $KIT/engine/tools/render.js stills "$1"
