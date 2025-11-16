"""
GESTURE DATA COLLECTION SCRIPT
===============================
This script captures hand and body landmarks using MediaPipe to train a gesture recognition model.

KEY CONCEPTS:
1. SEQUENCE CAPTURE: Records 30 consecutive frames per gesture (motion over time)
2. LANDMARKS: Captures 75 points total (21 per hand + 33 pose) with x,y,z,visibility
3. TEMPORAL DATA: The sequence of frames encodes MOVEMENT, not just static poses

USAGE:
- Press keys 1-8 to record different gestures
- Perform the gesture during the 3-second countdown
- Aim for 30-50 samples per gesture for good accuracy
"""

import cv2
import mediapipe as mp
import numpy as np
import os
import time

# ============================================
# CONFIGURATION
# ============================================
mp_holistic = mp.solutions.holistic
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles

# Get the directory where this script is located
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(SCRIPT_DIR, 'data')
GESTURES = {
    1: 'swipe_left',    # Swipe hand from right to left
    2: 'swipe_right',   # Swipe hand from left to right
    3: 'zoomin',        # Pinch fingers then pull hands apart
    4: 'zoomout',       # Hands apart then bring together
    5: 'point',         # Point with index finger
    6: 'pan',           # Open palm and move
    7: 'sixseven',      # Custom gesture
    8: 'none'           # No gesture (standing still)
}

SEQUENCE_LENGTH = 30  # Number of frames per gesture (1 second at 30fps)
FPS = 30  # Target frames per second

# ============================================
# HELPER FUNCTIONS
# ============================================

def get_sample_count(gesture_name):
    """Count how many samples exist for a gesture."""
    gesture_path = os.path.join(DATA_PATH, gesture_name)
    if not os.path.exists(gesture_path):
        return 0
    files = [f for f in os.listdir(gesture_path) if f.endswith('.npy')]
    return len(files)

def draw_stats_panel(frame, current_gesture=None):
    """Draw statistics panel showing sample counts."""
    h, w = frame.shape[:2]
    panel_height = 220
    panel = np.zeros((panel_height, w, 3), dtype=np.uint8)

    # Title
    cv2.putText(panel, "GESTURE DATA COLLECTION", (10, 25),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

    # Instructions
    cv2.putText(panel, "Press 1-8 to record | ESC to quit", (10, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

    # Sample counts
    y_pos = 80
    for key, gesture in GESTURES.items():
        count = get_sample_count(gesture)
        color = (0, 255, 0) if count >= 30 else (0, 165, 255) if count >= 10 else (100, 100, 100)

        if gesture == current_gesture:
            color = (0, 255, 255)  # Yellow when recording

        text = f"{key}: {gesture.upper()} ({count} samples)"
        cv2.putText(panel, text, (10, y_pos),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
        y_pos += 25

    # Combine panel with frame
    return np.vstack([panel, frame])

def countdown(cap, holistic, seconds=3):
    """Show countdown before recording starts."""
    for i in range(seconds, 0, -1):
        ret, frame = cap.read()
        if not ret:
            return False

        # Process with MediaPipe for visual feedback
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = holistic.process(frame_rgb)

        # Draw landmarks
        draw_landmarks(frame, results)

        # Draw countdown
        h, w = frame.shape[:2]
        cv2.putText(frame, str(i), (w//2 - 50, h//2),
                    cv2.FONT_HERSHEY_SIMPLEX, 4, (0, 255, 255), 8)
        cv2.putText(frame, "GET READY!", (w//2 - 120, h//2 + 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)

        combined = draw_stats_panel(frame)
        cv2.imshow('Gesture Data Collection', combined)
        cv2.waitKey(1000)

    return True

def draw_landmarks(frame, results):
    """Draw MediaPipe landmarks on frame for visual feedback."""
    # Draw pose landmarks
    if results.pose_landmarks:
        mp_drawing.draw_landmarks(
            frame,
            results.pose_landmarks,
            mp_holistic.POSE_CONNECTIONS,
            landmark_drawing_spec=mp_drawing_styles.get_default_pose_landmarks_style()
        )

    # Draw left hand landmarks
    if results.left_hand_landmarks:
        mp_drawing.draw_landmarks(
            frame,
            results.left_hand_landmarks,
            mp_holistic.HAND_CONNECTIONS,
            mp_drawing_styles.get_default_hand_landmarks_style(),
            mp_drawing_styles.get_default_hand_connections_style()
        )

    # Draw right hand landmarks
    if results.right_hand_landmarks:
        mp_drawing.draw_landmarks(
            frame,
            results.right_hand_landmarks,
            mp_holistic.HAND_CONNECTIONS,
            mp_drawing_styles.get_default_hand_landmarks_style(),
            mp_drawing_styles.get_default_hand_connections_style()
        )

def extract_landmarks(results):
    """
    Extract landmark coordinates from MediaPipe results.

    Returns a 300-dimensional vector:
    - Left hand: 21 landmarks × 4 values (x,y,z,visibility) = 84
    - Right hand: 21 landmarks × 4 values = 84
    - Pose: 33 landmarks × 4 values = 132
    Total: 300 values per frame
    """
    lh = []
    rh = []
    pose = []

    # Left hand landmarks
    if results.left_hand_landmarks:
        lh = [[lm.x, lm.y, lm.z, lm.visibility] for lm in results.left_hand_landmarks.landmark]
    lh += [[0.0, 0.0, 0.0, 0.0]] * (21 - len(lh))  # Pad if hand not detected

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

def record_gesture(cap, gesture_num, holistic):
    """
    Record a gesture sequence.

    Process:
    1. Show 3-second countdown
    2. Record 30 frames (~1 second of motion)
    3. Save as numpy array
    """
    gesture_name = GESTURES[gesture_num]

    print(f"\n{'='*50}")
    print(f"Recording: {gesture_name.upper()}")
    print(f"{'='*50}")

    # Create directory if needed
    gesture_path = os.path.join(DATA_PATH, gesture_name)
    os.makedirs(gesture_path, exist_ok=True)

    # Get next sequence number
    existing_files = [f for f in os.listdir(gesture_path) if f.endswith('.npy')]
    seq_nums = [int(os.path.splitext(f)[0]) for f in existing_files if os.path.splitext(f)[0].isdigit()]
    seq_num = max(seq_nums) + 1 if seq_nums else 0

    # Countdown
    if not countdown(cap, holistic, seconds=3):
        print("Failed to start recording")
        return False

    # Record sequence
    sequence = []
    print("RECORDING NOW! Perform the gesture...")

    for frame_num in range(SEQUENCE_LENGTH):
        ret, frame = cap.read()
        if not ret:
            print("Failed to read frame")
            return False

        # Process with MediaPipe
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = holistic.process(frame_rgb)

        # Extract landmarks
        landmarks = extract_landmarks(results)
        sequence.append(landmarks)

        # Draw visual feedback
        draw_landmarks(frame, results)

        # Show progress
        progress = f"Frame {frame_num + 1}/{SEQUENCE_LENGTH}"
        cv2.putText(frame, progress, (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.circle(frame, (30 + frame_num * 20, 70), 8, (0, 255, 0), -1)

        combined = draw_stats_panel(frame, gesture_name)
        cv2.imshow('Gesture Data Collection', combined)
        cv2.waitKey(33)  # ~30fps

    # Validate and save
    if len(sequence) != SEQUENCE_LENGTH:
        print(f"ERROR: Incomplete sequence (got {len(sequence)} frames)")
        return False

    # Save sequence
    file_path = os.path.join(gesture_path, f'{seq_num}.npy')
    np.save(file_path, np.array(sequence))

    print(f"✓ Saved: {gesture_name} sample #{seq_num}")
    print(f"  Location: {file_path}")
    print(f"  Shape: {np.array(sequence).shape}")

    # Cooldown
    time.sleep(0.5)
    return True

# ============================================
# MAIN PROGRAM
# ============================================

def main():
    """Main data collection loop."""
    print("\n" + "="*60)
    print("GESTURE DATA COLLECTION - MediaPipe Holistic")
    print("="*60)
    print("\nGESTURE GUIDE:")
    print("  1: SWIPE LEFT   - Swipe hand from right to left")
    print("  2: SWIPE RIGHT  - Swipe hand from left to right")
    print("  3: ZOOM IN      - Pinch then pull hands apart")
    print("  4: ZOOM OUT     - Hands apart then bring together")
    print("  5: POINT        - Point with index finger")
    print("  6: PAN          - Open palm and move around")
    print("  7: SIXSEVEN     - Custom gesture")
    print("  8: NONE         - No gesture (stand still)")
    print("\nTIPS:")
    print("  - Record 30-50 samples per gesture for best results")
    print("  - Be consistent in how you perform each gesture")
    print("  - Vary speed and position slightly for robustness")
    print("  - Make sure you're well-lit and centered in frame")
    print("\n" + "="*60 + "\n")

    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FPS, FPS)

    if not cap.isOpened():
        print("ERROR: Cannot open camera")
        return

    with mp_holistic.Holistic(
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5,
        model_complexity=1
    ) as holistic:

        print("Camera ready! Press 1-8 to start recording...")

        while True:
            ret, frame = cap.read()
            if not ret:
                print("Failed to grab frame")
                break

            # Process for visual feedback
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = holistic.process(frame_rgb)

            # Draw landmarks
            draw_landmarks(frame, results)

            # Draw stats panel
            combined = draw_stats_panel(frame)
            cv2.imshow('Gesture Data Collection', combined)

            # Handle keyboard input
            key = cv2.waitKey(1) & 0xFF

            if key == ord('1'):
                record_gesture(cap, 1, holistic)
            elif key == ord('2'):
                record_gesture(cap, 2, holistic)
            elif key == ord('3'):
                record_gesture(cap, 3, holistic)
            elif key == ord('4'):
                record_gesture(cap, 4, holistic)
            elif key == ord('5'):
                record_gesture(cap, 5, holistic)
            elif key == ord('6'):
                record_gesture(cap, 6, holistic)
            elif key == ord('7'):
                record_gesture(cap, 7, holistic)
            elif key == ord('8'):
                record_gesture(cap, 8, holistic)
            elif key == 27 or key == ord('q'):  # ESC or Q
                break

    cap.release()
    cv2.destroyAllWindows()

    # Final summary
    print("\n" + "="*60)
    print("COLLECTION SUMMARY")
    print("="*60)
    for key, gesture in GESTURES.items():
        count = get_sample_count(gesture)
        status = "✓ Good" if count >= 30 else "⚠ Need more" if count >= 10 else "✗ Insufficient"
        print(f"{gesture:15} {count:3} samples  {status}")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
