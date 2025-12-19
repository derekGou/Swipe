"""
Real-time gesture recognition for ZOOMED MODEL (3 gestures)
Tests: pan, zoom, none
No swipe gestures - use this when zoomed in
"""

import cv2
import mediapipe as mp
import numpy as np
from collections import deque
from tensorflow.keras.models import load_model
import os

from config import (
    GESTURES_ZOOMED as GESTURES, SEQUENCE_LENGTH,
    BEST_MODEL_PATH_ZOOMED as BEST_MODEL_PATH,
    MODEL_PATH_ZOOMED as MODEL_PATH,
    MIN_DETECTION_CONFIDENCE, MIN_TRACKING_CONFIDENCE,
    CONFIDENCE_THRESHOLD, SMOOTHING_WINDOW, GESTURE_COOLDOWN
)
from utils import extract_keypoints_arms_only, draw_landmarks, get_gesture_color

# Initialize MediaPipe
mp_holistic = mp.solutions.holistic


def calculate_motion(sequence):
    """
    Calculate directional motion in a sequence

    Args:
        sequence: List of keypoint arrays

    Returns:
        dict: Motion info with total, horizontal, vertical components
    """
    if len(sequence) < 2:
        return {
            'total': 0.0,
            'horizontal': 0.0,
            'vertical': 0.0,
            'hand_motion': 0.0
        }

    sequence_array = np.array(sequence)

    # Calculate frame-to-frame differences
    diffs = np.diff(sequence_array, axis=0)

    # Hand keypoints are the last 126 values (21 points * 3 coords * 2 hands)
    hand_diffs = diffs[:, -126:]

    # Reshape to separate x, y, z coordinates
    # Shape: (frames, 42 points, 3 coords)
    hand_diffs_reshaped = hand_diffs.reshape(-1, 42, 3)

    # Calculate directional motion
    horizontal_motion = np.sum(np.abs(hand_diffs_reshaped[:, :, 0]))  # X movement
    vertical_motion = np.sum(np.abs(hand_diffs_reshaped[:, :, 1]))    # Y movement
    total_hand_motion = np.sum(np.abs(hand_diffs))

    return {
        'total': total_hand_motion,
        'horizontal': horizontal_motion,
        'vertical': vertical_motion,
        'hand_motion': total_hand_motion
    }


class GestureRecognizer:
    """Class to handle gesture recognition with motion detection"""

    def __init__(self, model, gestures, threshold=CONFIDENCE_THRESHOLD,
                 smoothing_window=SMOOTHING_WINDOW, cooldown=GESTURE_COOLDOWN,
                 motion_threshold=0.5):
        """
        Initialize gesture recognizer

        Args:
            model: Trained Keras model
            gestures: List of gesture names
            threshold: Confidence threshold for detection
            smoothing_window: Number of predictions to smooth over
            cooldown: Number of frames to wait before next detection
            motion_threshold: Minimum motion required to classify (prevents false positives)
        """
        self.model = model
        self.gestures = gestures
        self.threshold = threshold
        self.smoothing_window = smoothing_window
        self.cooldown_frames = cooldown
        self.motion_threshold = motion_threshold

        self.sequence = deque(maxlen=SEQUENCE_LENGTH)
        self.predictions = deque(maxlen=smoothing_window)
        self.last_gesture = None
        self.cooldown_counter = 0

        # Statistics
        self.gesture_counts = {gesture: 0 for gesture in gestures}
        self.total_detections = 0

    def process_frame(self, keypoints):
        """
        Process a frame's keypoints and return detected gesture

        Args:
            keypoints: Extracted keypoints from current frame

        Returns:
            tuple: (gesture_name, confidence, is_new_detection, motion_info)
        """
        # Add keypoints to sequence
        self.sequence.append(keypoints)

        # Decrease cooldown counter
        if self.cooldown_counter > 0:
            self.cooldown_counter -= 1

        # Need full sequence to make prediction
        if len(self.sequence) < SEQUENCE_LENGTH:
            return None, 0.0, False, {'total': 0.0}

        # Calculate motion in sequence
        motion_info = calculate_motion(self.sequence)

        # If there's not enough motion, force "none" prediction
        if motion_info['total'] < self.motion_threshold:
            return 'none', 0.0, False, motion_info

        # Make prediction only if there's motion
        input_data = np.expand_dims(list(self.sequence), axis=0)
        prediction = self.model.predict(input_data, verbose=0)[0]

        predicted_class = np.argmax(prediction)
        confidence = prediction[predicted_class]
        predicted_gesture = self.gestures[predicted_class]

        # Gesture-specific motion validation
        motion_valid = self._validate_gesture_motion(predicted_gesture, motion_info)

        # If motion doesn't match the gesture, force "none"
        if not motion_valid:
            return 'none', 0.0, False, motion_info

        # Add to predictions history
        self.predictions.append(predicted_class)

        # Not enough predictions yet
        if len(self.predictions) < self.smoothing_window:
            return None, 0.0, False, motion_info

        # Get most common prediction (smoothing)
        most_common = max(set(self.predictions), key=list(self.predictions).count)
        gesture_name = self.gestures[most_common]

        # Check if this is a new detection
        is_new_detection = False

        if confidence > self.threshold and self.cooldown_counter == 0:
            # Ignore "none" gesture for detection counting
            if gesture_name != 'none' and gesture_name != self.last_gesture:
                is_new_detection = True
                self.last_gesture = gesture_name
                self.cooldown_counter = self.cooldown_frames
                self.gesture_counts[gesture_name] += 1
                self.total_detections += 1

        return gesture_name, confidence, is_new_detection, motion_info

    def _validate_gesture_motion(self, gesture, motion_info):
        """
        Check if the detected motion matches the predicted gesture

        Args:
            gesture: Predicted gesture name
            motion_info: Dict with horizontal, vertical, total motion

        Returns:
            bool: True if motion matches gesture type
        """
        h_motion = motion_info['horizontal']
        v_motion = motion_info['vertical']

        # Thresholds for directional motion
        MIN_DIRECTIONAL = 0.3  # Minimum motion in expected direction

        # Swipe gestures need horizontal motion
        if gesture in ['swipe_left', 'swipe_right']:
            return h_motion > MIN_DIRECTIONAL

        # Sixseven (up/down) needs vertical motion
        elif gesture == 'sixseven':
            return v_motion > MIN_DIRECTIONAL

        # Zoom and pan need general motion
        elif gesture in ['zoom', 'pan']:
            return (h_motion + v_motion) > MIN_DIRECTIONAL

        # None should have minimal motion (already checked earlier)
        elif gesture == 'none':
            return True

        # Default: allow if there's any motion
        return True

    def reset(self):
        """Reset the recognizer state"""
        self.sequence.clear()
        self.predictions.clear()
        self.last_gesture = None
        self.cooldown_counter = 0


def draw_ui(image, gesture_name, confidence, is_new, recognizer, fps, motion_info):
    """
    Draw UI elements on the image

    Args:
        image: OpenCV image
        gesture_name: Detected gesture name
        confidence: Confidence score
        is_new: Whether this is a new detection
        recognizer: GestureRecognizer instance
        fps: Current FPS
        motion_info: Dict with motion information
    """
    h, w, _ = image.shape

    # Extract motion value (backward compatibility)
    motion = motion_info.get('total', 0.0) if isinstance(motion_info, dict) else motion_info

    # Top panel - Current gesture
    if gesture_name and confidence > recognizer.threshold and motion >= recognizer.motion_threshold:
        color = get_gesture_color(gesture_name)

        # Draw semi-transparent background
        overlay = image.copy()
        cv2.rectangle(overlay, (0, 0), (w, 140), (0, 0, 0), -1)
        image = cv2.addWeighted(overlay, 0.6, image, 0.4, 0)

        # Draw gesture name
        cv2.putText(image, f"Gesture: {gesture_name.upper()}",
                   (20, 50), cv2.FONT_HERSHEY_SIMPLEX,
                   1.3, color, 3)

        # Draw confidence bar
        bar_width = int(300 * confidence)
        cv2.rectangle(image, (20, 70), (320, 95), (100, 100, 100), 2)
        cv2.rectangle(image, (20, 70), (20 + bar_width, 95), color, -1)

        cv2.putText(image, f"{confidence:.2f}",
                   (340, 90), cv2.FONT_HERSHEY_SIMPLEX,
                   0.7, (255, 255, 255), 2)

        # Motion indicator with direction
        h_motion = motion_info.get('horizontal', 0) if isinstance(motion_info, dict) else 0
        v_motion = motion_info.get('vertical', 0) if isinstance(motion_info, dict) else 0
        motion_text = f"Motion: {motion:.2f} (H:{h_motion:.1f} V:{v_motion:.1f})"
        cv2.putText(image, motion_text,
                   (20, 120), cv2.FONT_HERSHEY_SIMPLEX,
                   0.6, (0, 255, 0) if motion >= recognizer.motion_threshold else (0, 0, 255), 2)

        # New detection indicator
        if is_new:
            cv2.circle(image, (w - 50, 50), 25, (0, 255, 0), -1)
            cv2.putText(image, "NEW", (w - 85, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    else:
        # Show "waiting for motion" when still
        overlay = image.copy()
        cv2.rectangle(overlay, (0, 0), (w, 80), (0, 0, 0), -1)
        image = cv2.addWeighted(overlay, 0.4, image, 0.6, 0)

        motion_color = (0, 255, 0) if motion >= recognizer.motion_threshold else (100, 100, 100)

        cv2.putText(image, f"Motion: {motion:.2f} / {recognizer.motion_threshold:.2f}",
                   (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, motion_color, 2)

        if motion < recognizer.motion_threshold:
            cv2.putText(image, "Waiting for gesture... (move your hand)",
                       (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (150, 150, 150), 2)

    # Bottom panel - Statistics and controls
    panel_height = 140
    overlay = image.copy()
    cv2.rectangle(overlay, (0, h - panel_height), (w, h), (0, 0, 0), -1)
    image = cv2.addWeighted(overlay, 0.5, image, 0.5, 0)

    y_offset = h - panel_height + 25

    # FPS
    cv2.putText(image, f"FPS: {fps:.1f}",
               (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX,
               0.6, (255, 255, 255), 2)

    # Total detections
    cv2.putText(image, f"Detections: {recognizer.total_detections}",
               (150, y_offset), cv2.FONT_HERSHEY_SIMPLEX,
               0.6, (255, 255, 255), 2)

    # Thresholds
    cv2.putText(image, f"Conf: {recognizer.threshold:.2f} | Motion: {recognizer.motion_threshold:.2f}",
               (380, y_offset), cv2.FONT_HERSHEY_SIMPLEX,
               0.6, (255, 255, 255), 2)

    y_offset += 30

    # Gesture counts
    gestures_per_row = 3
    x_offset = 20
    col_width = w // gestures_per_row

    for i, gesture in enumerate(recognizer.gestures):
        if gesture == 'none':
            continue

        count = recognizer.gesture_counts[gesture]
        col = i % gestures_per_row
        row = i // gestures_per_row

        x = x_offset + col * col_width
        y = y_offset + row * 30

        color = get_gesture_color(gesture)
        cv2.putText(image, f"{gesture}: {count}",
                   (x, y), cv2.FONT_HERSHEY_SIMPLEX,
                   0.5, color, 2)

    # Controls
    y_offset = h - 25
    cv2.putText(image, "Controls: 'q' Quit | 'r' Reset | '+/-' Conf | 'm/n' Motion | 's' Stats",
               (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX,
               0.5, (200, 200, 200), 1)

    return image


def main():
    """Main real-time recognition loop"""

    print("=" * 70)
    print("REAL-TIME GESTURE RECOGNITION (WITH MOTION DETECTION)")
    print("=" * 70)
    print()

    # Load model
    model_path = BEST_MODEL_PATH if os.path.exists(BEST_MODEL_PATH) else MODEL_PATH

    if not os.path.exists(model_path):
        print(f"✗ Error: Model not found at {model_path}")
        print("\nPlease run 'python train_model.py' first to train a model")
        return

    print(f"Loading model from: {model_path}")

    try:
        model = load_model(model_path)
        print("✓ Model loaded successfully")
    except Exception as e:
        print(f"✗ Error loading model: {e}")
        return

    # Initialize recognizer with motion detection
    # Lower threshold for zoomed model - pan gestures have slower movement than swipes
    recognizer = GestureRecognizer(
        model=model,
        gestures=GESTURES,
        threshold=CONFIDENCE_THRESHOLD,
        smoothing_window=SMOOTHING_WINDOW,
        cooldown=GESTURE_COOLDOWN,
        motion_threshold=0.8  # Lower for pan (was 3.50) - Adjust with 'm' and 'n' keys
    )

    print(f"\nSettings:")
    print(f"  Confidence threshold: {CONFIDENCE_THRESHOLD}")
    print(f"  Motion threshold: {recognizer.motion_threshold} (NEW!)")
    print(f"  Smoothing window: {SMOOTHING_WINDOW}")
    print(f"  Gesture cooldown: {GESTURE_COOLDOWN} frames")

    print("\n" + "=" * 70)
    print("Starting camera...")
    print("=" * 70)
    print("\nControls:")
    print("  q - Quit")
    print("  r - Reset statistics")
    print("  + - Increase confidence threshold")
    print("  - - Decrease confidence threshold")
    print("  m - Increase motion threshold (reduce false positives)")
    print("  n - Decrease motion threshold (more sensitive)")
    print("  s - Print statistics")
    print()

    # Initialize camera
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("✗ Error: Cannot access webcam")
        return

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    # FPS calculation
    fps_counter = deque(maxlen=30)
    import time
    prev_time = time.time()

    with mp_holistic.Holistic(
        min_detection_confidence=MIN_DETECTION_CONFIDENCE,
        min_tracking_confidence=MIN_TRACKING_CONFIDENCE
    ) as holistic:

        print("✓ Camera ready. Starting recognition...")
        print("\nTIP: The system now requires MOTION to detect gestures!")
        print("     Hold your hand still = no detection (prevents false positives)")
        print("     Move your hand = gesture detection activated\n")

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                print("✗ Error: Cannot read from webcam")
                break

            # Calculate FPS
            current_time = time.time()
            fps = 1.0 / (current_time - prev_time) if (current_time - prev_time) > 0 else 0
            prev_time = current_time
            fps_counter.append(fps)
            avg_fps = np.mean(fps_counter)

            # Flip frame horizontally for mirror effect
            frame = cv2.flip(frame, 1)

            # Process with MediaPipe
            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image.flags.writeable = False
            results = holistic.process(image)
            image.flags.writeable = True
            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

            # Draw landmarks
            image = draw_landmarks(image, results)

            # Extract keypoints
            keypoints = extract_keypoints_arms_only(results)

            # Recognize gesture (with motion detection)
            gesture_name, confidence, is_new, motion_info = recognizer.process_frame(keypoints)

            # Print new detections
            if is_new and gesture_name:
                motion_val = motion_info.get('total', 0.0) if isinstance(motion_info, dict) else motion_info
                h_motion = motion_info.get('horizontal', 0.0) if isinstance(motion_info, dict) else 0
                v_motion = motion_info.get('vertical', 0.0) if isinstance(motion_info, dict) else 0
                print(f"✓ Detected: {gesture_name.upper()} (confidence: {confidence:.3f}, motion: {motion_val:.3f}, H:{h_motion:.2f}, V:{v_motion:.2f})")

            # Draw UI
            image = draw_ui(image, gesture_name, confidence, is_new, recognizer, avg_fps, motion_info)

            # Show frame
            cv2.imshow('Gesture Recognition (Motion-Based)', image)

            # Handle key press
            key = cv2.waitKey(1) & 0xFF

            if key == ord('q'):
                print("\nQuitting...")
                break

            elif key == ord('r'):
                print("\nResetting statistics...")
                recognizer.gesture_counts = {gesture: 0 for gesture in GESTURES}
                recognizer.total_detections = 0

            elif key == ord('+') or key == ord('='):
                recognizer.threshold = min(recognizer.threshold + 0.05, 1.0)
                print(f"\nConfidence threshold increased to {recognizer.threshold:.2f}")

            elif key == ord('-') or key == ord('_'):
                recognizer.threshold = max(recognizer.threshold - 0.05, 0.0)
                print(f"\nConfidence threshold decreased to {recognizer.threshold:.2f}")

            elif key == ord('m'):
                recognizer.motion_threshold = min(recognizer.motion_threshold + 0.1, 5.0)
                print(f"\nMotion threshold increased to {recognizer.motion_threshold:.2f} (less sensitive)")

            elif key == ord('n'):
                recognizer.motion_threshold = max(recognizer.motion_threshold - 0.1, 0.0)
                print(f"\nMotion threshold decreased to {recognizer.motion_threshold:.2f} (more sensitive)")

            elif key == ord('s'):
                print("\n" + "=" * 50)
                print("STATISTICS")
                print("=" * 50)
                print(f"Total detections: {recognizer.total_detections}")
                print(f"Average FPS: {avg_fps:.1f}")
                print(f"Confidence threshold: {recognizer.threshold:.2f}")
                print(f"Motion threshold: {recognizer.motion_threshold:.2f}")
                print("\nGesture counts:")
                for gesture, count in recognizer.gesture_counts.items():
                    if gesture != 'none':
                        print(f"  {gesture:15s}: {count}")
                print("=" * 50 + "\n")

    cap.release()
    cv2.destroyAllWindows()

    # Final statistics
    print("\n" + "=" * 70)
    print("SESSION SUMMARY")
    print("=" * 70)
    print(f"Total gestures detected: {recognizer.total_detections}")
    print("\nBreakdown by gesture:")
    for gesture, count in recognizer.gesture_counts.items():
        if gesture != 'none' and count > 0:
            percentage = (count / recognizer.total_detections * 100) if recognizer.total_detections > 0 else 0
            print(f"  {gesture:15s}: {count:3d} ({percentage:5.1f}%)")
    print("=" * 70)


if __name__ == "__main__":
    main()
