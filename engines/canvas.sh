#!/usr/bin/env bash
set -e
f="$1"

sudo apt-get update
sudo apt-get install -y ffmpeg

mkdir -p out frames
npm install --no-save puppeteer
node engines/canvas.mjs "$f"

ffmpeg -y -framerate "$(cat fps.txt)" -i frames/%05d.png \
  -vf "pad=ceil(iw/2)*2:ceil(ih/2)*2" -c:v libx264 -pix_fmt yuv420p out/video.mp4
