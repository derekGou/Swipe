"""
Integration tests for the complete gesture recognition pipeline
Tests the full workflow from keypoint extraction to gesture prediction
"""

import pytest
import numpy as np
from unittest.mock import MagicMock, patch
import sys
import os

# Add model directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../../model'))

from utils import extract_keypoints_arms_only
from config import ARM_POSE_INDICES, SEQUENCE_LENGTH


class TestGestureRecognitionPipeline:
    """Test the complete gesture recognition pipeline"""

    def test_keypoint_extraction_to_sequence_building(self):
        """Test extracting keypoints and building a sequence for model input"""
        # ARRANGE: Create mock MediaPipe results for multiple frames
        frames = []
        for i in range(SEQUENCE_LENGTH):
            mock_results = MagicMock()
            mock_results.pose_landmarks.landmark = [
                MagicMock(x=i*0.01, y=i*0.01, visibility=0.9)
                for _ in range(33)
            ]
            mock_results.left_hand_landmarks.landmark = [
                MagicMock(x=i*0.02, y=i*0.02, z=i*0.02)
                for _ in range(21)
            ]
            mock_results.right_hand_landmarks.landmark = [
                MagicMock(x=i*0.03, y=i*0.03, z=i*0.03)
                for _ in range(21)
            ]
            frames.append(mock_results)

        # ACT: Extract keypoints from all frames
        sequence = []
        for frame in frames:
            keypoints = extract_keypoints_arms_only(frame)
            sequence.append(keypoints)

        # ASSERT: Sequence should be ready for model input
        assert len(sequence) == SEQUENCE_LENGTH
        assert all(len(kp) == 144 for kp in sequence)
        assert all(isinstance(kp, np.ndarray) for kp in sequence)

        # Convert to numpy array (model input format)
        sequence_array = np.array(sequence)
        assert sequence_array.shape == (SEQUENCE_LENGTH, 144)

    def test_partial_landmarks_in_sequence(self):
        """Test handling frames with missing landmarks in a sequence"""
        # ARRANGE: Create sequence with some frames missing hand data
        frames = []
        for i in range(SEQUENCE_LENGTH):
            mock_results = MagicMock()
            mock_results.pose_landmarks.landmark = [
                MagicMock(x=0.5, y=0.5, visibility=0.9)
                for _ in range(33)
            ]

            # Some frames have hands, some don't
            if i % 2 == 0:
                mock_results.left_hand_landmarks.landmark = [
                    MagicMock(x=0.5, y=0.5, z=0.5) for _ in range(21)
                ]
                mock_results.right_hand_landmarks.landmark = [
                    MagicMock(x=0.5, y=0.5, z=0.5) for _ in range(21)
                ]
            else:
                mock_results.left_hand_landmarks = None
                mock_results.right_hand_landmarks = None

            frames.append(mock_results)

        # ACT: Extract keypoints
        sequence = [extract_keypoints_arms_only(frame) for frame in frames]

        # ASSERT: All frames should produce valid keypoints (with zeros for missing)
        assert len(sequence) == SEQUENCE_LENGTH
        for i, kp in enumerate(sequence):
            assert len(kp) == 144
            if i % 2 != 0:  # Frames without hands should have zeros
                assert np.all(kp[18:] == 0)  # Hand keypoints are zeros

    def test_sequence_normalization_pipeline(self):
        """Test that sequences maintain consistent shape for model input"""
        # ARRANGE: Create varied input scenarios
        scenarios = [
            # Complete landmarks
            {'pose': True, 'left_hand': True, 'right_hand': True},
            # Only pose
            {'pose': True, 'left_hand': False, 'right_hand': False},
            # Only hands
            {'pose': False, 'left_hand': True, 'right_hand': True},
            # Mixed
            {'pose': True, 'left_hand': True, 'right_hand': False},
        ]

        all_sequences = []

        for scenario in scenarios:
            sequence = []
            for _ in range(SEQUENCE_LENGTH):
                mock_results = MagicMock()

                # Add pose if requested
                if scenario['pose']:
                    mock_results.pose_landmarks.landmark = [
                        MagicMock(x=0.5, y=0.5, visibility=0.9)
                        for _ in range(33)
                    ]
                else:
                    mock_results.pose_landmarks = None

                # Add left hand if requested
                if scenario['left_hand']:
                    mock_results.left_hand_landmarks.landmark = [
                        MagicMock(x=0.5, y=0.5, z=0.5) for _ in range(21)
                    ]
                else:
                    mock_results.left_hand_landmarks = None

                # Add right hand if requested
                if scenario['right_hand']:
                    mock_results.right_hand_landmarks.landmark = [
                        MagicMock(x=0.5, y=0.5, z=0.5) for _ in range(21)
                    ]
                else:
                    mock_results.right_hand_landmarks = None

                keypoints = extract_keypoints_arms_only(mock_results)
                sequence.append(keypoints)

            all_sequences.append(np.array(sequence))

        # ASSERT: All sequences should have same shape regardless of input
        shapes = [seq.shape for seq in all_sequences]
        assert all(shape == (SEQUENCE_LENGTH, 144) for shape in shapes)

    def test_motion_detection_in_sequence(self):
        """Test detecting motion across a sequence of frames"""
        # ARRANGE: Create sequence with clear hand movement
        sequence = []
        for i in range(SEQUENCE_LENGTH):
            mock_results = MagicMock()
            mock_results.pose_landmarks.landmark = [
                MagicMock(x=0.5, y=0.5, visibility=0.9)
                for _ in range(33)
            ]

            # Hands moving horizontally
            x_position = i * 0.05  # Move from 0 to 0.7
            mock_results.left_hand_landmarks.landmark = [
                MagicMock(x=x_position, y=0.5, z=0.5)
                for _ in range(21)
            ]
            mock_results.right_hand_landmarks.landmark = [
                MagicMock(x=x_position + 0.2, y=0.5, z=0.5)
                for _ in range(21)
            ]

            keypoints = extract_keypoints_arms_only(mock_results)
            sequence.append(keypoints)

        sequence_array = np.array(sequence)

        # ACT: Calculate motion (simple frame-to-frame difference)
        motion = np.abs(np.diff(sequence_array, axis=0)).sum()

        # ASSERT: Should detect significant motion
        assert motion > 0
        # With 15 frames, moving 0.05 per frame, 42 hand points (21*2), 3 coords
        # Expected minimum motion
        assert motion > 10.0

    def test_static_pose_sequence(self):
        """Test sequence with no movement (should produce low motion)"""
        # ARRANGE: Create static sequence
        sequence = []
        for _ in range(SEQUENCE_LENGTH):
            mock_results = MagicMock()
            mock_results.pose_landmarks.landmark = [
                MagicMock(x=0.5, y=0.5, visibility=0.9)
                for _ in range(33)
            ]
            mock_results.left_hand_landmarks.landmark = [
                MagicMock(x=0.3, y=0.4, z=0.5)
                for _ in range(21)
            ]
            mock_results.right_hand_landmarks.landmark = [
                MagicMock(x=0.6, y=0.4, z=0.5)
                for _ in range(21)
            ]

            keypoints = extract_keypoints_arms_only(mock_results)
            sequence.append(keypoints)

        sequence_array = np.array(sequence)

        # ACT: Calculate motion
        motion = np.abs(np.diff(sequence_array, axis=0)).sum()

        # ASSERT: Motion should be zero or very close to zero
        assert motion < 0.001

    def test_real_world_gesture_simulation(self):
        """Simulate a real swipe gesture and verify sequence characteristics"""
        # ARRANGE: Simulate right swipe gesture
        sequence = []
        for i in range(SEQUENCE_LENGTH):
            mock_results = MagicMock()

            # Static pose
            mock_results.pose_landmarks.landmark = [
                MagicMock(x=0.5, y=0.5, visibility=0.9)
                for _ in range(33)
            ]

            # Hand moves from left (0.2) to right (0.8)
            progress = i / SEQUENCE_LENGTH
            x_pos = 0.2 + (0.6 * progress)

            mock_results.left_hand_landmarks.landmark = [
                MagicMock(x=x_pos, y=0.5, z=0.5)
                for _ in range(21)
            ]
            mock_results.right_hand_landmarks.landmark = [
                MagicMock(x=x_pos + 0.1, y=0.5, z=0.5)
                for _ in range(21)
            ]

            keypoints = extract_keypoints_arms_only(mock_results)
            sequence.append(keypoints)

        sequence_array = np.array(sequence)

        # ACT: Analyze sequence characteristics
        horizontal_motion = np.abs(np.diff(sequence_array[:, 18::3], axis=0)).sum()  # X coords
        vertical_motion = np.abs(np.diff(sequence_array[:, 19::3], axis=0)).sum()    # Y coords

        # ASSERT: Should have more horizontal than vertical motion
        assert horizontal_motion > vertical_motion
        assert horizontal_motion > 5.0  # Significant horizontal movement


class TestConfigurationIntegration:
    """Test that configuration values work correctly with the pipeline"""

    def test_sequence_length_consistency(self):
        """Test that SEQUENCE_LENGTH is used consistently"""
        from config import SEQUENCE_LENGTH

        assert SEQUENCE_LENGTH > 0
        assert isinstance(SEQUENCE_LENGTH, int)
        # Typical values are 10-30 frames
        assert 5 <= SEQUENCE_LENGTH <= 50

    def test_arm_pose_indices_valid(self):
        """Test that ARM_POSE_INDICES are valid MediaPipe pose indices"""
        from config import ARM_POSE_INDICES

        # Should be indices 11-16 (shoulders, elbows, wrists)
        assert len(ARM_POSE_INDICES) == 6
        assert all(0 <= idx < 33 for idx in ARM_POSE_INDICES)
        assert ARM_POSE_INDICES == [11, 12, 13, 14, 15, 16]


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
