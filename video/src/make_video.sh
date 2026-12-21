#!/bin/bash
# Frames (720x1280 PNG) + voiceover -> 1080x1920 H.264 MP4 for Reels / TikTok / Shorts
# usage: make_video.sh frames_dir out.mp4 [voice.mp3]
FR=${1:?frames dir}; OUT=${2:?out.mp4}; VOICE=${3:-$(dirname "$0")/../assets/voice.mp3}
ffmpeg -y -framerate 30 -i "$FR/f_%04d.png" -i "$VOICE" \
  -vf "scale=1080:1920:flags=lanczos,unsharp=5:5:0.6:5:5:0,format=yuv420p" \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11,apad" -t 37 \
  -c:v libx264 -preset slow -crf 17 -profile:v high -r 30 -movflags +faststart \
  -c:a aac -b:a 192k -ar 44100 "$OUT"
