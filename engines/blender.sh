#!/usr/bin/env bash
set -e
f="$1"

sudo apt-get update
sudo apt-get install -y blender ffmpeg unzip python3-numpy

for z in assets/*.zip; do
  [ -f "$z" ] && unzip -oq "$z" -d assets/
done

blender --version | head -n1

mkdir -p out frames
export FRAMES_DIR="$PWD/frames"
export FPS=24

blender -b --python "$f"

if ! ls frames/*.png >/dev/null 2>&1; then
  echo "Blender tidak menghasilkan frame. Lihat error di atas."
  exit 1
fi

ffmpeg -y -framerate "$FPS" -i frames/%04d.png \
  -vf "pad=ceil(iw/2)*2:ceil(ih/2)*2" -c:v libx264 -pix_fmt yuv420p out/video.mp4
