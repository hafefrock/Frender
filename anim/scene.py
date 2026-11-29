# engine: pillow
# Scene 1 — Besok Aku Akan Berubah | Frocks
# 60 detik, 24 fps, 16:9. Asset PNG dibaca langsung dari folder assets/.
from PIL import Image, ImageDraw, ImageFont
import os, math

W, H, FPS, FRAMES = 1920, 1080, 24, 1440
ASSET_DIR = os.path.join(os.getcwd(), "assets")

PARTS = [
    ("head", (625, 118)), ("torso", (505, 534)),
    ("sleeve_L", (281, 642)), ("sleeve_R", (1073, 642)),
    ("forearm_hand_L", (272, 1090)), ("forearm_hand_R", (1121, 1090)),
    ("pelvis", (550, 1286)), ("thigh_L", (527, 1609)),
    ("thigh_R", (792, 1609)), ("shin_L", (513, 2039)),
    ("shin_R", (854, 2039)), ("shoe_L", (446, 2447)),
    ("shoe_R", (894, 2446)),
]

def font(size, bold=False):
    path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    if os.path.exists(path):
        return ImageFont.truetype(path, size)
    return ImageFont.load_default()

def load_character():
    sheet = Image.new("RGBA", (1536, 2730), (0, 0, 0, 0))
    for name, (x, y) in PARTS:
        path = os.path.join(ASSET_DIR, name + ".png")
        if not os.path.isfile(path):
            raise FileNotFoundError("Asset Frocks tidak ditemukan: " + path)
        sheet.alpha_composite(Image.open(path).convert("RGBA"), (x, y))
    return sheet.crop(sheet.getbbox())

CHARACTER = load_character()
CHAR_H = 850
CHAR_W = int(CHARACTER.width * CHAR_H / CHARACTER.height)
CHARACTER = CHARACTER.resize((CHAR_W, CHAR_H), Image.Resampling.LANCZOS)

def ease(a, b, t):
    x = max(0.0, min(1.0, (t-a)/(b-a)))
    return x*x*(3-2*x)

def centered(draw, xy, text, fnt, fill):
    draw.text(xy, text, font=fnt, fill=fill, anchor="mm",
              stroke_width=1, stroke_fill=(8, 14, 27, 210))

def frame(i):
    t = i / FPS
    im = Image.new("RGB", (W, H), (16, 24, 39))
    d = ImageDraw.Draw(im, "RGBA")

    # Kamar malam, jendela, dan cahaya kota.
    d.rectangle((0, 0, W, 760), fill=(19, 31, 49, 255))
    d.rectangle((0, 760, W, H), fill=(28, 34, 45, 255))
    d.rectangle((80, 100, 620, 590), fill=(37, 57, 79, 255), outline=(105, 126, 148, 255), width=12)
    d.rectangle((105, 125, 595, 565), fill=(13, 23, 40, 255))
    d.line((350, 125, 350, 565), fill=(90, 111, 135, 180), width=7)
    d.line((105, 345, 595, 345), fill=(90, 111, 135, 180), width=7)
    for k in range(22):
        x, y = 125 + (k*71)%445, 145 + (k*47)%390
        d.ellipse((x, y, x+4, y+4), fill=(233, 184, 93, 150))

    # Lampu meja, meja belajar, buku terbuka, dan ponsel.
    d.line((1510, 420, 1510, 700), fill=(102, 113, 128, 255), width=18)
    d.polygon([(1415, 420), (1605, 420), (1565, 300), (1455, 300)], fill=(225, 174, 91, 255))
    d.ellipse((1370, 650, 1650, 730), fill=(233, 184, 93, 28))
    d.rectangle((1050, 680, 1880, 735), fill=(92, 66, 57, 255))
    d.rectangle((1090, 735, 1135, 1030), fill=(57, 47, 48, 255))
    d.rectangle((1790, 735, 1835, 1030), fill=(57, 47, 48, 255))
    d.polygon([(1220, 640), (1515, 640), (1550, 680), (1245, 680)], fill=(226, 218, 197, 255))
    d.line((1380, 642, 1390, 675), fill=(150, 142, 130, 255), width=3)
    d.rounded_rectangle((1640, 615, 1725, 680), radius=12, fill=(7, 12, 21, 255), outline=(125, 144, 162, 255), width=4)
    d.rounded_rectangle((1650, 625, 1715, 670), radius=6, fill=(42, 76, 104, 255))
    d.ellipse((1678, 639, 1688, 649), fill=(233, 184, 93, 255))

    # Karakter asli Frocks disusun dari 13 PNG, dengan gerak napas halus.
    bob = math.sin(t*2.0)*4
    scale = 1.0 + math.sin(t*1.5)*0.003
    cw, ch = int(CHAR_W*scale), int(CHAR_H*scale)
    character = CHARACTER.resize((cw, ch), Image.Resampling.LANCZOS)
    character = character.rotate(math.sin(t*0.65)*0.45, resample=Image.Resampling.BICUBIC, expand=True)
    im_rgba = im.convert("RGBA")
    im_rgba.alpha_composite(character, (480 + int(8*math.sin(t*0.35)), 205 + int(bob)))
    im = im_rgba.convert("RGB")

    # Transisi suasana dari sore ke larut malam.
    night = ease(10, 44, t)
    overlay = Image.new("RGBA", (W, H), (5, 9, 22, int(65*night)))
    im = Image.alpha_composite(im.convert("RGBA"), overlay).convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")

    # Jam bergerak dari 18:00 menuju 23:59.
    mins = int(min(359, max(0, t/60*359)))
    clock = f"{18 + mins//60:02d}:{mins%60:02d}"
    d.rounded_rectangle((1530, 80, 1810, 205), radius=24, fill=(7, 13, 24, 175), outline=(115, 140, 168, 160), width=2)
    centered(d, (1670, 143), clock, font(58, True), (241, 217, 165, 255))

    # Sisipan visual ponsel/notifikasi.
    phone_alpha = int(220 * ease(14, 18, t) * (1-ease(29, 33, t)))
    if phone_alpha > 0:
        d.rounded_rectangle((805, 345, 1115, 820), radius=42, fill=(5, 9, 16, phone_alpha), outline=(130, 151, 173, phone_alpha), width=8)
        d.rounded_rectangle((827, 390, 1093, 770), radius=24, fill=(30, 51, 72, phone_alpha))
        centered(d, (960, 465), "Notifikasi", font(32, True), (241, 217, 165, phone_alpha))
        for j, label in enumerate(["Satu video lagi…", "Waktu terus berjalan", "Sudah 30 menit"]):
            d.rounded_rectangle((850, 515+j*72, 1070, 570+j*72), radius=12, fill=(70, 91, 113, phone_alpha))
            d.text((870, 532+j*72), label, font=font(19), fill=(245, 240, 228, phone_alpha))

    if t < 15:
        caption = "Semuanya dimulai dari satu janji."
    elif t < 30:
        caption = "Satu video lagi… lalu satu lagi."
    elif t < 45:
        caption = "Lima menit berubah menjadi berjam-jam."
    else:
        caption = "Besok… aku akan berubah."
    alpha = int(235 * min(1, ease(1, 3, t)) * (1-ease(58, 60, t)))
    d.rounded_rectangle((260, 900, 1660, 1010), radius=26, fill=(7, 13, 24, int(alpha*0.72)))
    centered(d, (960, 955), caption, font(39, True), (241, 217, 165, alpha))

    # Push-in kamera perlahan.
    zoom = 1.0 + 0.025*ease(0, 60, t)
    if zoom > 1.001:
        nw, nh = int(W*zoom), int(H*zoom)
        im = im.resize((nw, nh), Image.Resampling.LANCZOS)
        left, top = (nw-W)//2, (nh-H)//2
        im = im.crop((left, top, left+W, top+H))
    return im
