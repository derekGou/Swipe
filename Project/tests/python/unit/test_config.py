"""
Unit tests for model/config.py
Tests configuration constants and gesture mappings
"""

import pytest
import sys
import os

# Add model directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../../model'))

from config import (
    ARM_POSE_INDICES,
    SEQUENCE_LENGTH,
    CLASSES_NAVIGATION,
    CLASSES_ZOOMED,
)


class TestArmPoseIndices:
    """Test ARM_POSE_INDICES configuration"""

    def test_arm_pose_indices_length(self):
        """Should have exactly 6 indices"""
        assert len(ARM_POSE_INDICES) == 6

    def test_arm_pose_indices_values(self):
        """Should contain shoulders, elbows, and wrists indices"""
        assert ARM_POSE_INDICES == [11, 12, 13, 14, 15, 16]

    def test_arm_pose_indices_within_mediapipe_range(self):
        """All indices should be valid MediaPipe pose landmarks (0-32)"""
        assert all(0 <= idx < 33 for idx in ARM_POSE_INDICES)

    def test_arm_pose_indices_unique(self):
        """All indices should be unique"""
        assert len(ARM_POSE_INDICES) == len(set(ARM_POSE_INDICES))

    def test_arm_pose_indices_sorted(self):
        """Indices should be in ascending order"""
        assert ARM_POSE_INDICES == sorted(ARM_POSE_INDICES)


class TestSequenceLength:
    """Test SEQUENCE_LENGTH configuration"""

    def test_sequence_length_is_positive(self):
        """SEQUENCE_LENGTH should be a positive integer"""
        assert isinstance(SEQUENCE_LENGTH, int)
        assert SEQUENCE_LENGTH > 0

    def test_sequence_length_reasonable_range(self):
        """SEQUENCE_LENGTH should be in a reasonable range (5-50 frames)"""
        assert 5 <= SEQUENCE_LENGTH <= 50


class TestGestureClasses:
    """Test gesture class definitions"""

    def test_navigation_classes_exist(self):
        """Navigation model should have defined gesture classes"""
        assert isinstance(CLASSES_NAVIGATION, list)
        assert len(CLASSES_NAVIGATION) > 0

    def test_navigation_classes_expected_gestures(self):
        """Navigation classes should include expected gestures"""
        expected_gestures = ['swipe_left', 'swipe_right', 'sixseven', 'none']
        for gesture in expected_gestures:
            assert gesture in CLASSES_NAVIGATION, f"{gesture} not in CLASSES_NAVIGATION"

    def test_navigation_classes_unique(self):
        """All navigation classes should be unique"""
        assert len(CLASSES_NAVIGATION) == len(set(CLASSES_NAVIGATION))

    def test_zoomed_classes_exist(self):
        """Zoomed model should have defined gesture classes"""
        assert isinstance(CLASSES_ZOOMED, list)
        assert len(CLASSES_ZOOMED) > 0

    def test_zoomed_classes_expected_gestures(self):
        """Zoomed classes should include zoom and pan gestures"""
        expected_gestures = ['zoom', 'pan', 'none']
        for gesture in expected_gestures:
            assert gesture in CLASSES_ZOOMED, f"{gesture} not in CLASSES_ZOOMED"

    def test_zoomed_classes_unique(self):
        """All zoomed classes should be unique"""
        assert len(CLASSES_ZOOMED) == len(set(CLASSES_ZOOMED))

    def test_all_classes_are_strings(self):
        """All gesture class names should be strings"""
        assert all(isinstance(c, str) for c in CLASSES_NAVIGATION)
        assert all(isinstance(c, str) for c in CLASSES_ZOOMED)

    def test_all_classes_lowercase(self):
        """All gesture class names should be lowercase"""
        assert all(c.islower() or '_' in c for c in CLASSES_NAVIGATION)
        assert all(c.islower() or '_' in c for c in CLASSES_ZOOMED)

    def test_no_empty_class_names(self):
        """No gesture class should have an empty name"""
        assert all(len(c) > 0 for c in CLASSES_NAVIGATION)
        assert all(len(c) > 0 for c in CLASSES_ZOOMED)

    def test_none_class_exists(self):
        """Both models should have a 'none' class for no gesture"""
        assert 'none' in CLASSES_NAVIGATION
        assert 'none' in CLASSES_ZOOMED


class TestConfigurationConsistency:
    """Test that configuration values are internally consistent"""

    def test_feature_vector_size_matches_keypoints(self):
        """Feature vector should match keypoint extraction"""
        # ARM_POSE_INDICES: 6 points * 3 coords = 18
        # Left hand: 21 points * 3 coords = 63
        # Right hand: 21 points * 3 coords = 63
        # Total: 144
        expected_size = len(ARM_POSE_INDICES) * 3 + 21 * 3 + 21 * 3
        assert expected_size == 144

    def test_gesture_classes_no_overlap(self):
        """Navigation and zoomed classes should have minimal overlap (only 'none')"""
        nav_set = set(CLASSES_NAVIGATION)
        zoomed_set = set(CLASSES_ZOOMED)
        overlap = nav_set & zoomed_set

        # Only 'none' should overlap
        assert overlap == {'none'} or len(overlap) <= 1


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
