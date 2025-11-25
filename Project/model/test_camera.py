"""
Test script to verify MediaPipe tracking works correctly
Shows webcam feed with hand and pose landmarks drawn
"""

import cv2
import mediapipe as mp
import numpy as np
from config import MIN_DETECTION_CONFIDENCE, MIN_TRACKING_CONFIDENCE
from utils import extract_keypoints_arms_only, draw_landmarks

# Initialize MediaPipe
mp_holistic = mp.solutions.holistic


def main():
    """Test MediaPipe tracking with live webcam feed"""

    print("=" * 60)
    print("MediaPipe Tracking Test")
    print("=" * 60)
    print("\nInstructions:")
    print("- Position yourself in front of the camera")
    print("- Show your hands to the camera")
    print("- Move your hands around to test tracking")
    print("- Press 'q' to quit")
    print("- Press 's' to print current keypoint shape")
    print("\n" + "=" * 60 + "\n")

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Error: Cannot access webcam")
        return

    # Set camera resolution
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    with mp_holistic.Holistic(
        min_detection_confidence=MIN_DETECTION_CONFIDENCE,
        min_tracking_confidence=MIN_TRACKING_CONFIDENCE
    ) as holistic:

        frame_count = 0

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                print("Error: Cannot read from webcam")
                break

            frame_count += 1

            # Flip frame horizontally for mirror effect
            frame = cv2.flip(frame, 1)

            # Convert BGR to RGB
            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image.flags.writeable = False

            # Make detection
            results = holistic.process(image)

            # Convert back to BGR
            image.flags.writeable = True
            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

            # Draw landmarks
            image = draw_landmarks(image, results)

            # Extract keypoints to verify data
            keypoints = extract_keypoints_arms_only(results)

            # Display info
            h, w, _ = image.shape

            # Draw info panel
            info_y = 30
            cv2.putText(image, "MediaPipe Tracking Test",
                       (10, info_y), cv2.FONT_HERSHEY_SIMPLEX,
                       0.7, (255, 255, 255), 2)

            info_y += 30
            left_hand_status = "Detected" if results.left_hand_landmarks else "Not detected"
            color = (0, 255, 0) if results.left_hand_landmarks else (0, 0, 255)
            cv2.putText(image, f"Left Hand: {left_hand_status}",
                       (10, info_y), cv2.FONT_HERSHEY_SIMPLEX,
                       0.6, color, 2)

            info_y += 25
            right_hand_status = "Detected" if results.right_hand_landmarks else "Not detected"
            color = (0, 255, 0) if results.right_hand_landmarks else (0, 0, 255)
            cv2.putText(image, f"Right Hand: {right_hand_status}",
                       (10, info_y), cv2.FONT_HERSHEY_SIMPLEX,
                       0.6, color, 2)

            info_y += 25
            pose_status = "Detected" if results.pose_landmarks else "Not detected"
            color = (0, 255, 0) if results.pose_landmarks else (0, 0, 255)
            cv2.putText(image, f"Pose: {pose_status}",
                       (10, info_y), cv2.FONT_HERSHEY_SIMPLEX,
                       0.6, color, 2)

            info_y += 30
            cv2.putText(image, f"Keypoints: {keypoints.shape[0]} values",
                       (10, info_y), cv2.FONT_HERSHEY_SIMPLEX,
                       0.6, (255, 255, 255), 2)

            # Instructions
            cv2.putText(image, "Press 'q' to quit, 's' to show keypoint info",
                       (10, h - 20), cv2.FONT_HERSHEY_SIMPLEX,
                       0.5, (200, 200, 200), 1)

            # Show frame
            cv2.imshow('MediaPipe Tracking Test', image)

            # Handle key press
            key = cv2.waitKey(10) & 0xFF

            if key == ord('q'):
                break
            elif key == ord('s'):
                print(f"\nFrame {frame_count}:")
                print(f"  Keypoints shape: {keypoints.shape}")
                print(f"  Left hand detected: {results.left_hand_landmarks is not None}")
                print(f"  Right hand detected: {results.right_hand_landmarks is not None}")
                print(f"  Pose detected: {results.pose_landmarks is not None}")
                print(f"  Non-zero values: {np.count_nonzero(keypoints)}/{len(keypoints)}")

    cap.release()
    cv2.destroyAllWindows()

    print("\n✓ Test completed")


if __name__ == "__main__":
    main()
