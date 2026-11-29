"""Smoke tests for Frocks rig rendering and joint pose presets."""
import unittest

from rig.frocks_rig import FrocksRig


class FrocksRigTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rig = FrocksRig()

    def test_all_thirteen_parts_are_loaded(self):
        self.assertEqual(len(self.rig.parts), 13)

    def test_neutral_pose_has_expected_canvas(self):
        image = self.rig.render()
        self.assertEqual(image.size, self.rig.canvas)
        self.assertEqual(image.mode, "RGBA")
        self.assertIsNotNone(image.getbbox())

    def test_all_validation_poses_render(self):
        for name, angles in self.rig.validation_poses().items():
            with self.subTest(pose=name):
                image = self.rig.render(angles)
                self.assertEqual(image.size, self.rig.canvas)
                self.assertIsNotNone(image.getbbox())


if __name__ == "__main__":
    unittest.main()
