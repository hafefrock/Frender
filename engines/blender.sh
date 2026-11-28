#!/usr/bin/env bash
set -e
f="$1"

sudo apt-get update
sudo apt-get install -y blender ffmpeg

mkdir -p out frames
export FRAMES_DIR="$PWD/frames"
export FPS=24

blender -b --python "$f"

ffmpeg -y -framerate "$FPS" -i frames/%04d.png -c:v libx264 -pix_fmt yuv420p out/video.mp4
