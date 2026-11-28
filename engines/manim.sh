#!/usr/bin/env bash
set -e
f="$1"

sudo apt-get update
sudo apt-get install -y ffmpeg libcairo2-dev libpango1.0-dev pkg-config python3-dev

python3 -m venv .venv
. .venv/bin/activate
pip install manim

mkdir -p out
manim -qm --media_dir media -o video "$f" Main
cp "$(find media -name 'video.mp4' | head -n1)" out/video.mp4
