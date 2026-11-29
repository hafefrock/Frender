"""Frocks 2D cut-out rig with pivot-based rotation and joint overlap.

All coordinates are on the original 1536x2730 character sheet used by Scene 1.
The source PNGs remain unchanged; overlap is produced at render time.
"""
from __future__ import annotations

import math
import os
from dataclasses import dataclass
from typing import Mapping

from PIL import Image


CANVAS = (1536, 2730)
ASSET_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")

# (asset name, top-left on source sheet, pivot as normalized (x, y), layer)
PARTS = {
    "thigh_L": ("thigh_L.png", (527, 1609), (0.50, 0.035), 10),
    "thigh_R": ("thigh_R.png", (792, 1609), (0.50, 0.035), 11),
    "shin_L": ("shin_L.png", (513, 2039), (0.50, 0.035), 20),
    "shin_R": ("shin_R.png", (854, 2039), (0.50, 0.035), 21),
    "shoe_L": ("shoe_L.png", (446, 2447), (0.28, 0.18), 30),
    "shoe_R": ("shoe_R.png", (894, 2446), (0.72, 0.18), 31),
    "pelvis": ("pelvis.png", (550, 1286), (0.50, 0.04), 40),
    "sleeve_L": ("sleeve_L.png", (281, 642), (0.82, 0.08), 50),
    "sleeve_R": ("sleeve_R.png", (1073, 642), (0.18, 0.08), 51),
    "forearm_hand_L": ("forearm_hand_L.png", (272, 1090), (0.50, 0.025), 60),
    "forearm_hand_R": ("forearm_hand_R.png", (1121, 1090), (0.50, 0.025), 61),
    "torso": ("torso.png", (505, 534), (0.50, 0.08), 70),
    "head": ("head.png", (625, 118), (0.50, 0.91), 80),
}

# A small scale increase keeps cut edges tucked beneath their parent pieces.
# It is deliberately subtle to avoid visibly changing Frocks' proportions.
JOINT_SCALE = {
    "sleeve_L": 1.025, "sleeve_R": 1.025,
    "forearm_hand_L": 1.035, "forearm_hand_R": 1.035,
    "thigh_L": 1.025, "thigh_R": 1.025,
    "shin_L": 1.025, "shin_R": 1.025,
}


@dataclass(frozen=True)
class Part:
    name: str
    image: Image.Image
    x: float
    y: float
    pivot_x: float
    pivot_y: float
    layer: int


def _scaled_about_pivot(image: Image.Image, pivot: tuple[float, float], scale: float):
    if abs(scale - 1.0) < 1e-5:
        return image, pivot
    w, h = image.size
    nw, nh = round(w * scale), round(h * scale)
    resized = image.resize((nw, nh), Image.Resampling.LANCZOS)
    return resized, (pivot[0] * scale, pivot[1] * scale)


def _rotate_crop(image: Image.Image, x: float, y: float,
                 pivot: tuple[float, float], degrees: float):
    """Rotate one cropped PNG around a world-space pivot without clipping."""
    if abs(degrees) < 1e-5:
        return image, (round(x), round(y))
    px, py = pivot
    w, h = image.size
    a = math.radians(degrees)
    c, s = math.cos(a), math.sin(a)
    corners = [(x, y), (x+w, y), (x, y+h), (x+w, y+h)]
    rotated = []
    for cx, cy in corners:
        dx, dy = cx-px, cy-py
        rotated.append((px + c*dx + s*dy, py - s*dx + c*dy))
    min_x = math.floor(min(p[0] for p in rotated))
    min_y = math.floor(min(p[1] for p in rotated))
    max_x = math.ceil(max(p[0] for p in rotated))
    max_y = math.ceil(max(p[1] for p in rotated))
    # Inverse affine map: output pixel -> source pixel.
    coeffs = (
        c, -s, px - c*min_x + s*min_y - x,
        s,  c, py - s*min_x - c*min_y - y,
    )
    out = image.transform(
        (max_x-min_x, max_y-min_y),
        Image.Transform.AFFINE, coeffs,
        resample=Image.Resampling.BICUBIC,
    )
    return out, (min_x, min_y)


class FrocksRig:
    """Render Frocks from the original 13 transparent PNG body parts.

    Angles are degrees. Positive values rotate counter-clockwise.
    Example: rig.render({"forearm_hand_L": -25, "head": 4})
    """

    def __init__(self, asset_dir: str = ASSET_DIR, canvas: tuple[int, int] = CANVAS):
        self.asset_dir = asset_dir
        self.canvas = canvas
        self.parts: dict[str, Part] = {}
        for name, (filename, (x, y), pivot_ratio, layer) in PARTS.items():
            path = os.path.join(asset_dir, filename)
            if not os.path.isfile(path):
                raise FileNotFoundError(f"Asset Frocks tidak ditemukan: {path}")
            image = Image.open(path).convert("RGBA")
            px, py = image.width*pivot_ratio[0], image.height*pivot_ratio[1]
            image, (px, py) = _scaled_about_pivot(image, (px, py), JOINT_SCALE.get(name, 1.0))
            # Keep the pivot fixed while scaling the art around it.
            sx = x + PARTS[name][1][0] * 0  # explicit no-op; placement stays source-sheet based
            self.parts[name] = Part(name, image, x-(px-image.width*pivot_ratio[0]),
                                    y-(py-image.height*pivot_ratio[1]), x+px-(x-(px-image.width*pivot_ratio[0])),
                                    y+py-(y-(py-image.height*pivot_ratio[1])), layer)

    def render(self, angles: Mapping[str, float] | None = None,
               breathing: float = 0.0) -> Image.Image:
        angles = angles or {}
        canvas = Image.new("RGBA", self.canvas, (0, 0, 0, 0))
        for name, part in sorted(self.parts.items(), key=lambda item: item[1].layer):
            angle = float(angles.get(name, 0.0))
            image, pos = _rotate_crop(
                part.image, part.x, part.y,
                (part.pivot_x, part.pivot_y), angle,
            )
            canvas.alpha_composite(image, pos)
        if breathing:
            # Tiny whole-body vertical offset; no independent limb drift.
            shifted = Image.new("RGBA", self.canvas, (0, 0, 0, 0))
            shifted.alpha_composite(canvas, (0, round(breathing)))
            canvas = shifted
        return canvas

    @staticmethod
    def validation_poses() -> dict[str, dict[str, float]]:
        """Repeatable poses for checking seams and pivot direction."""
        return {
            "neutral": {},
            "arms_up": {"sleeve_L": 28, "sleeve_R": -28,
                        "forearm_hand_L": 22, "forearm_hand_R": -22},
            "elbows_bent": {"forearm_hand_L": -48, "forearm_hand_R": 48},
            "head_turn": {"head": 7},
            "knees_bent": {"shin_L": -24, "shin_R": 24},
            "full_pose": {"head": -4, "sleeve_L": 18, "sleeve_R": -18,
                          "forearm_hand_L": -35, "forearm_hand_R": 35,
                          "thigh_L": -8, "thigh_R": 8,
                          "shin_L": -18, "shin_R": 18},
        }
