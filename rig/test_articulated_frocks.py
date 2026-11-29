"""Validation tests for the hierarchical Frocks rig."""
import unittest

from rig.articulated_frocks import ArticulatedFrocksRig, SKELETON


class ArticulatedFrocksTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rig = ArticulatedFrocksRig()

    def test_all_thirteen_original_parts_load(self):
        self.assertEqual(len(self.rig.art), 13)
        self.assertEqual(set(self.rig.art), set(SKELETON))

    def test_neutral_render_has_visible_character(self):
        image = self.rig.render()
        self.assertEqual(image.size, self.rig.canvas)
        self.assertEqual(image.mode, "RGBA")
        self.assertIsNotNone(image.getbbox())

    def test_all_joint_diagnostics_render(self):
        for pose, angles in self.rig.diagnostic_poses().items():
            with self.subTest(pose=pose):
                image = self.rig.render(angles)
                self.assertEqual(image.size, self.rig.canvas)
                self.assertIsNotNone(image.getbbox())

    def test_knee_anchors_match_asymmetric_thigh_artwork(self):
        self.assertEqual(SKELETON["shin_L"].parent_anchor, (84, 382))
        self.assertEqual(SKELETON["shin_R"].parent_anchor, (131, 382))

    def test_head_sits_slightly_lower_and_shoe_soles_are_levelled(self):
        self.assertEqual(SKELETON["head"].parent_anchor, (262, 16))
        self.assertEqual(SKELETON["shoe_L"].rest_angle, 6.0)
        self.assertEqual(SKELETON["shoe_R"].rest_angle, -6.0)

    def test_shoes_are_shifted_outward_from_center(self):
        self.assertEqual(SKELETON["shoe_L"].pivot, (105, 24))
        self.assertEqual(SKELETON["shoe_R"].pivot, (85, 24))

    def test_child_joints_follow_parent_rotation(self):
        neutral = self.rig.render()
        raised = self.rig.render({"sleeve_L": 35})
        self.assertNotEqual(neutral.tobytes(), raised.tobytes())


if __name__ == "__main__":
    unittest.main()
