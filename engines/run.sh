#!/usr/bin/env bash
set -e
shopt -s nullglob

files=(anim/scene.*)
if [ ${#files[@]} -ne 1 ]; then
  echo "Folder anim/ harus berisi tepat satu file scene.* (ditemukan ${#files[@]})"
  exit 1
fi
f="${files[0]}"

e=$(head -n1 "$f" | grep -oiE 'engine: *[a-z]+' | sed 's/.*: *//' | tr 'A-Z' 'a-z' || true)

if [ -z "$e" ] || [ ! -f "engines/$e.sh" ] || [ "$e" = "run" ]; then
  echo "Baris pertama harus berisi 'engine: <nama>'. Mesin yang tersedia:"
  ls engines/*.sh | sed 's#engines/##;s#\.sh##' | grep -v '^run$'
  exit 1
fi

echo "Mesin: $e | File: $f"
bash "engines/$e.sh" "$f"

if [ ! -f out/video.mp4 ]; then
  echo "out/video.mp4 tidak terbentuk"
  exit 1
fi
