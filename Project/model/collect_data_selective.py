"""
Selective data collection script for gesture recognition
Choose which gestures to collect and how many samples
"""

import cv2
import mediapipe as mp
import numpy as np
import os
import time
import uuid
from config import (
    GESTURES, SEQUENCE_LENGTH, NUM_SEQUENCES, DATA_PATH,
    MIN_DETECTION_CONFIDENCE, MIN_TRACKING_CONFIDENCE
)
from utils import extract_keypoints_arms_only, draw_landmarks

# Initialize MediaPipe
mp_holistic = mp.solutions.holistic


def get_existing_sequence_count(gesture):
    """Get the count of existing sequences for a gesture"""
    gesture_path = os.path.join(DATA_PATH, gesture)

    if not os.path.exists(gesture_path):
        return 0

    # Count directories with complete sequences
    count = 0
    for item in os.listdir(gesture_path):
        item_path = os.path.join(gesture_path, item)
        if os.path.isdir(item_path):
            if len(os.listdir(item_path)) == SEQUENCE_LENGTH:
                count += 1

    return count


def select_gestures():
    """Interactive gesture selection"""

    print("=" * 70)
    print("SELECT GESTURES TO COLLECT")
    print("=" * 70)
    print()

    # Show existing data
    print("Current data status:\n")
    for i, gesture in enumerate(GESTURES, 1):
        existing = get_existing_sequence_count(gesture)
        status = f"{existing} sequences" if existing > 0 else "No data"
        print(f"  [{i}] {gesture:15s} - {status}")

    print("\n" + "=" * 70)
    print("\nOptions:")
    print("  - Enter numbers (e.g., '1,2,5' or '1 2 5') to select specific gestures")
    print("  - Enter 'all' to collect all gestures")
    print("  - Enter 'missing' to collect only gestures with no data")
    print()

    choice = input("Your choice: ").strip().lower()

    selected = []

    if choice == 'all':
        selected = GESTURES.copy()
    elif choice == 'missing':
        selected = [g for g in GESTURES if get_existing_sequence_count(g) == 0]
        if not selected:
            print("\n✓ All gestures already have data!")
            return []
    else:
        # Parse numbers
        indices = []
        for part in choice.replace(',', ' ').split():
            try:
                idx = int(part)
                if 1 <= idx <= len(GESTURES):
                    indices.append(idx - 1)
            except ValueError:
                pass

        selected = [GESTURES[i] for i in indices]

    if not selected:
        print("\n✗ No gestures selected")
        return []

    print(f"\n✓ Selected gestures: {', '.join(selected)}")
    return selected


def get_sequence_count():
    """Ask how many sequences to collect"""

    print("\n" + "=" * 70)
    print(f"How many NEW sequences to collect per gesture?")
    print(f"  - Default: {NUM_SEQUENCES}")
    print(f"  - You can collect ANY number (e.g., 10, 30, 100, 200)")
    print(f"  - When appending, this ADDS to your existing data")
    print(f"  - Example: Have 50, collect 30 more = 80 total")

    choice = input("\nSequences to collect: ").strip()

    if not choice:
        return NUM_SEQUENCES

    try:
        count = int(choice)
        if count > 0:
            if count > 100:
                confirm = input(f"\n⚠ Collecting {count} sequences will take ~{count * 0.75:.0f} minutes. Continue? (y/n): ")
                if confirm.lower() != 'y':
                    print("Using default instead")
                    return NUM_SEQUENCES
            return count
        else:
            print("Invalid number. Must be positive.")
    except ValueError:
        print("Invalid input.")

    print(f"Using default: {NUM_SEQUENCES}")
    return NUM_SEQUENCES


def get_collection_mode(gesture):
    """Ask whether to append or replace existing data"""

    existing = get_existing_sequence_count(gesture)

    if existing == 0:
        return 'new', 0

    print(f"\n  '{gesture}' already has {existing} sequences.")
    print(f"  [a] Add more sequences (APPEND - keeps existing {existing} + adds new)")
    print(f"  [r] Replace all sequences (DELETE existing {existing}, start fresh)")
    print(f"  [s] Skip this gesture")

    while True:
        choice = input("  Choice (a/r/s): ").strip().lower()

        if choice == 'a':
            print(f"      → Will KEEP existing {existing} sequences and ADD new ones")
            return 'append', existing
        elif choice == 'r':
            print(f"      → Will DELETE existing {existing} sequences and collect new ones")
            return 'replace', 0
        elif choice == 's':
            return 'skip', 0
        else:
            print("  Invalid choice. Please enter 'a', 'r', or 's'")


def create_directories(gestures):
    """Create directories for storing gesture data"""

    for gesture in gestures:
        os.makedirs(os.path.join(DATA_PATH, gesture), exist_ok=True)


def collect_gesture_data(gesture_name, sequence_id, sequence_display_num, cap, holistic):
    """
    Collect one sequence of gesture data
    Uses UUID for unique sequence identification to allow data merging

    Args:
        gesture_name: Name of the gesture
        sequence_id: Unique identifier (UUID string) for this sequence
        sequence_display_num: Number to display to user (for progress tracking)
        cap: Video capture object
        holistic: MediaPipe holistic model
    """

    countdown_duration = 3
    start_time = time.time()

    # Continuous countdown with smooth video
    while True:
        ret, frame = cap.read()
        if not ret:
            return False

        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape

        # Calculate remaining time
        elapsed = time.time() - start_time
        remaining = countdown_duration - elapsed

        if remaining <= 0:
            break

        countdown = int(remaining) + 1

        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, 150), (0, 0, 0), -1)
        frame = cv2.addWeighted(overlay, 0.6, frame, 0.4, 0)

        cv2.putText(frame, f"Gesture: {gesture_name.upper()}",
                   (20, 40), cv2.FONT_HERSHEY_SIMPLEX,
                   1.2, (255, 255, 0), 3)

        cv2.putText(frame, f"Sequence: {sequence_display_num}",
                   (20, 80), cv2.FONT_HERSHEY_SIMPLEX,
                   0.9, (255, 255, 255), 2)

        cv2.putText(frame, f"Starting in {countdown}...",
                   (20, 120), cv2.FONT_HERSHEY_SIMPLEX,
                   1.0, (0, 255, 255), 2)

        cv2.imshow('Data Collection', frame)
        cv2.waitKey(10)  # Small delay for smooth video (~100 FPS)

    sequence_data = []

    for frame_num in range(SEQUENCE_LENGTH):
        ret, frame = cap.read()
        if not ret:
            return False

        frame = cv2.flip(frame, 1)

        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image.flags.writeable = False
        results = holistic.process(image)
        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

        image = draw_landmarks(image, results)

        keypoints = extract_keypoints_arms_only(results)
        sequence_data.append(keypoints)

        h, w, _ = image.shape

        cv2.circle(image, (w - 50, 50), 20, (0, 0, 255), -1)
        cv2.putText(image, "REC", (w - 100, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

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

        cv2.putText(image, f"Frame {frame_num + 1}/{SEQUENCE_LENGTH}",
                   (bar_x, bar_y - 10), cv2.FONT_HERSHEY_SIMPLEX,
                   0.7, (255, 255, 255), 2)

        cv2.imshow('Data Collection', image)

        if cv2.waitKey(30) & 0xFF == ord('q'):
            return False

    # Save sequence data using UUID
    for frame_num, keypoints in enumerate(sequence_data):
        npy_path = os.path.join(DATA_PATH, gesture_name, sequence_id, f'{frame_num}.npy')
        np.save(npy_path, keypoints)

    return True


def show_gesture_instructions(gesture_name):
    """Display instructions for each gesture"""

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
    """Main data collection loop with selective collection"""

    print("=" * 70)
    print("SELECTIVE GESTURE DATA COLLECTION")
    print("=" * 70)
    print()

    # Select gestures
    selected_gestures = select_gestures()

    if not selected_gestures:
        print("\nCancelled.")
        return

    # Get sequence count
    sequences_to_collect = get_sequence_count()

    # Create directories
    create_directories(selected_gestures)

    # Determine collection mode for each gesture
    collection_plan = {}

    print("\n" + "=" * 70)
    print("COLLECTION PLAN")
    print("=" * 70)

    for gesture in selected_gestures:
        mode, start_idx = get_collection_mode(gesture)

        if mode == 'skip':
            print(f"\n✓ Skipping '{gesture}'")
            continue

        collection_plan[gesture] = {
            'mode': mode,
            'start_index': start_idx,
            'count': sequences_to_collect
        }

        if mode == 'append':
            total_after = start_idx + sequences_to_collect
            print(f"\n✓ '{gesture}': Will add {sequences_to_collect} more sequences")
            print(f"              Current: {start_idx} → After: {total_after} (total)")
        else:
            print(f"\n✓ '{gesture}': Will collect {sequences_to_collect} new sequences (replacing old data)")

    if not collection_plan:
        print("\nNo gestures to collect. Exiting.")
        return

    print("\n" + "=" * 70)
    input("\nPress ENTER to start collection...")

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

        for gesture_idx, (gesture, plan) in enumerate(collection_plan.items(), 1):

            print(f"\n{'=' * 70}")
            print(f"GESTURE {gesture_idx}/{len(collection_plan)}: {gesture.upper()}")
            print(f"{'=' * 70}")
            print(f"Mode: {plan['mode'].upper()}")
            print(f"Instructions: {show_gesture_instructions(gesture)}")
            print()

            # Clear old data if replacing
            if plan['mode'] == 'replace':
                gesture_path = os.path.join(DATA_PATH, gesture)
                if os.path.exists(gesture_path):
                    import shutil
                    shutil.rmtree(gesture_path)
                os.makedirs(gesture_path, exist_ok=True)
                print(f"✓ Cleared old data for '{gesture}'")

            # Preview
            print("Preview mode - Press SPACE when ready, 's' to skip, 'p' to pause")

            preview = True
            paused = False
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

                # Show PAUSED overlay if paused
                if paused:
                    pause_overlay = image.copy()
                    cv2.rectangle(pause_overlay, (0, 0), (w, h), (0, 0, 0), -1)
                    image = cv2.addWeighted(pause_overlay, 0.7, image, 0.3, 0)

                    cv2.putText(image, "PAUSED",
                               (w//2 - 150, h//2), cv2.FONT_HERSHEY_SIMPLEX,
                               2.5, (0, 255, 255), 5)
                    cv2.putText(image, "Press 'p' to resume",
                               (w//2 - 150, h//2 + 60), cv2.FONT_HERSHEY_SIMPLEX,
                               1.0, (255, 255, 255), 2)
                else:
                    cv2.putText(image, f"PREVIEW: {gesture.upper()}",
                               (20, 50), cv2.FONT_HERSHEY_SIMPLEX,
                               1.5, (0, 255, 255), 3)

                    cv2.putText(image, show_gesture_instructions(gesture),
                               (20, 100), cv2.FONT_HERSHEY_SIMPLEX,
                               0.7, (255, 255, 255), 2)

                    mode_text = f"Mode: {plan['mode'].upper()} | Sequences: {plan['count']}"
                    cv2.putText(image, mode_text,
                               (20, 140), cv2.FONT_HERSHEY_SIMPLEX,
                               0.6, (200, 200, 200), 2)

                    cv2.putText(image, "SPACE: Start | 's': Skip | 'p': Pause | 'q': Quit",
                               (20, 180), cv2.FONT_HERSHEY_SIMPLEX,
                               0.7, (200, 200, 200), 2)

                cv2.imshow('Data Collection', image)

                key = cv2.waitKey(10) & 0xFF
                if key == ord('p'):
                    paused = not paused
                    if paused:
                        print("  ⏸  Paused - Press 'p' to resume")
                    else:
                        print("  ▶  Resumed")
                elif not paused:  # Only respond to other keys when not paused
                    if key == ord(' '):
                        preview = False
                    elif key == ord('s'):
                        print(f"Skipping {gesture}")
                        preview = False
                        continue
                    elif key == ord('q'):
                        cap.release()
                        cv2.destroyAllWindows()
                        print("\n✓ Collection stopped")
                        return

            # Collect sequences with UUID-based unique identifiers
            start_idx = plan['start_index']
            paused_between = False

            for seq_offset in range(plan['count']):
                display_num = start_idx + seq_offset + 1

                # Generate unique UUID for this sequence
                sequence_id = str(uuid.uuid4())

                # Create directory for this sequence
                os.makedirs(os.path.join(DATA_PATH, gesture, sequence_id), exist_ok=True)

                print(f"  Recording sequence {display_num}...", end=' ')

                success = collect_gesture_data(gesture, sequence_id, display_num, cap, holistic)

                if not success:
                    print("Failed")
                    break

                print("✓")

                # Brief pause between sequences with option to pause longer
                if seq_offset < plan['count'] - 1:  # Not the last sequence
                    # Show a quick preview with pause option
                    pause_time = time.time()
                    paused_between = False

                    while time.time() - pause_time < 0.5 or paused_between:
                        ret, frame = cap.read()
                        if not ret:
                            break

                        frame = cv2.flip(frame, 1)
                        h, w, _ = frame.shape

                        if paused_between:
                            pause_overlay = frame.copy()
                            cv2.rectangle(pause_overlay, (0, 0), (w, h), (0, 0, 0), -1)
                            frame = cv2.addWeighted(pause_overlay, 0.7, frame, 0.3, 0)

                            cv2.putText(frame, "PAUSED",
                                       (w//2 - 150, h//2), cv2.FONT_HERSHEY_SIMPLEX,
                                       2.5, (0, 255, 255), 5)
                            cv2.putText(frame, "Press 'p' to resume",
                                       (w//2 - 150, h//2 + 60), cv2.FONT_HERSHEY_SIMPLEX,
                                       1.0, (255, 255, 255), 2)

                        cv2.imshow('Data Collection', frame)

                        key = cv2.waitKey(10) & 0xFF
                        if key == ord('p'):
                            paused_between = not paused_between
                            if paused_between:
                                print("\n  ⏸  Paused - Press 'p' to resume", end='')
                            else:
                                print("\n  ▶  Resumed", end='')
                                pause_time = time.time()  # Reset timer when resuming

                    if not paused_between:
                        print()  # New line after sequence completion

            total_now = get_existing_sequence_count(gesture)
            print(f"\n✓ Completed {gesture} - Total sequences: {total_now}")

    cap.release()
    cv2.destroyAllWindows()

    print("\n" + "=" * 70)
    print("✓ DATA COLLECTION COMPLETE")
    print("=" * 70)

    print("\nFinal data summary:")
    for gesture in GESTURES:
        count = get_existing_sequence_count(gesture)
        if count > 0:
            status = "✓" if gesture in collection_plan else " "
            print(f"  {status} {gesture:15s}: {count} sequences")

    print("\nNext step: Run 'python train_model_safe.py' to train without losing old model")


if __name__ == "__main__":
    main()
