"""Compatibility import for the hierarchical Frocks rig.

Use ArticulatedFrocksRig for new work. FrocksRig remains as an alias so
older Frender scripts that import this name use the repaired hierarchy.
"""
from rig.articulated_frocks import ArticulatedFrocksRig


class FrocksRig(ArticulatedFrocksRig):
    @staticmethod
    def validation_poses():
        return ArticulatedFrocksRig.diagnostic_poses()
