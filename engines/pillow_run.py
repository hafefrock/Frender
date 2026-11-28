import importlib.util
import os
import subprocess
import sys

path = sys.argv[1]
spec = importlib.util.spec_from_file_location("scene", path)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

os.makedirs("frames", exist_ok=True)
for i in range(m.FRAMES):
    m.frame(i).convert("RGB").save(f"frames/{i:05d}.png")

subprocess.run([
    "ffmpeg", "-y", "-framerate", str(m.FPS), "-i", "frames/%05d.png",
    "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "out/video.mp4",
], check=True)
