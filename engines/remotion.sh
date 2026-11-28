#!/usr/bin/env bash
set -e
f="$1"

sudo apt-get update
sudo apt-get install -y libnss3 libdbus-1-3 libatk1.0-0 libatk-bridge2.0-0 \
  libasound2t64 libxrandr2 libxkbcommon-dev libxfixes3 libxcomposite1 \
  libxdamage1 libgbm-dev libcups2 libpango-1.0-0 libcairo2

rm -rf work
cp -r remotion-template work
cp "$f" work/src/scene.tsx
mkdir -p out

cd work
npm install
npx remotion render src/index.ts Main ../out/video.mp4
