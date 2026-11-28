# engine: pillow
from PIL import Image, ImageDraw

W, H, FPS, FRAMES = 360, 640, 12, 48


def frame(i):
    im = Image.new("RGB", (W, H), (94, 200, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 500, W, H], fill=(62, 207, 90))
    naik = abs((i % 12) - 6) * 50
    y = 440 - (300 - naik)
    d.ellipse([155, y, 205, y + 50], fill=(255, 214, 0), outline=(0, 0, 0), width=4)
    return im
