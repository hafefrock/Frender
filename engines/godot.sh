#!/usr/bin/env bash
set -euo pipefail

GODOT_BIN="${GODOT_BIN:-godot}"
PROJECT_DIR="${PROJECT_DIR:-godot}"
OUTPUT_AVI="${OUTPUT_AVI:-artifacts/frocks-godot.avi}"
OUTPUT_MP4="${OUTPUT_MP4:-artifacts/frocks-godot.mp4}"
FPS="${FPS:-24}"
FRAMES="${FRAMES:-360}"
WIDTH="${WIDTH:-720}"
HEIGHT="${HEIGHT:-1280}"

mkdir -p "$(dirname "$OUTPUT_AVI")"
"$GODOT_BIN" --path "$PROJECT_DIR" --write-movie "$OUTPUT_AVI" \
  --fixed-fps "$FPS" --quit-after "$FRAMES" --resolution "${WIDTH}x${HEIGHT}"
ffmpeg -y -i "$OUTPUT_AVI" -an -c:v libx264 -preset medium -crf 18 \
  -pix_fmt yuv420p -movflags +faststart "$OUTPUT_MP4"
test -s "$OUTPUT_MP4"
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate \
  -of default=noprint_wrappers=1 "$OUTPUT_MP4"
