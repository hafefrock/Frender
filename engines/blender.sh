#!/usr/bin/env bash
set -e
f="$1"

sudo apt-get update
sudo apt-get install -y ffmpeg unzip xz-utils curl
sudo apt-get install -y libxi6 libxxf86vm1 libxfixes3 libxrender1 libxkbcommon0 libgl1 libsm6 libegl1 || true

for z in assets/*.zip; do
  [ -f "$z" ] && unzip -oq "$z" -d assets/
done

BL_VER=4.2.3
BASE="blender-${BL_VER}-linux-x64.tar.xz"
MIRRORS=(
  "https://download.blender.org/release/Blender4.2/$BASE"
  "https://mirrors.ocf.berkeley.edu/blender/release/Blender4.2/$BASE"
  "https://ftp.nluug.nl/pub/graphics/blender/release/Blender4.2/$BASE"
  "https://mirror.clarkson.edu/blender/release/Blender4.2/$BASE"
  "https://mirrors.dotsrc.org/blender/blender-release/Blender4.2/$BASE"
)

BLENDER=""
for u in "${MIRRORS[@]}"; do
  echo "Mencoba unduh Blender dari: $u"
  rm -f blender.tar.xz
  if curl -fL --retry 2 -A "Mozilla/5.0" -o blender.tar.xz "$u" && [ "$(stat -c%s blender.tar.xz)" -gt 100000000 ]; then
    tar -xf blender.tar.xz
    BLENDER="$PWD/blender-${BL_VER}-linux-x64/blender"
    echo "Blender resmi berhasil diunduh"
    break
  fi
done

if [ -z "$BLENDER" ]; then
  echo "Semua mirror gagal, memakai Blender dari apt"
  sudo apt-get install -y blender python3-numpy
  BLENDER=blender
fi
"$BLENDER" --version | head -n1

mkdir -p out frames
export FRAMES_DIR="$PWD/frames"
export FPS=24

"$BLENDER" -b --python "$f"

if ! ls frames/*.png >/dev/null 2>&1; then
  echo "Blender tidak menghasilkan frame. Lihat error di atas."
  exit 1
fi

ffmpeg -y -framerate "$FPS" -i frames/%04d.png \
  -vf "pad=ceil(iw/2)*2:ceil(ih/2)*2" -c:v libx264 -pix_fmt yuv420p out/video.mp4
