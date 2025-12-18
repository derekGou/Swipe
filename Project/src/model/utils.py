"""
Utility functions for gesture recognition system
"""

import numpy as np
import cv2
import mediapipe as mp
from config import ARM_POSE_INDICES

# Initialize MediaPipe
mp_holistic = mp.solutions.holistic
mp_drawing = mp.solutions.drawing_utils


def extract_keypoints_arms_only(results):
    """
    Extract only hand and arm-relevant landmarks (hands + arms/shoulders)

    Args:
        results: MediaPipe Holistic results object

    Returns:
        numpy array of shape (144,) containing:
        - 6 pose landmarks (arms & shoulders) × 3 = 18 values
        - 21 left hand landmarks × 3 = 63 values
        - 21 right hand landmarks × 3 = 63 values
        Total: 144 values
    """
    # Get relevant pose landmarks (arms & shoulders)
    if results.pose_landmarks:
        pose = np.array([
            [results.pose_landmarks.landmark[i].x,
             results.pose_landmarks.landmark[i].y,
             results.pose_landmarks.landmark[i].visibility]
            for i in ARM_POSE_INDICES
        ]).flatten()
    else:
        pose = np.zeros(len(ARM_POSE_INDICES) * 3)

    # Left hand: 21 landmarks
    if results.left_hand_landmarks:
        left_hand = np.array([
            [lm.x, lm.y, lm.z]
            for lm in results.left_hand_landmarks.landmark
        ]).flatten()
    else:
        left_hand = np.zeros(21 * 3)

    # Right hand: 21 landmarks
    if results.right_hand_landmarks:
        right_hand = np.array([
            [lm.x, lm.y, lm.z]
            for lm in results.right_hand_landmarks.landmark
        ]).flatten()
    else:
        right_hand = np.zeros(21 * 3)

    return np.concatenate([pose, left_hand, right_hand])


def draw_landmarks(image, results):
    """
    Draw pose and hand landmarks on the image

    Args:
        image: OpenCV image (BGR format)
        results: MediaPipe Holistic results object

    Returns:
        Image with landmarks drawn
    """
    # Draw pose landmarks (only arms and shoulders)
    if results.pose_landmarks:
        # Draw custom connections for arms only
        connections = [
            (11, 13), (13, 15),  # Left arm
            (12, 14), (14, 16),  # Right arm
            (11, 12)              # Shoulders
        ]

        for connection in connections:
            start_idx, end_idx = connection
            start = results.pose_landmarks.landmark[start_idx]
            end = results.pose_landmarks.landmark[end_idx]

            h, w, _ = image.shape
            start_point = (int(start.x * w), int(start.y * h))
            end_point = (int(end.x * w), int(end.y * h))

            cv2.line(image, start_point, end_point, (0, 255, 0), 2)

        # Draw landmarks
        for idx in ARM_POSE_INDICES:
            landmark = results.pose_landmarks.landmark[idx]
            h, w, _ = image.shape
            cx, cy = int(landmark.x * w), int(landmark.y * h)
            cv2.circle(image, (cx, cy), 5, (0, 0, 255), -1)

    # Draw left hand landmarks
    if results.left_hand_landmarks:
        mp_drawing.draw_landmarks(
            image,
            results.left_hand_landmarks,
            mp_holistic.HAND_CONNECTIONS,
            mp_drawing.DrawingSpec(color=(121, 22, 76), thickness=2, circle_radius=2),
            mp_drawing.DrawingSpec(color=(121, 44, 250), thickness=2, circle_radius=1)
        )

    # Draw right hand landmarks
    if results.right_hand_landmarks:
        mp_drawing.draw_landmarks(
            image,
            results.right_hand_landmarks,
            mp_holistic.HAND_CONNECTIONS,
            mp_drawing.DrawingSpec(color=(245, 117, 66), thickness=2, circle_radius=2),
            mp_drawing.DrawingSpec(color=(245, 66, 230), thickness=2, circle_radius=1)
        )

    return image


def draw_text_with_background(image, text, position, font_scale=1.0,
                               font_thickness=2, text_color=(255, 255, 255),
                               bg_color=(0, 0, 0), padding=10):
    """
    Draw text with a background rectangle for better visibility

    Args:
        image: OpenCV image
        text: Text to draw
        position: (x, y) position for text
        font_scale: Font scale
        font_thickness: Font thickness
        text_color: RGB color for text
        bg_color: RGB color for background
        padding: Padding around text
    """
    font = cv2.FONT_HERSHEY_SIMPLEX

    # Get text size
    (text_width, text_height), baseline = cv2.getTextSize(
        text, font, font_scale, font_thickness
    )

    # Draw background rectangle
    x, y = position
    cv2.rectangle(
        image,
        (x - padding, y - text_height - padding),
        (x + text_width + padding, y + baseline + padding),
        bg_color,
        -1
    )

    # Draw text
    cv2.putText(
        image, text, position, font, font_scale,
        text_color, font_thickness, cv2.LINE_AA
    )


def create_label_map(gestures):
    """
    Create a mapping from gesture names to integer labels

    Args:
        gestures: List of gesture names

    Returns:
        Dictionary mapping gesture names to integer labels
    """
    return {label: num for num, label in enumerate(gestures)}


def get_gesture_color(gesture_name):
    """
    Get a color associated with each gesture for visualization

    Args:
        gesture_name: Name of the gesture

    Returns:
        RGB color tuple
    """
    colors = {
        'swipe_left': (0, 255, 255),    # Yellow
        'swipe_right': (255, 0, 255),   # Magenta
        'zoom': (0, 255, 0),            # Green
        'pan': (255, 165, 0),           # Orange
        'sixseven': (255, 0, 0),        # Blue
        'none': (128, 128, 128)         # Gray
    }
    return colors.get(gesture_name, (255, 255, 255))
