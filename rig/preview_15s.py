"""Render a 15-second motion preview of the merged Frocks rig.

Includes the straightened lower legs, outward-shifted shoes, corrected foot rest angles, and lowered head.
This post-merge render checks connected joints and natural motion.
"""
import math
import os
import subprocess
from PIL import Image, ImageDraw, ImageFont
from rig.articulated_frocks import ArticulatedFrocksRig

W, H, FPS, SECONDS = 720, 1024, 24, 15
TOTAL = FPS * SECONDS
OUT = "frocks-rig-preview-15s.mp4"
rig = ArticulatedFrocksRig()

def smooth(a, b, t):
    x = max(0.0, min(1.0, (t-a)/(b-a)))
    return x*x*(3-2*x)

def pulse(t, a, b):
    return smooth(a, b, t) * (1.0-smooth(b, b+0.35, t))

def pose_at(t):
    # Smooth, readable tests of the existing parent-child joints.
    breath = 3.0 * math.sin(t * math.tau / 3.2)
    arms = pulse(t, 1.7, 3.1) - pulse(t, 4.8, 5.5)
    elbows = pulse(t, 4.4, 5.2) - pulse(t, 7.1, 7.7)
    step = pulse(t, 7.6, 8.5) - pulse(t, 10.5, 11.2)
    lean = pulse(t, 10.8, 11.7) - pulse(t, 13.2, 13.8)
    wave = math.sin((t-5.0)*math.tau*1.2) if 5.0 <= t <= 7.5 else 0.0
    angles = {
        "head": 3.5*math.sin(t*math.tau/4.8) + 4.0*lean,
        "torso": 2.5*lean,
        "sleeve_L": -48*arms + 8*wave*elbows,
        "sleeve_R": 48*arms - 8*wave*elbows,
        "forearm_hand_L": -42*elbows - 28*wave*elbows,
        "forearm_hand_R": 42*elbows + 28*wave*elbows,
        "thigh_L": -12*step,
        "thigh_R": 12*step,
        "shin_L": -24*step,
        "shin_R": 24*step,
    }
    return angles, breath

def background():
    im = Image.new("RGB", (W,H))
    pix = im.load()
    for y in range(H):
        f = y/(H-1)
        c = (int(14+12*f), int(20+12*f), int(35+18*f))
        for x in range(W):
            pix[x,y] = c
    d = ImageDraw.Draw(im, "RGBA")
    d.ellipse((70,120,650,700), fill=(52,83,117,34), outline=(125,165,205,38), width=2)
    d.ellipse((130,180,590,640), outline=(125,165,205,24), width=2)
    d.rounded_rectangle((28,28,W-28,H-28), radius=26, outline=(180,205,230,40), width=2)
    return im

bg = background()
font = ImageFont.load_default()
cmd = ["ffmpeg","-y","-f","rawvideo","-vcodec","rawvideo","-pix_fmt","rgb24",
       "-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-c:v","libx264",
       "-preset","veryfast","-crf","20","-pix_fmt","yuv420p",OUT]
proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for i in range(TOTAL):
    t = i/FPS
    angles, breath = pose_at(t)
    frame = bg.copy().convert("RGBA")
    char = rig.render(angles, breathing=breath)
    char = char.resize((W,H), Image.Resampling.LANCZOS)
    # Ground shadow anchors the character while retaining the original cut-out art.
    shadow = Image.new("RGBA",(W,H),(0,0,0,0))
    sd = ImageDraw.Draw(shadow)
    sd.ellipse((205,900,515,948), fill=(0,0,0,95))
    frame.alpha_composite(shadow)
    frame.alpha_composite(char)
    d = ImageDraw.Draw(frame, "RGBA")
    d.text((48,48), "FROCKS  /  RIG MOTION TEST", font=font, fill=(232,241,250,235))
    d.text((48,H-68), f"{t:04.1f}s   •   JOINT / GESTURE CHECK", font=font, fill=(190,207,224,205))
    # A small progress line makes the 15-second test easy to review.
    d.rounded_rectangle((48,H-42,W-48,H-36), radius=3, fill=(255,255,255,45))
    d.rounded_rectangle((48,H-42,48+(W-96)*(i+1)/TOTAL,H-36), radius=3, fill=(124,190,235,220))
    proc.stdin.write(frame.convert("RGB").tobytes())
proc.stdin.close()
if proc.wait() != 0:
    raise RuntimeError("ffmpeg gagal membuat video")
print(f"Rendered {OUT}: {SECONDS}s, {FPS}fps, {W}x{H}")
