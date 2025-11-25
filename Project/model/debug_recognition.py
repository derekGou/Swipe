"""
Debug script to test gesture recognition and see what's happening
"""

import cv2
import mediapipe as mp
import numpy as np
from collections import deque
from tensorflow.keras.models import load_model
import os

from config import (
    GESTURES, SEQUENCE_LENGTH, BEST_MODEL_PATH, MODEL_PATH,
    MIN_DETECTION_CONFIDENCE, MIN_TRACKING_CONFIDENCE,
    CONFIDENCE_THRESHOLD
)
from utils import extract_keypoints_arms_only, draw_landmarks

# Initialize MediaPipe
mp_holistic = mp.solutions.holistic


def main():
    """Debug recognition issues"""

    print("=" * 70)
    print("DEBUG - GESTURE RECOGNITION")
    print("=" * 70)
    print()

    # Load model
    model_path = BEST_MODEL_PATH if os.path.exists(BEST_MODEL_PATH) else MODEL_PATH

    if not os.path.exists(model_path):
        print(f"✗ Error: Model not found at {model_path}")
        return

    print(f"Loading model from: {model_path}")
    model = load_model(model_path)
    print("✓ Model loaded\n")

    print(f"Model expects input shape: {model.input_shape}")
    print(f"Model output shape: {model.output_shape}")
    print(f"Number of classes: {len(GESTURES)}")
    print(f"Gestures: {GESTURES}\n")

    # Initialize camera
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("✗ Error: Cannot access webcam")
        return

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    sequence = deque(maxlen=SEQUENCE_LENGTH)

    print("=" * 70)
    print("LIVE DEBUG MODE")
    print("=" * 70)
    print("Instructions:")
    print("- This will show you raw predictions from the model")
    print("- Perform gestures and watch the probabilities")
    print("- Press 'q' to quit")
    print("- Press 'd' to print detailed info")
    print()

    with mp_holistic.Holistic(
        min_detection_confidence=MIN_DETECTION_CONFIDENCE,
        min_tracking_confidence=MIN_TRACKING_CONFIDENCE
    ) as holistic:

        frame_count = 0

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            frame_count += 1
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
            sequence.append(keypoints)

            # Check keypoints
            non_zero = np.count_nonzero(keypoints)
            h, w, _ = image.shape

            # Display keypoint info
            cv2.putText(image, f"Keypoints: {non_zero}/{len(keypoints)} non-zero",
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

            cv2.putText(image, f"Sequence buffer: {len(sequence)}/{SEQUENCE_LENGTH}",
                       (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

            # Make prediction when we have enough frames
            if len(sequence) == SEQUENCE_LENGTH:
                # Prepare input
                input_data = np.expand_dims(list(sequence), axis=0)

                # Predict
                predictions = model.predict(input_data, verbose=0)[0]

                # Display all probabilities
                y_offset = 100
                cv2.putText(image, "PREDICTIONS (Raw):",
                           (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)

                y_offset += 35

                # Sort by probability
                sorted_indices = np.argsort(predictions)[::-1]

                for idx in sorted_indices:
                    gesture = GESTURES[idx]
                    prob = predictions[idx]

                    # Color based on probability
                    if prob > 0.7:
                        color = (0, 255, 0)  # Green - high confidence
                    elif prob > 0.5:
                        color = (0, 255, 255)  # Yellow - medium confidence
                    else:
                        color = (255, 255, 255)  # White - low confidence

                    # Draw probability bar
                    bar_width = int(300 * prob)
                    cv2.rectangle(image, (200, y_offset - 15),
                                 (200 + bar_width, y_offset + 5), color, -1)

                    # Draw text
                    cv2.putText(image, f"{gesture}: {prob:.3f}",
                               (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX,
                               0.6, color, 2)

                    y_offset += 30

                # Show top prediction
                top_idx = np.argmax(predictions)
                top_gesture = GESTURES[top_idx]
                top_conf = predictions[top_idx]

                if top_conf > CONFIDENCE_THRESHOLD:
                    cv2.rectangle(image, (0, h - 80), (w, h), (0, 100, 0), -1)
                    cv2.putText(image, f"DETECTED: {top_gesture.upper()}",
                               (20, h - 45), cv2.FONT_HERSHEY_SIMPLEX,
                               1.2, (255, 255, 255), 3)
                    cv2.putText(image, f"Confidence: {top_conf:.3f}",
                               (20, h - 15), cv2.FONT_HERSHEY_SIMPLEX,
                               0.8, (255, 255, 255), 2)

            # Instructions
            cv2.putText(image, "Press 'q' to quit | 'd' for details | 'p' to pause",
                       (10, h - 10), cv2.FONT_HERSHEY_SIMPLEX,
                       0.5, (200, 200, 200), 1)

            cv2.imshow('Debug - Gesture Recognition', image)

            key = cv2.waitKey(10) & 0xFF

            if key == ord('q'):
                break
            elif key == ord('d'):
                print(f"\n{'=' * 70}")
                print(f"Frame {frame_count} - Detailed Info:")
                print(f"{'=' * 70}")
                print(f"Keypoints shape: {keypoints.shape}")
                print(f"Non-zero values: {non_zero}/{len(keypoints)}")
                print(f"Sequence length: {len(sequence)}/{SEQUENCE_LENGTH}")

                if len(sequence) == SEQUENCE_LENGTH:
                    print(f"\nPredictions:")
                    for i, gesture in enumerate(GESTURES):
                        print(f"  {gesture:15s}: {predictions[i]:.4f}")

                    print(f"\nTop prediction: {GESTURES[np.argmax(predictions)]}")
                    print(f"Confidence: {np.max(predictions):.4f}")
                    print(f"Threshold: {CONFIDENCE_THRESHOLD}")
                    print(f"Would detect: {np.max(predictions) > CONFIDENCE_THRESHOLD}")

                print(f"{'=' * 70}\n")

            elif key == ord('p'):
                print("\nPaused - Press any key to continue...")
                cv2.waitKey(0)

    cap.release()
    cv2.destroyAllWindows()

    print("\n✓ Debug session ended")


if __name__ == "__main__":
    main()
