#!/usr/bin/env bash
set -e
f="$1"

sudo apt-get update
sudo apt-get install -y libnss3 libdbus-1-3 libatk1.0-0 libatk-bridge2.0-0 \
  libasound2t64 libxrandr2 libxkbcommon-dev libxfixes3 libxcomposite1 \
  libxdamage1 libgbm-dev libcups2 libpango-1.0-0 libcairo2 ffmpeg

rm -rf work
cp -r remotion-template work
cp "$f" work/src/scene.tsx
mkdir -p out

cd work
npm install
npx remotion render src/index.ts Main ../out/video.mp4

# Optional Indonesian narration: generated at render time, then mixed into the MP4.
if [ -f ../audio/narration.txt ]; then
  VOICE_TEXT="$(cat ../audio/narration.txt)"
  if python -m pip install --quiet --break-system-packages edge-tts && \
     python -m edge_tts --voice id-ID-GadisNeural --rate=-8% --pitch=-2Hz \
       --text "$VOICE_TEXT" --write-media narration.mp3; then
    ffmpeg -y -i ../out/video.mp4 -i narration.mp3 \
      -filter_complex "[1:a]adelay=1200|1200,apad,atrim=0:30[a]" \
      -map 0:v:0 -map "[a]" -c:v copy -c:a aac -b:a 160k -t 30 ../out/video_with_audio.mp4
    mv ../out/video_with_audio.mp4 ../out/video.mp4
  else
    echo "Edge TTS tidak tersedia; mencoba fallback eSpeak NG."
    sudo apt-get install -y espeak-ng
    espeak-ng -v id -s 145 -p 45 -w narration.wav "$VOICE_TEXT"
    ffmpeg -y -i ../out/video.mp4 -i narration.wav \
      -filter_complex "[1:a]adelay=1200|1200,apad,atrim=0:30[a]" \
      -map 0:v:0 -map "[a]" -c:v copy -c:a aac -b:a 128k -t 30 ../out/video_with_audio.mp4
    mv ../out/video_with_audio.mp4 ../out/video.mp4
  fi
fi
