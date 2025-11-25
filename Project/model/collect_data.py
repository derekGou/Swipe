"""
Data collection script for gesture recognition
Captures gesture sequences and saves them for training
"""

import cv2
import mediapipe as mp
import numpy as np
import os
import time
from config import (
    GESTURES, SEQUENCE_LENGTH, NUM_SEQUENCES, DATA_PATH,
    MIN_DETECTION_CONFIDENCE, MIN_TRACKING_CONFIDENCE
)
from utils import extract_keypoints_arms_only, draw_landmarks

# Initialize MediaPipe
mp_holistic = mp.solutions.holistic


def create_directories():
    """Create directories for storing gesture data"""

    for gesture in GESTURES:
        for sequence in range(NUM_SEQUENCES):
            dir_path = os.path.join(DATA_PATH, gesture, str(sequence))
            os.makedirs(dir_path, exist_ok=True)

    print(f"✓ Created directories for {len(GESTURES)} gestures × {NUM_SEQUENCES} sequences")


def collect_gesture_data(gesture_name, sequence_num, cap, holistic):
    """
    Collect one sequence of gesture data

    Args:
        gesture_name: Name of the gesture being recorded
        sequence_num: Sequence number (0 to NUM_SEQUENCES-1)
        cap: OpenCV video capture object
        holistic: MediaPipe Holistic instance

    Returns:
        True if collection was successful, False otherwise
    """

    # Countdown before recording
    countdown_duration = 3

    for countdown in range(countdown_duration, 0, -1):
        ret, frame = cap.read()
        if not ret:
            return False

        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape

        # Draw semi-transparent overlay
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, 150), (0, 0, 0), -1)
        frame = cv2.addWeighted(overlay, 0.6, frame, 0.4, 0)

        # Draw countdown info
        cv2.putText(frame, f"Gesture: {gesture_name.upper()}",
                   (20, 40), cv2.FONT_HERSHEY_SIMPLEX,
                   1.2, (255, 255, 0), 3)

        cv2.putText(frame, f"Sequence: {sequence_num + 1}/{NUM_SEQUENCES}",
                   (20, 80), cv2.FONT_HERSHEY_SIMPLEX,
                   0.9, (255, 255, 255), 2)

        cv2.putText(frame, f"Starting in {countdown}...",
                   (20, 120), cv2.FONT_HERSHEY_SIMPLEX,
                   1.0, (0, 255, 255), 2)

        cv2.imshow('Data Collection', frame)
        cv2.waitKey(1000)

    # Record sequence
    sequence_data = []

    for frame_num in range(SEQUENCE_LENGTH):
        ret, frame = cap.read()
        if not ret:
            return False

        frame = cv2.flip(frame, 1)

        # Process frame with MediaPipe
        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image.flags.writeable = False
        results = holistic.process(image)
        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

        # Draw landmarks
        image = draw_landmarks(image, results)

        # Extract keypoints
        keypoints = extract_keypoints_arms_only(results)
        sequence_data.append(keypoints)

        # Draw recording indicator
        h, w, _ = image.shape

        # Red recording circle
        cv2.circle(image, (w - 50, 50), 20, (0, 0, 255), -1)
        cv2.putText(image, "REC", (w - 100, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        # Progress bar
        progress = (frame_num + 1) / SEQUENCE_LENGTH
        bar_width = w - 40
        bar_height = 20
        bar_x = 20
        bar_y = h - 60

        cv2.rectangle(image, (bar_x, bar_y),
                     (bar_x + bar_width, bar_y + bar_height),
                     (100, 100, 100), 2)
        cv2.rectangle(image, (bar_x, bar_y),
                     (bar_x + int(bar_width * progress), bar_y + bar_height),
                     (0, 255, 0), -1)

        # Frame counter
        cv2.putText(image, f"Frame {frame_num + 1}/{SEQUENCE_LENGTH}",
                   (bar_x, bar_y - 10), cv2.FONT_HERSHEY_SIMPLEX,
                   0.7, (255, 255, 255), 2)

        cv2.imshow('Data Collection', image)

        # Small delay between frames
        if cv2.waitKey(30) & 0xFF == ord('q'):
            return False

    # Save sequence data
    for frame_num, keypoints in enumerate(sequence_data):
        npy_path = os.path.join(DATA_PATH, gesture_name, str(sequence_num), f'{frame_num}.npy')
        np.save(npy_path, keypoints)

    return True


def show_gesture_instructions(gesture_name):
    """
    Display instructions for each gesture

    Args:
        gesture_name: Name of the gesture
    """

    instructions = {
        'swipe_left': 'Move your hand from RIGHT to LEFT across the screen',
        'swipe_right': 'Move your hand from LEFT to RIGHT across the screen',
        'zoom': 'Move both hands TOGETHER or APART (pinch/expand motion)',
        'pan': 'Move your OPEN PALM around the screen area',
        'sixseven': 'Perform your custom gesture (define your own movement)',
        'none': 'Stay STILL or make small natural movements (no gesture)'
    }

    return instructions.get(gesture_name, 'Perform the gesture')


def main():
    """Main data collection loop"""

    print("=" * 70)
    print("GESTURE DATA COLLECTION")
    print("=" * 70)
    print(f"\nGestures to collect: {', '.join(GESTURES)}")
    print(f"Sequences per gesture: {NUM_SEQUENCES}")
    print(f"Frames per sequence: {SEQUENCE_LENGTH}")
    print(f"Total sequences to collect: {len(GESTURES) * NUM_SEQUENCES}")
    print("\n" + "=" * 70 + "\n")

    # Create directories
    create_directories()

    # Check for existing data
    existing_sequences = 0
    for gesture in GESTURES:
        for sequence in range(NUM_SEQUENCES):
            dir_path = os.path.join(DATA_PATH, gesture, str(sequence))
            if os.path.exists(dir_path) and len(os.listdir(dir_path)) == SEQUENCE_LENGTH:
                existing_sequences += 1

    if existing_sequences > 0:
        print(f"⚠ Found {existing_sequences} existing sequences")
        response = input("Continue and overwrite? (y/n): ")
        if response.lower() != 'y':
            print("Cancelled")
            return

    print("\nInstructions:")
    print("- Position yourself clearly in front of the camera")
    print("- When countdown starts, prepare to perform the gesture")
    print("- Perform the gesture smoothly during recording")
    print("- Press SPACE to skip to next gesture")
    print("- Press 'q' to quit\n")

    input("Press ENTER to start...")

    # Initialize camera
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("✗ Error: Cannot access webcam")
        return

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    with mp_holistic.Holistic(
        min_detection_confidence=MIN_DETECTION_CONFIDENCE,
        min_tracking_confidence=MIN_TRACKING_CONFIDENCE
    ) as holistic:

        for gesture_idx, gesture in enumerate(GESTURES):

            print(f"\n{'=' * 70}")
            print(f"GESTURE {gesture_idx + 1}/{len(GESTURES)}: {gesture.upper()}")
            print(f"{'=' * 70}")
            print(f"Instructions: {show_gesture_instructions(gesture)}")
            print()

            # Show preview before collecting
            print("Preview mode - Press SPACE when ready to start recording")

            preview = True
            while preview:
                ret, frame = cap.read()
                if not ret:
                    break

                frame = cv2.flip(frame, 1)
                image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                image.flags.writeable = False
                results = holistic.process(image)
                image.flags.writeable = True
                image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

                image = draw_landmarks(image, results)

                h, w, _ = image.shape
                overlay = image.copy()
                cv2.rectangle(overlay, (0, 0), (w, 200), (0, 0, 0), -1)
                image = cv2.addWeighted(overlay, 0.5, image, 0.5, 0)

                cv2.putText(image, f"PREVIEW: {gesture.upper()}",
                           (20, 50), cv2.FONT_HERSHEY_SIMPLEX,
                           1.5, (0, 255, 255), 3)

                cv2.putText(image, show_gesture_instructions(gesture),
                           (20, 100), cv2.FONT_HERSHEY_SIMPLEX,
                           0.7, (255, 255, 255), 2)

                cv2.putText(image, "Press SPACE to start | Press 's' to skip | Press 'q' to quit",
                           (20, 150), cv2.FONT_HERSHEY_SIMPLEX,
                           0.7, (200, 200, 200), 2)

                cv2.imshow('Data Collection', image)

                key = cv2.waitKey(10) & 0xFF
                if key == ord(' '):
                    preview = False
                elif key == ord('s'):
                    print(f"Skipping {gesture}")
                    preview = False
                    continue
                elif key == ord('q'):
                    cap.release()
                    cv2.destroyAllWindows()
                    print("\n✓ Data collection stopped")
                    return

            # Collect sequences for this gesture
            for sequence_num in range(NUM_SEQUENCES):

                print(f"  Recording sequence {sequence_num + 1}/{NUM_SEQUENCES}...", end=' ')

                success = collect_gesture_data(gesture, sequence_num, cap, holistic)

                if not success:
                    print("Failed")
                    break

                print("✓")

                # Brief pause between sequences
                time.sleep(0.5)

            print(f"\n✓ Completed {gesture}")

    cap.release()
    cv2.destroyAllWindows()

    print("\n" + "=" * 70)
    print("✓ DATA COLLECTION COMPLETE")
    print("=" * 70)
    print(f"\nCollected {len(GESTURES)} gestures × {NUM_SEQUENCES} sequences")
    print(f"Data saved in: {DATA_PATH}/")
    print("\nNext step: Run 'python train_model.py' to train the model")


if __name__ == "__main__":
    main()
