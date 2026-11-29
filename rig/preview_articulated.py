"""Create diagnostic pose images for human inspection."""
import os
from PIL import Image, ImageDraw
from rig.articulated_frocks import ArticulatedFrocksRig

out_dir = "rig/previews"
os.makedirs(out_dir, exist_ok=True)
rig = ArticulatedFrocksRig()
poses = rig.diagnostic_poses()
thumb_w = 460
thumb_h = round(rig.canvas[1] * thumb_w / rig.canvas[0])
label_h = 34
cols = 3
rows = (len(poses) + cols - 1) // cols
sheet = Image.new("RGB", (cols*thumb_w, rows*(thumb_h+label_h)), "white")
draw = ImageDraw.Draw(sheet)

for i, (name, angles) in enumerate(poses.items()):
    im = Image.new("RGBA", rig.canvas, (238, 238, 238, 255))
    d = ImageDraw.Draw(im)
    tile = 64
    for y in range(0, rig.canvas[1], tile):
        for x in range(0, rig.canvas[0], tile):
            if (x//tile + y//tile) % 2:
                d.rectangle((x, y, x+tile, y+tile), fill=(218, 218, 218, 255))
    im.alpha_composite(rig.render(angles))
    im = im.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS).convert("RGB")
    im.save(os.path.join(out_dir, name + ".png"))
    x = (i % cols)*thumb_w
    y = (i // cols)*(thumb_h+label_h)
    sheet.paste(im, (x, y+label_h))
    draw.text((x+8, y+8), name, fill=(20, 20, 20))

sheet.save(os.path.join(out_dir, "contact_sheet.png"))
print("Generated", len(poses), "diagnostic poses")
