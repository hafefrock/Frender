"""Render diagnostic poses for the Frocks cut-out rig."""
import os
from PIL import Image, ImageDraw
from frocks_rig import FrocksRig


OUT = os.path.join(os.path.dirname(__file__), "previews")
os.makedirs(OUT, exist_ok=True)
rig = FrocksRig()
poses = rig.validation_poses()

thumb_w = 384
thumb_h = round(rig.canvas[1] * thumb_w / rig.canvas[0])
cards = []
for name, angles in poses.items():
    character = rig.render(angles)
    # Checkerboard makes transparent gaps at joints visible.
    bg = Image.new("RGBA", rig.canvas, (232, 232, 232, 255))
    draw = ImageDraw.Draw(bg)
    tile = 48
    for yy in range(0, rig.canvas[1], tile):
        for xx in range(0, rig.canvas[0], tile):
            if (xx//tile + yy//tile) % 2:
                draw.rectangle((xx, yy, xx+tile, yy+tile), fill=(210, 210, 210, 255))
    bg.alpha_composite(character)
    bg = bg.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
    bg.convert("RGB").save(os.path.join(OUT, name + ".png"))
    cards.append((name, bg))

label_h = 34
cols = 3
rows = (len(cards) + cols - 1) // cols
sheet = Image.new("RGB", (cols*thumb_w, rows*(thumb_h+label_h)), "white")
d = ImageDraw.Draw(sheet)
for i, (name, img) in enumerate(cards):
    x = (i % cols)*thumb_w
    y = (i // cols)*(thumb_h+label_h)
    sheet.paste(img.convert("RGB"), (x, y+label_h))
    d.text((x+8, y+8), name, fill=(20, 20, 20))
sheet.save(os.path.join(OUT, "contact_sheet.png"))
print("Preview rig selesai:", os.path.abspath(OUT))
