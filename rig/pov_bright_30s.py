"""Render a bright 30-second first-person POV story starring Frocks.

The viewer sees the world through Frocks' eyes; the original Frocks forearm/hand
cut-outs appear in the foreground to keep the character identity in the shot.
"""
import math
import os
import subprocess
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(__file__))
ASSETS = os.path.join(ROOT, "assets")
W, H, FPS, SECONDS = 720, 1280, 24, 30
TOTAL = FPS * SECONDS
OUT = "frocks-pov-bright-30s.mp4"

def ease(a, b, t):
    x = max(0.0, min(1.0, (t-a)/(b-a)))
    return x*x*(3-2*x)

def font(size, bold=False):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for path in paths:
        if os.path.isfile(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

FONT = font(25, True)
SMALL = font(18)
TITLE = font(38, True)

def gradient(top, bottom):
    im = Image.new("RGB", (W, H))
    px = im.load()
    for y in range(H):
        f = y / (H-1)
        c = tuple(int(top[k]*(1-f)+bottom[k]*f) for k in range(3))
        for x in range(W):
            px[x, y] = c
    return im.convert("RGBA")

def flower(draw, x, y, scale, phase, alpha=255):
    colors = [(255,112,142), (255,205,82), (171,130,255), (255,245,220), (100,205,170)]
    color = colors[int(phase) % len(colors)]
    r = 8*scale
    for j in range(5):
        a = j*math.tau/5
        cx, cy = x+math.cos(a)*r, y+math.sin(a)*r
        draw.ellipse((cx-r*.62, cy-r*.62, cx+r*.62, cy+r*.62), fill=(*color,alpha))
    draw.ellipse((x-r*.42,y-r*.42,x+r*.42,y+r*.42), fill=(255,222,105,alpha))

def hand_asset(name, size, angle):
    path = os.path.join(ASSETS, name)
    im = Image.open(path).convert("RGBA")
    ratio = min(size[0]/im.width, size[1]/im.height)
    im = im.resize((max(1,int(im.width*ratio)), max(1,int(im.height*ratio))), Image.Resampling.LANCZOS)
    return im.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)

LEFT_HAND = hand_asset("forearm_hand_L.png", (230, 390), 8)
RIGHT_HAND = hand_asset("forearm_hand_R.png", (230, 390), -8)

def scene(t):
    # Camera moves from a cozy doorway into a sunny, colorful garden.
    im = gradient((255,211,169), (112,207,220))
    d = ImageDraw.Draw(im, "RGBA")
    bob = math.sin(t*math.tau/3.6)*5
    reveal = ease(0.0, 6.5, t)

    # Sun and soft drifting clouds.
    sun_x = 565 + 12*math.sin(t*.45)
    d.ellipse((sun_x-82, 95, sun_x+82, 259), fill=(255,239,155,245))
    for k in range(3):
        x = (80 + k*255 + t*(9+k*3)) % 900 - 90
        y = 155 + k*78
        d.ellipse((x,y,x+105,y+45), fill=(255,255,255,155))
        d.ellipse((x+35,y-20,x+125,y+45), fill=(255,255,255,155))
        d.ellipse((x+75,y,x+165,y+45), fill=(255,255,255,155))

    # Distant hills and layered garden parallax.
    shift1 = int(t*5) % 180
    d.ellipse((-160-shift1, 500, 430-shift1, 910), fill=(115,204,146,255))
    d.ellipse((250-shift1//2, 455, 900-shift1//2, 930), fill=(93,190,139,255))
    d.rectangle((0,760,W,H), fill=(82,174,112,255))
    d.polygon([(0,930),(140,780),(290,930),(440,785),(720,930),(720,H),(0,H)], fill=(103,188,112,255))

    # Door frame fades away as Frocks steps outside.
    door_alpha = int(245*(1-reveal))
    if door_alpha:
        d.rectangle((0,0,65,H), fill=(116,76,65,door_alpha))
        d.rectangle((655,0,720,H), fill=(116,76,65,door_alpha))
        d.rectangle((60,0,660,72), fill=(116,76,65,door_alpha))
        d.rounded_rectangle((85,95,635,1040), radius=18, outline=(255,226,183,door_alpha), width=14)

    # Foreground flowers with gentle parallax.
    for k in range(34):
        x = (k*83 + int(t*17)) % (W+40) - 20
        y = 790 + (k*47)%420
        flower(d, x, y, .55 + (k%4)*.17, k, 220)

    # Little path leading into the garden.
    d.polygon([(260, H),(335,790),(390,790),(500,H)], fill=(241,207,151,230))
    for k in range(5):
        y = 850 + k*85
        d.ellipse((335-k*8,y,385+k*8,y+13), fill=(255,239,205,170))

    # Magical flower interaction: glow, petals, and tiny sparkles.
    touch = ease(12.0, 14.2, t) * (1-ease(18.5,20.0,t))
    if touch > 0:
        glow = int(130*touch)
        d.ellipse((105,635,335,865), fill=(255,245,154,glow))
        flower(d, 220, 745, 2.5, 1, int(255*touch))
        for k in range(12):
            a = k*math.tau/12 + t*1.7
            rr = 62 + 28*math.sin(t*4+k)
            x, y = 220+math.cos(a)*rr, 745+math.sin(a)*rr
            d.ellipse((x-4,y-4,x+4,y+4), fill=(255,255,220,int(230*touch)))

    # Butterflies flutter toward the camera in the final third.
    flight = ease(19.5, 22.0, t)
    if flight > 0:
        for k in range(7):
            x = (90 + k*92 + math.sin(t*3+k)*38 + t*17) % 760
            y = 410 + k*43 + math.sin(t*4+k*1.7)*35 - flight*75
            flap = 8 + 7*abs(math.sin(t*13+k))
            c = [(255,116,152,240),(255,215,90,240),(177,132,255,240)][k%3]
            d.ellipse((x-flap-5,y-8,x,y+8), fill=c)
            d.ellipse((x,y-8,x+flap+5,y+8), fill=c)
            d.line((x,y-4,x,y+12), fill=(75,70,90,220), width=2)

    # POV hands: reach to the flower, then lift into a friendly wave.
    reach = ease(10.5, 13.0, t) * (1-ease(16.5,18.0,t))
    wave = ease(26.0, 27.0, t)
    left = LEFT_HAND
    right = RIGHT_HAND
    if reach > 0:
        left = LEFT_HAND.rotate(-24*reach, resample=Image.Resampling.BICUBIC, expand=True)
        right = RIGHT_HAND.rotate(15*reach, resample=Image.Resampling.BICUBIC, expand=True)
    if wave > 0:
        left = LEFT_HAND.rotate(-18*math.sin(t*9)*wave, resample=Image.Resampling.BICUBIC, expand=True)
        right = RIGHT_HAND.rotate(18*math.sin(t*9+1)*wave, resample=Image.Resampling.BICUBIC, expand=True)
    frame = im
    frame.alpha_composite(left, (-42, H-left.height+110+int(bob)))
    frame.alpha_composite(right, (W-right.width+38, H-right.height+105-int(bob)))
    d = ImageDraw.Draw(frame, "RGBA")

    # POV camera micro-movement and soft vignette-like framing.
    d.rounded_rectangle((12,12,W-12,H-12), radius=28, outline=(255,255,255,75), width=3)

    # Short story captions, no narration/audio generated in this preview.
    if t < 6:
        caption = "Pintu terbuka… petualangan dimulai!"
    elif t < 12:
        caption = "Wah, indah sekali di sini!"
    elif t < 20:
        caption = "Bunga ajaib! Coba kusentuh…"
    elif t < 27:
        caption = "Hai, kupu-kupu warna-warni!"
    else:
        caption = "Dunia jadi lebih indah saat kita berani melangkah."
    d.rounded_rectangle((34,H-150,W-34,H-66), radius=24, fill=(48,75,78,155))
    box = d.textbbox((0,0), caption, font=FONT)
    tw = box[2]-box[0]
    d.text(((W-tw)//2,H-124), caption, font=FONT, fill=(255,255,245,255), stroke_width=1, stroke_fill=(65,85,80,180))
    d.text((34,38), "FROCKS  •  POV ADVENTURE", font=SMALL, fill=(255,255,255,220))
    return frame.convert("RGB")

cmd = [
    "ffmpeg","-y","-f","rawvideo","-vcodec","rawvideo","-pix_fmt","rgb24",
    "-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-c:v","libx264",
    "-preset","veryfast","-crf","19","-pix_fmt","yuv420p",OUT
]
proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for i in range(TOTAL):
    proc.stdin.write(scene(i/FPS).tobytes())
proc.stdin.close()
if proc.wait() != 0:
    raise RuntimeError("ffmpeg gagal membuat video POV Frocks")
print(f"Rendered {OUT}: {SECONDS}s, {FPS}fps, {W}x{H}")
