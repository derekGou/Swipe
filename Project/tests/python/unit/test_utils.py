"""
Unit tests for model/utils.py
Tests keypoint extraction and landmark processing utilities
"""

import pytest
import numpy as np
from unittest.mock import MagicMock
import sys
import os

# Add model directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../../model'))

from utils import extract_keypoints_arms_only
from config import ARM_POSE_INDICES


class TestExtractKeypointsArmsOnly:
    """Test keypoint extraction from MediaPipe results"""

    def test_complete_landmarks_returns_144_features(self):
        """Should extract exactly 144 features from complete landmarks"""
        # ARRANGE: Mock MediaPipe results
        mock_results = MagicMock()

        # Mock pose landmarks (33 points)
        mock_results.pose_landmarks.landmark = [
            MagicMock(x=i*0.01, y=i*0.01, visibility=0.9)
            for i in range(33)
        ]

        # Mock hand landmarks (21 points each)
        mock_results.left_hand_landmarks.landmark = [
            MagicMock(x=i*0.02, y=i*0.02, z=i*0.02)
            for i in range(21)
        ]
        mock_results.right_hand_landmarks.landmark = [
            MagicMock(x=i*0.03, y=i*0.03, z=i*0.03)
            for i in range(21)
        ]

        # ACT: Extract keypoints
        keypoints = extract_keypoints_arms_only(mock_results)

        # ASSERT: Should have 144 features
        assert len(keypoints) == 144
        assert isinstance(keypoints, np.ndarray)

    def test_missing_pose_fills_zeros(self):
        """Should fill zeros when pose landmarks are missing"""
        mock_results = MagicMock()
        mock_results.pose_landmarks = None
        mock_results.left_hand_landmarks.landmark = [
            MagicMock(x=0.5, y=0.5, z=0.5) for _ in range(21)
        ]
        mock_results.right_hand_landmarks.landmark = [
            MagicMock(x=0.5, y=0.5, z=0.5) for _ in range(21)
        ]

        keypoints = extract_keypoints_arms_only(mock_results)

        # First 18 values (6 arm points * 3) should be zeros
        assert np.all(keypoints[:18] == 0)
        assert len(keypoints) == 144

    def test_missing_left_hand_fills_zeros(self):
        """Should fill zeros when left hand landmarks are missing"""
        mock_results = MagicMock()
        mock_results.pose_landmarks.landmark = [
            MagicMock(x=0.5, y=0.5, visibility=0.9) for _ in range(33)
        ]
        mock_results.left_hand_landmarks = None
        mock_results.right_hand_landmarks.landmark = [
            MagicMock(x=0.5, y=0.5, z=0.5) for _ in range(21)
        ]

        keypoints = extract_keypoints_arms_only(mock_results)

        # Left hand keypoints (indices 18-80) should be zeros
        assert np.all(keypoints[18:81] == 0)

    def test_missing_right_hand_fills_zeros(self):
        """Should fill zeros when right hand landmarks are missing"""
        mock_results = MagicMock()
        mock_results.pose_landmarks.landmark = [
            MagicMock(x=0.5, y=0.5, visibility=0.9) for _ in range(33)
        ]
        mock_results.left_hand_landmarks.landmark = [
            MagicMock(x=0.5, y=0.5, z=0.5) for _ in range(21)
        ]
        mock_results.right_hand_landmarks = None

        keypoints = extract_keypoints_arms_only(mock_results)

        # Right hand keypoints (indices 81-143) should be zeros
        assert np.all(keypoints[81:144] == 0)

    def test_uses_visibility_for_pose_not_z(self):
        """Should use visibility field for pose landmarks, not z coordinate"""
        mock_results = MagicMock()

        # Create pose landmarks where z is different from visibility
        mock_results.pose_landmarks.landmark = [
            MagicMock(x=0.1, y=0.2, z=999.0, visibility=0.85)
            if i in ARM_POSE_INDICES else
            MagicMock(x=0, y=0, z=0, visibility=0)
            for i in range(33)
        ]
        mock_results.left_hand_landmarks = None
        mock_results.right_hand_landmarks = None

        keypoints = extract_keypoints_arms_only(mock_results)

        # Check that visibility (0.85) is used, not z (999)
        # Every third value in first 18 should be visibility values
        visibility_values = keypoints[2:18:3]
        assert np.all(visibility_values == 0.85)

    def test_correct_arm_pose_indices_used(self):
        """Should only extract ARM_POSE_INDICES from pose landmarks"""
        mock_results = MagicMock()

        # Create landmarks with distinguishable values
        mock_results.pose_landmarks.landmark = [
            MagicMock(x=float(i), y=float(i), z=float(i), visibility=float(i))
            for i in range(33)
        ]
        mock_results.left_hand_landmarks = None
        mock_results.right_hand_landmarks = None

        keypoints = extract_keypoints_arms_only(mock_results)

        # Check that ARM_POSE_INDICES are correctly used
        # ARM_POSE_INDICES = [11, 12, 13, 14, 15, 16]
        # First pose point should be index 11
        assert keypoints[0] == 11.0  # x value
        assert keypoints[1] == 11.0  # y value
        assert keypoints[2] == 11.0  # visibility value

    def test_hand_keypoints_use_xyz(self):
        """Should use x, y, z for hand landmarks (not visibility)"""
        mock_results = MagicMock()
        mock_results.pose_landmarks = None

        # Create hand with specific x, y, z values
        mock_results.left_hand_landmarks.landmark = [
            MagicMock(x=0.1, y=0.2, z=0.3)
        ] + [MagicMock(x=0, y=0, z=0) for _ in range(20)]
        mock_results.right_hand_landmarks = None

        keypoints = extract_keypoints_arms_only(mock_results)

        # Check first left hand point (starts at index 18)
        assert keypoints[18] == 0.1  # x
        assert keypoints[19] == 0.2  # y
        assert keypoints[20] == 0.3  # z (not visibility!)

    def test_keypoints_flattened_correctly(self):
        """Should flatten landmarks in correct order"""
        mock_results = MagicMock()

        # Simple pose landmarks
        mock_results.pose_landmarks.landmark = [
            MagicMock(x=1.0, y=2.0, visibility=3.0)
            if i == 11 else MagicMock(x=0, y=0, visibility=0)
            for i in range(33)
        ]
        mock_results.left_hand_landmarks = None
        mock_results.right_hand_landmarks = None

        keypoints = extract_keypoints_arms_only(mock_results)

        # First landmark (index 11) should produce: [1.0, 2.0, 3.0]
        assert keypoints[0] == 1.0
        assert keypoints[1] == 2.0
        assert keypoints[2] == 3.0

    def test_all_missing_landmarks_returns_all_zeros(self):
        """Should return all zeros when all landmarks are missing"""
        mock_results = MagicMock()
        mock_results.pose_landmarks = None
        mock_results.left_hand_landmarks = None
        mock_results.right_hand_landmarks = None

        keypoints = extract_keypoints_arms_only(mock_results)

        assert len(keypoints) == 144
        assert np.all(keypoints == 0)

    def test_keypoint_data_type_is_float(self):
        """Should return numpy array of floats"""
        mock_results = MagicMock()
        mock_results.pose_landmarks.landmark = [
            MagicMock(x=0.5, y=0.5, visibility=0.5) for _ in range(33)
        ]
        mock_results.left_hand_landmarks = None
        mock_results.right_hand_landmarks = None

        keypoints = extract_keypoints_arms_only(mock_results)

        assert keypoints.dtype in [np.float32, np.float64, float]


# Test configuration consistency
class TestConfiguration:
    """Test that configuration values are consistent"""

    def test_arm_pose_indices_length(self):
        """ARM_POSE_INDICES should have 6 elements"""
        assert len(ARM_POSE_INDICES) == 6

    def test_arm_pose_indices_values(self):
        """ARM_POSE_INDICES should be shoulders, elbows, wrists"""
        # Indices 11-16 correspond to shoulders (11, 12), elbows (13, 14), wrists (15, 16)
        assert ARM_POSE_INDICES == [11, 12, 13, 14, 15, 16]


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
