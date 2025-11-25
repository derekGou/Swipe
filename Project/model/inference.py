"""
REAL-TIME GESTURE RECOGNITION INFERENCE
========================================
This script performs live gesture recognition using a trained LSTM model.

HOW IT WORKS:
1. Captures video from webcam
2. Continuously collects 30-frame sequences
3. Feeds sequences to trained LSTM model
4. Displays predicted gesture in real-time

KEY CONCEPT - SLIDING WINDOW:
Instead of waiting to collect full 30 frames, we use a "sliding window":
- Frame 1-30: First prediction
- Frame 2-31: Second prediction (shifted by 1)
- Frame 3-32: Third prediction (shifted by 1)
This provides continuous, real-time predictions.

USAGE:
    python inference.py

Press 'q' or ESC to quit.
"""

import cv2
import mediapipe as mp
import numpy as np
import os
from tensorflow.keras.models import load_model
from collections import deque
import time

# ============================================
# CONFIGURATION
# ============================================
mp_holistic = mp.solutions.holistic
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles

# Get the directory where this script is located
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(SCRIPT_DIR, "gesture_lstm_model.keras")
LABEL_ENCODER_PATH = os.path.join(SCRIPT_DIR, "label_encoder.npy")
SEQUENCE_LENGTH = 30
CONFIDENCE_THRESHOLD = 0.7  # Minimum confidence to display gesture

# ============================================
# HELPER FUNCTIONS
# ============================================

def extract_landmarks(results):
    """
    Extract landmark coordinates from MediaPipe results.
    Same function as in data collection - must be identical!
    """
    lh = []
    rh = []
    pose = []

    # Left hand landmarks
    if results.left_hand_landmarks:
        lh = [[lm.x, lm.y, lm.z, lm.visibility] for lm in results.left_hand_landmarks.landmark]
    lh += [[0.0, 0.0, 0.0, 0.0]] * (21 - len(lh))

    # Right hand landmarks
    if results.right_hand_landmarks:
        rh = [[lm.x, lm.y, lm.z, lm.visibility] for lm in results.right_hand_landmarks.landmark]
    rh += [[0.0, 0.0, 0.0, 0.0]] * (21 - len(rh))

    # Pose landmarks
    if results.pose_landmarks:
        pose = [[lm.x, lm.y, lm.z, lm.visibility] for lm in results.pose_landmarks.landmark]
    pose += [[0.0, 0.0, 0.0, 0.0]] * (33 - len(pose))

    # Flatten into single vector
    landmarks = np.array(lh + rh + pose).flatten()
    return landmarks

def draw_landmarks(frame, results):
    """Draw MediaPipe landmarks on frame."""
    # Draw pose
    if results.pose_landmarks:
        mp_drawing.draw_landmarks(
            frame,
            results.pose_landmarks,
            mp_holistic.POSE_CONNECTIONS,
            landmark_drawing_spec=mp_drawing_styles.get_default_pose_landmarks_style()
        )

    # Draw hands
    if results.left_hand_landmarks:
        mp_drawing.draw_landmarks(
            frame,
            results.left_hand_landmarks,
            mp_holistic.HAND_CONNECTIONS,
            mp_drawing_styles.get_default_hand_landmarks_style(),
            mp_drawing_styles.get_default_hand_connections_style()
        )

    if results.right_hand_landmarks:
        mp_drawing.draw_landmarks(
            frame,
            results.right_hand_landmarks,
            mp_holistic.HAND_CONNECTIONS,
            mp_drawing_styles.get_default_hand_landmarks_style(),
            mp_drawing_styles.get_default_hand_connections_style()
        )

def draw_prediction_panel(frame, gesture, confidence, probabilities, gesture_labels):
    """
    Draw a panel showing current prediction and confidence.
    """
    h, w = frame.shape[:2]

    # Top panel - current gesture
    panel_height = 80
    panel = np.zeros((panel_height, w, 3), dtype=np.uint8)

    # Background color based on confidence
    if confidence > CONFIDENCE_THRESHOLD:
        panel[:] = (0, 100, 0)  # Dark green
    else:
        panel[:] = (50, 50, 50)  # Gray

    # Main gesture text
    gesture_text = gesture.upper() if confidence > CONFIDENCE_THRESHOLD else "..."
    cv2.putText(panel, gesture_text, (10, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3)

    # Confidence
    conf_text = f"{confidence*100:.1f}%"
    cv2.putText(panel, conf_text, (w - 150, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 2)

    # Bottom panel - all probabilities
    prob_panel_height = 200
    prob_panel = np.zeros((prob_panel_height, w, 3), dtype=np.uint8)

    # Title
    cv2.putText(prob_panel, "All Gestures:", (10, 20),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

    # Probability bars
    y_pos = 40
    bar_width = w - 200
    for i, (label, prob) in enumerate(zip(gesture_labels, probabilities)):
        # Label
        cv2.putText(prob_panel, f"{label:12}", (10, y_pos),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

        # Bar background
        cv2.rectangle(prob_panel, (150, y_pos - 12), (150 + bar_width, y_pos - 2),
                      (50, 50, 50), -1)

        # Bar fill
        fill_width = int(bar_width * prob)
        color = (0, 255, 0) if i == np.argmax(probabilities) else (100, 100, 100)
        cv2.rectangle(prob_panel, (150, y_pos - 12), (150 + fill_width, y_pos - 2),
                      color, -1)

        # Percentage
        cv2.putText(prob_panel, f"{prob*100:5.1f}%", (w - 80, y_pos),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

        y_pos += 20

    # Combine panels with frame
    combined = np.vstack([panel, frame, prob_panel])
    return combined

def smooth_predictions(prediction_history, window_size=5):
    """
    Smooth predictions over time to reduce jitter.

    Instead of showing every single prediction (which can flicker),
    we average the last N predictions for stability.
    """
    if len(prediction_history) < window_size:
        return prediction_history[-1]

    recent = list(prediction_history)[-window_size:]
    avg_probs = np.mean(recent, axis=0)
    return avg_probs

# ============================================
# MAIN INFERENCE LOOP
# ============================================

def main():
    PROCESS_EVERY = 20  # run holistic every 3 frames

    """Run real-time gesture recognition."""

    print("\n" + "="*60)
    print("REAL-TIME GESTURE RECOGNITION")
    print("="*60 + "\n")

    # Load model
    print("Loading model...")
    try:
        model = load_model(MODEL_PATH)
        print(f"✓ Model loaded: {MODEL_PATH}")
    except Exception as e:
        print(f"✗ ERROR: Could not load model: {e}")
        print(f"  Make sure {MODEL_PATH} exists (run train.py first)")
        return

    # Load gesture labels
    try:
        gesture_labels = np.load(LABEL_ENCODER_PATH, allow_pickle=True)
        print(f"✓ Labels loaded: {list(gesture_labels)}")
    except Exception as e:
        print(f"✗ ERROR: Could not load labels: {e}")
        print(f"  Make sure {LABEL_ENCODER_PATH} exists (run train.py first)")
        return

    print("\n" + "="*60)
    print("STARTING CAMERA")
    print("="*60)
    print("Instructions:")
    print("  - Perform gestures in front of camera")
    print("  - Gesture is recognized after ~1 second of motion")
    print("  - Press 'q' or ESC to quit")
    print("="*60 + "\n")

    # Initialize camera
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("✗ ERROR: Cannot open camera")
        return

    # Sliding window for sequences
    sequence = deque(maxlen=SEQUENCE_LENGTH)

    # Prediction smoothing
    prediction_history = deque(maxlen=10)

    # Performance tracking
    frame_count = 0
    start_time = time.time()

    with mp_holistic.Holistic(
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5,
        model_complexity=1
    ) as holistic:

        print("✓ Camera ready! Perform gestures now...\n")
        last_results = None
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Failed to grab frame")
                break

            frame_count += 1

            # Only run MediaPipe every PROCESS_EVERY frames
            if frame_count % PROCESS_EVERY == 0 or frame_count <= PROCESS_EVERY:
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                results = holistic.process(frame_rgb)
                last_results = results  # store
            else:
                results = last_results  # reuse previous detection


            # Extract landmarks and add to sequence
            landmarks = extract_landmarks(results)
            sequence.append(landmarks)


            # Draw landmarks
            # draw_landmarks(frame, results)

            # Make prediction if we have enough frames
            if len(sequence) == SEQUENCE_LENGTH:
                # Prepare input for model
                input_seq = np.expand_dims(sequence, axis=0)  # Shape: (1, 30, 300)

                # Get prediction
                prediction = model.predict(input_seq, verbose=0)[0]
                prediction_history.append(prediction)

                # Smooth prediction
                smoothed_prediction = smooth_predictions(prediction_history)

                # Get gesture and confidence
                gesture_idx = np.argmax(smoothed_prediction)
                confidence = smoothed_prediction[gesture_idx]
                gesture = gesture_labels[gesture_idx]

                # Draw prediction panel
                combined = draw_prediction_panel(
                    frame, gesture, confidence,
                    smoothed_prediction, gesture_labels
                )

            else:
                # Still collecting initial frames
                waiting_text = f"Collecting frames: {len(sequence)}/{SEQUENCE_LENGTH}"
                cv2.putText(frame, waiting_text, (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
                combined = frame

            # Show FPS
            if frame_count % 30 == 0:
                elapsed = time.time() - start_time
                fps = frame_count / elapsed
                cv2.putText(combined, f"FPS: {fps:.1f}", (10, combined.shape[0] - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

            # Display
            cv2.imshow('Gesture Recognition', combined)

            # Handle keyboard
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q') or key == 27:  # q or ESC
                break

    # Cleanup
    cap.release()
    cv2.destroyAllWindows()

    print("\n" + "="*60)
    print("SESSION ENDED")
    print("="*60)
    elapsed = time.time() - start_time
    fps = frame_count / elapsed
    print(f"Frames processed: {frame_count}")
    print(f"Average FPS: {fps:.1f}")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
