"""Hierarchical cut-out rig for Frocks.

The rig keeps the supplied artwork intact and transforms children around joints
inherited from their parents. Joint overlap is configurable in the skeleton.
"""
from __future__ import annotations

import math
import os
from dataclasses import dataclass
from typing import Mapping

from PIL import Image


ROOT = os.path.dirname(os.path.dirname(__file__))
DEFAULT_ASSET_DIR = os.path.join(ROOT, "assets")
DEFAULT_CANVAS = (1920, 2730)


@dataclass(frozen=True)
class JointPart:
    asset: str
    parent: str | None
    # Parent-local point where this part is attached.
    parent_anchor: tuple[float, float] | None
    # Attachment point inside this part's own artwork.
    pivot: tuple[float, float]
    # Initial top-left when the part is a root.
    root_position: tuple[float, float] | None
    layer: int
    scale: float = 1.0
    # Small rest-angle correction for artwork whose drawn baseline is tilted.
    rest_angle: float = 0.0


# Base positions are taken from the existing Frender scene composition.
# Child pivots are moved into the parent joint to remove the visible gaps.
SKELETON: dict[str, JointPart] = {
    "torso": JointPart("torso.png", None, None, (262, 48), (697, 534), 50),
    "head": JointPart("head.png", "torso", (262, 16), (143, 340), None, 90, 1.015),
    "sleeve_L": JointPart("sleeve_L.png", "torso", (16, 142), (145, 28), None, 70, 1.04),
    "sleeve_R": JointPart("sleeve_R.png", "torso", (509, 142), (37, 28), None, 71, 1.04),
    "forearm_hand_L": JointPart("forearm_hand_L.png", "sleeve_L", (78, 385), (72, 12), None, 80, 1.04),
    "forearm_hand_R": JointPart("forearm_hand_R.png", "sleeve_R", (104, 385), (72, 12), None, 81, 1.04),
    "pelvis": JointPart("pelvis.png", "torso", (262, 695), (218, 18), None, 60, 1.025),
    "thigh_L": JointPart("thigh_L.png", "pelvis", (112, 260), (108, 18), None, 20, 1.04),
    "thigh_R": JointPart("thigh_R.png", "pelvis", (326, 260), (108, 18), None, 21, 1.04),
    # Knee anchors follow the actual lower edge of each separate thigh artwork.
    # The two thigh cut-outs are not geometrically identical: the left knee
    # lands left-of-center while the right knee lands right-of-center.
    "shin_L": JointPart("shin_L.png", "thigh_L", (84, 382), (84, 14), None, 10, 1.045),
    "shin_R": JointPart("shin_R.png", "thigh_R", (131, 382), (84, 14), None, 11, 1.045),
    # Shift the shoe artwork outward around the ankle: left shoe left, right shoe right.
    "shoe_L": JointPart("shoe_L.png", "shin_L", (84, 372), (105, 24), None, 5, 1.035, 6.0),
    "shoe_R": JointPart("shoe_R.png", "shin_R", (84, 372), (85, 24), None, 6, 1.035, -6.0),
}


def _rotate_point(point: tuple[float, float], pivot: tuple[float, float], degrees: float):
    x, y = point
    px, py = pivot
    a = math.radians(degrees)
    c, s = math.cos(a), math.sin(a)
    dx, dy = x-px, y-py
    return (px + c*dx + s*dy, py - s*dx + c*dy)


def _transform_image(image: Image.Image, world_pivot: tuple[float, float],
                     local_pivot: tuple[float, float], degrees: float):
    """Rotate a part around its joint and return image plus world top-left."""
    px, py = world_pivot
    lx, ly = local_pivot
    w, h = image.size
    corners = [(0, 0), (w, 0), (0, h), (w, h)]
    world = [_rotate_point((px + x-lx, py + y-ly), (px, py), degrees)
             for x, y in corners]
    min_x = math.floor(min(p[0] for p in world))
    min_y = math.floor(min(p[1] for p in world))
    max_x = math.ceil(max(p[0] for p in world))
    max_y = math.ceil(max(p[1] for p in world))
    a = math.radians(degrees)
    c, s = math.cos(a), math.sin(a)
    # Inverse mapping from output coordinates to source image coordinates.
    # Source = R(+angle) * (output - world_pivot) + local_pivot.
    coeffs = (
        c, -s, lx + c*(min_x-px) - s*(min_y-py),
        s,  c, ly + s*(min_x-px) + c*(min_y-py),
    )
    rotated = image.transform(
        (max_x-min_x, max_y-min_y), Image.Transform.AFFINE, coeffs,
        resample=Image.Resampling.BICUBIC,
    )
    return rotated, (min_x, min_y)


class ArticulatedFrocksRig:
    """Render a complete Frocks character using hierarchical joint transforms.

    Angle keys are part names and values are local joint rotations in degrees.
    A child's joint position and world angle inherit its parent's transform.
    """

    def __init__(self, asset_dir: str = DEFAULT_ASSET_DIR,
                 canvas: tuple[int, int] = DEFAULT_CANVAS):
        self.asset_dir = asset_dir
        self.canvas = canvas
        self.art: dict[str, Image.Image] = {}
        self.pivots: dict[str, tuple[float, float]] = {}
        for name, spec in SKELETON.items():
            path = os.path.join(asset_dir, spec.asset)
            if not os.path.isfile(path):
                raise FileNotFoundError(f"Asset tidak ditemukan: {path}")
            im = Image.open(path).convert("RGBA")
            if spec.scale != 1:
                im = im.resize((round(im.width*spec.scale), round(im.height*spec.scale)),
                               Image.Resampling.LANCZOS)
            self.art[name] = im
            self.pivots[name] = (spec.pivot[0]*spec.scale, spec.pivot[1]*spec.scale)

    def render(self, angles: Mapping[str, float] | None = None,
               breathing: float = 0.0) -> Image.Image:
        angles = angles or {}
        out = Image.new("RGBA", self.canvas, (0, 0, 0, 0))
        world_pivots: dict[str, tuple[float, float]] = {}
        world_angles: dict[str, float] = {}

        # Resolve the skeleton in parent-first order. This is intentionally
        # separate from draw order: a child may be drawn behind its parent.
        for name, spec in SKELETON.items():
            local_angle = spec.rest_angle + float(angles.get(name, 0.0))
            if spec.parent is None:
                assert spec.root_position is not None
                root_x, root_y = spec.root_position
                own_pivot = self.pivots[name]
                pivot = (root_x + own_pivot[0], root_y + own_pivot[1] + breathing)
                world_angle = local_angle
            else:
                parent_pivot = world_pivots[spec.parent]
                parent_angle = world_angles[spec.parent]
                parent_anchor = spec.parent_anchor
                assert parent_anchor is not None
                parent_scale = SKELETON[spec.parent].scale
                scaled_anchor = (parent_anchor[0]*parent_scale, parent_anchor[1]*parent_scale)
                parent_local_pivot = self.pivots[spec.parent]
                anchor_world = (
                    parent_pivot[0] + scaled_anchor[0] - parent_local_pivot[0],
                    parent_pivot[1] + scaled_anchor[1] - parent_local_pivot[1],
                )
                pivot = _rotate_point(anchor_world, parent_pivot, parent_angle)
                world_angle = parent_angle + local_angle

            world_pivots[name] = pivot
            world_angles[name] = world_angle

        # Draw in z-order after every joint transform has been resolved.
        for name, spec in sorted(SKELETON.items(), key=lambda item: item[1].layer):
            transformed, pos = _transform_image(
                self.art[name], world_pivots[name], self.pivots[name], world_angles[name]
            )
            out.alpha_composite(transformed, pos)
        return out

    @staticmethod
    def diagnostic_poses() -> dict[str, dict[str, float]]:
        return {
            "neutral": {},
            "arms_raise": {"sleeve_L": -55, "sleeve_R": 55},
            "elbows_bend": {"sleeve_L": 12, "forearm_hand_L": -55,
                            "sleeve_R": -12, "forearm_hand_R": 55},
            "head_turn": {"head": 9},
            "knees_bend": {"shin_L": -45, "shin_R": 45},
            "combined": {"head": -5, "sleeve_L": 18, "forearm_hand_L": -38,
                         "sleeve_R": -18, "forearm_hand_R": 38,
                         "thigh_L": -4, "thigh_R": 4,
                         "shin_L": -32, "shin_R": 32},
        }
