"""
BTS Training Data Visualization Script
Generates stick figure animations from training data for demo video B-roll

This script:
1. Loads all training samples from gesture_data/
2. Renders stick figures from keypoint data
3. Creates a timelapse video showing all training sessions
"""

import cv2
import numpy as np
import os
from pathlib import Path
import argparse
from tqdm import tqdm
import random

# Constants
CANVAS_WIDTH = 1920
CANVAS_HEIGHT = 1080
ARM_POSE_INDICES = [11, 12, 13, 14, 15, 16]  # Shoulders and arms

# Colors for different gestures (BGR format)
GESTURE_COLORS = {
    'swipe_left': (0, 255, 255),     # Yellow
    'swipe_right': (255, 0, 255),    # Magenta
    'zoom': (0, 255, 0),             # Green
    'pan': (0, 165, 255),            # Orange
    'sixseven': (255, 0, 0),         # Blue
    'none': (128, 128, 128)          # Gray
}


def parse_keypoints(keypoints_array):
    """
    Parse the 144-element keypoint array into pose, left_hand, right_hand

    Args:
        keypoints_array: numpy array of shape (144,)

    Returns:
        pose, left_hand, right_hand as separate arrays
    """
    # Pose landmarks: 6 points × 3 values = 18
    pose = keypoints_array[0:18].reshape(-1, 3)

    # Left hand: 21 points × 3 values = 63
    left_hand = keypoints_array[18:81].reshape(-1, 3)

    # Right hand: 21 points × 3 values = 63
    right_hand = keypoints_array[81:144].reshape(-1, 3)

    return pose, left_hand, right_hand


def draw_skeleton(canvas, keypoints_array, color=(0, 255, 0), offset_x=0, offset_y=0):
    """
    Draw stick figure from keypoints on canvas

    Args:
        canvas: numpy array (image)
        keypoints_array: 144-element keypoint array
        color: BGR color tuple
        offset_x, offset_y: position offset for drawing
    """
    pose, left_hand, right_hand = parse_keypoints(keypoints_array)

    h, w = canvas.shape[0], canvas.shape[1]

    # Function to convert normalized coords to pixel coords
    def to_pixel(x, y, scale=0.4):
        """Convert normalized coordinates to pixel coordinates"""
        px = int((x * scale * w) + offset_x + w // 2 - (scale * w / 2))
        py = int((y * scale * h) + offset_y + h // 2 - (scale * h / 2))
        return px, py

    # Draw pose connections (arms and shoulders)
    pose_connections = [
        (0, 1),  # Left shoulder to right shoulder
        (0, 2),  # Left shoulder to left elbow
        (2, 4),  # Left elbow to left wrist
        (1, 3),  # Right shoulder to right elbow
        (3, 5),  # Right elbow to right wrist
    ]

    # Draw pose skeleton
    for connection in pose_connections:
        start_idx, end_idx = connection
        if start_idx < len(pose) and end_idx < len(pose):
            start_point = to_pixel(pose[start_idx][0], pose[start_idx][1])
            end_point = to_pixel(pose[end_idx][0], pose[end_idx][1])
            cv2.line(canvas, start_point, end_point, color, 3)

    # Draw pose landmarks
    for i, point in enumerate(pose):
        if point[2] > 0.1:  # visibility check
            px, py = to_pixel(point[0], point[1])
            cv2.circle(canvas, (px, py), 8, color, -1)
            cv2.circle(canvas, (px, py), 10, (255, 255, 255), 2)

    # Hand connections (MediaPipe hand topology)
    hand_connections = [
        # Thumb
        (0, 1), (1, 2), (2, 3), (3, 4),
        # Index finger
        (0, 5), (5, 6), (6, 7), (7, 8),
        # Middle finger
        (0, 9), (9, 10), (10, 11), (11, 12),
        # Ring finger
        (0, 13), (13, 14), (14, 15), (15, 16),
        # Pinky
        (0, 17), (17, 18), (18, 19), (19, 20)
    ]

    # Draw left hand
    for connection in hand_connections:
        start_idx, end_idx = connection
        if (start_idx < len(left_hand) and end_idx < len(left_hand) and
            not np.allclose(left_hand[start_idx], 0)):
            start_point = to_pixel(left_hand[start_idx][0], left_hand[start_idx][1])
            end_point = to_pixel(left_hand[end_idx][0], left_hand[end_idx][1])
            cv2.line(canvas, start_point, end_point, color, 2)

    # Draw left hand landmarks
    for point in left_hand:
        if not np.allclose(point, 0):
            px, py = to_pixel(point[0], point[1])
            cv2.circle(canvas, (px, py), 4, color, -1)

    # Draw right hand
    for connection in hand_connections:
        start_idx, end_idx = connection
        if (start_idx < len(right_hand) and end_idx < len(right_hand) and
            not np.allclose(right_hand[start_idx], 0)):
            start_point = to_pixel(right_hand[start_idx][0], right_hand[start_idx][1])
            end_point = to_pixel(right_hand[end_idx][0], right_hand[end_idx][1])
            cv2.line(canvas, start_point, end_point, color, 2)

    # Draw right hand landmarks
    for point in right_hand:
        if not np.allclose(point, 0):
            px, py = to_pixel(point[0], point[1])
            cv2.circle(canvas, (px, py), 4, color, -1)


def load_training_sample(sample_path):
    """
    Load all frames from a training sample directory

    Args:
        sample_path: path to sample directory containing 0.npy, 1.npy, etc.

    Returns:
        list of numpy arrays (one per frame)
    """
    frames = []
    frame_files = sorted([f for f in os.listdir(sample_path) if f.endswith('.npy')],
                        key=lambda x: int(x.split('.')[0]))

    for frame_file in frame_files:
        frame_path = os.path.join(sample_path, frame_file)
        keypoints = np.load(frame_path)
        frames.append(keypoints)

    return frames


def create_timelapse_video(data_dir, output_path, fps=30, samples_per_gesture=10):
    """
    Create a timelapse video from all training data

    Args:
        data_dir: path to gesture_data directory
        output_path: output video file path
        fps: frames per second for output video
        samples_per_gesture: how many samples to include per gesture type
    """
    print("🎬 Creating BTS Training Data Timelapse")
    print("=" * 60)

    # Collect all training samples
    all_samples = []
    gesture_names = [d for d in os.listdir(data_dir)
                    if os.path.isdir(os.path.join(data_dir, d))]

    for gesture_name in sorted(gesture_names):
        gesture_path = os.path.join(data_dir, gesture_name)
        sample_dirs = [d for d in os.listdir(gesture_path)
                      if os.path.isdir(os.path.join(gesture_path, d))]

        # Randomly select samples
        selected = random.sample(sample_dirs,
                                min(samples_per_gesture, len(sample_dirs)))

        for sample_dir in selected:
            sample_path = os.path.join(gesture_path, sample_dir)
            all_samples.append((gesture_name, sample_path))

        print(f"  ✓ {gesture_name}: {len(selected)} samples")

    # Shuffle for variety
    random.shuffle(all_samples)

    print(f"\n📊 Total samples: {len(all_samples)}")
    print(f"🎞️  Creating video at {fps} FPS...")

    # Initialize video writer
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (CANVAS_WIDTH, CANVAS_HEIGHT))

    frame_count = 0

    # Process each sample
    for gesture_name, sample_path in tqdm(all_samples, desc="Rendering"):
        try:
            frames = load_training_sample(sample_path)
            color = GESTURE_COLORS.get(gesture_name, (255, 255, 255))

            for frame_keypoints in frames:
                # Create black canvas
                canvas = np.zeros((CANVAS_HEIGHT, CANVAS_WIDTH, 3), dtype=np.uint8)

                # Draw skeleton
                draw_skeleton(canvas, frame_keypoints, color=color)

                # Add gesture label
                cv2.putText(canvas, gesture_name.upper().replace('_', ' '),
                           (50, 80), cv2.FONT_HERSHEY_DUPLEX, 2.5,
                           color, 4, cv2.LINE_AA)

                # Add frame counter
                cv2.putText(canvas, f"Frame {frame_count}",
                           (CANVAS_WIDTH - 300, 80),
                           cv2.FONT_HERSHEY_SIMPLEX, 1.2,
                           (100, 100, 100), 2, cv2.LINE_AA)

                # Add BTS watermark
                cv2.putText(canvas, "BTS: Training Session",
                           (50, CANVAS_HEIGHT - 50),
                           cv2.FONT_HERSHEY_SIMPLEX, 1.0,
                           (80, 80, 80), 2, cv2.LINE_AA)

                out.write(canvas)
                frame_count += 1

        except Exception as e:
            print(f"    ⚠️  Error processing {sample_path}: {e}")
            continue

    out.release()

    print(f"\n✅ Video created: {output_path}")
    print(f"   Total frames: {frame_count}")
    print(f"   Duration: {frame_count / fps:.1f} seconds")
    print(f"   Size: {os.path.getsize(output_path) / 1024 / 1024:.1f} MB")


def create_single_gesture_demo(data_dir, gesture_name, output_path, fps=30):
    """
    Create a demo video showing one gesture type

    Args:
        data_dir: path to gesture_data directory
        gesture_name: name of gesture to visualize
        output_path: output video file path
        fps: frames per second
    """
    print(f"🎬 Creating demo for '{gesture_name}'")

    gesture_path = os.path.join(data_dir, gesture_name)
    sample_dirs = [d for d in os.listdir(gesture_path)
                  if os.path.isdir(os.path.join(gesture_path, d))]

    # Select first 5 samples
    samples = sample_dirs[:5]
    color = GESTURE_COLORS.get(gesture_name, (255, 255, 255))

    # Initialize video writer
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (CANVAS_WIDTH, CANVAS_HEIGHT))

    for sample_dir in tqdm(samples, desc=f"Rendering {gesture_name}"):
        sample_path = os.path.join(gesture_path, sample_dir)
        frames = load_training_sample(sample_path)

        for frame_keypoints in frames:
            canvas = np.zeros((CANVAS_HEIGHT, CANVAS_WIDTH, 3), dtype=np.uint8)
            draw_skeleton(canvas, frame_keypoints, color=color)

            cv2.putText(canvas, gesture_name.upper().replace('_', ' '),
                       (50, 100), cv2.FONT_HERSHEY_DUPLEX, 3,
                       color, 5, cv2.LINE_AA)

            out.write(canvas)

    out.release()
    print(f"✅ Demo video created: {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Visualize training data as stick figures")
    parser.add_argument("--data-dir", default="gesture_data",
                       help="Path to gesture_data directory")
    parser.add_argument("--output", default="bts_training_timelapse.mp4",
                       help="Output video file path")
    parser.add_argument("--fps", type=int, default=30,
                       help="Frames per second")
    parser.add_argument("--samples", type=int, default=10,
                       help="Samples per gesture to include")
    parser.add_argument("--gesture", type=str, default=None,
                       help="Create demo for single gesture (optional)")

    args = parser.parse_args()

    # Set random seed for reproducibility
    random.seed(42)

    if args.gesture:
        # Single gesture demo
        create_single_gesture_demo(
            args.data_dir,
            args.gesture,
            args.output,
            args.fps
        )
    else:
        # Full timelapse
        create_timelapse_video(
            args.data_dir,
            args.output,
            args.fps,
            args.samples
        )

    print("\n🎉 Done! Use this video as B-roll in your demo.")
