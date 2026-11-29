#!/usr/bin/env bash
set -e
f="$1"

sudo apt-get update
sudo apt-get install -y ffmpeg

python3 -m venv .venv
. .venv/bin/activate
pip install pillow cairosvg

mkdir -p out frames
python3 engines/pillow_run.py "$f"
