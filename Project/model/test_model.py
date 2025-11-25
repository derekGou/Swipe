"""
Test the trained model with actual training data to verify it works
"""

import os
import numpy as np
from tensorflow.keras.models import load_model
from config import GESTURES, SEQUENCE_LENGTH, DATA_PATH, BEST_MODEL_PATH, MODEL_PATH


def load_sample_sequences():
    """Load a few sample sequences from each gesture"""

    samples = {}

    for gesture in GESTURES:
        gesture_path = os.path.join(DATA_PATH, gesture)

        if not os.path.exists(gesture_path):
            print(f"⚠ Warning: No data for {gesture}")
            continue

        # Load first sequence
        sequence_path = os.path.join(gesture_path, '0')

        if os.path.exists(sequence_path):
            window = []
            for frame_num in range(SEQUENCE_LENGTH):
                npy_path = os.path.join(sequence_path, f'{frame_num}.npy')
                if os.path.exists(npy_path):
                    keypoints = np.load(npy_path)
                    window.append(keypoints)

            if len(window) == SEQUENCE_LENGTH:
                samples[gesture] = np.array(window)
                print(f"✓ Loaded sample for {gesture}")
            else:
                print(f"✗ Incomplete sequence for {gesture}")
        else:
            print(f"✗ No sequence 0 for {gesture}")

    return samples


def main():
    """Test model with sample data"""

    print("=" * 70)
    print("MODEL TESTING - Using Training Data Samples")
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

    # Model info
    print(f"Model architecture:")
    print(f"  Input shape: {model.input_shape}")
    print(f"  Output shape: {model.output_shape}")
    print(f"  Total params: {model.count_params():,}")
    print()

    # Load samples
    print("Loading sample sequences...")
    samples = load_sample_sequences()

    if not samples:
        print("\n✗ No samples loaded. Check your data directory.")
        return

    print(f"\n✓ Loaded {len(samples)} gesture samples\n")

    # Test each sample
    print("=" * 70)
    print("TESTING MODEL PREDICTIONS")
    print("=" * 70)
    print()

    correct = 0
    total = 0

    for true_gesture, sequence in samples.items():
        # Expand dims for batch
        input_data = np.expand_dims(sequence, axis=0)

        # Predict
        predictions = model.predict(input_data, verbose=0)[0]

        # Get predicted class
        predicted_idx = np.argmax(predictions)
        predicted_gesture = GESTURES[predicted_idx]
        confidence = predictions[predicted_idx]

        # Check if correct
        is_correct = predicted_gesture == true_gesture
        if is_correct:
            correct += 1
        total += 1

        # Print result
        status = "✓" if is_correct else "✗"
        print(f"{status} True: {true_gesture:15s} | Predicted: {predicted_gesture:15s} | Confidence: {confidence:.4f}")

        # Show top 3 predictions
        top_3_indices = np.argsort(predictions)[-3:][::-1]
        print(f"   Top 3 predictions:")
        for idx in top_3_indices:
            print(f"      {GESTURES[idx]:15s}: {predictions[idx]:.4f}")
        print()

    # Summary
    print("=" * 70)
    accuracy = (correct / total * 100) if total > 0 else 0
    print(f"Accuracy on samples: {correct}/{total} = {accuracy:.1f}%")
    print("=" * 70)

    if accuracy == 100:
        print("\n✓ Model works perfectly on training samples!")
        print("\nIf real-time recognition isn't working, the issue is likely:")
        print("  1. Camera tracking quality (hands not detected properly)")
        print("  2. Confidence threshold too high")
        print("  3. Gesture performance differs from training data")
        print("\nRun 'python debug_recognition.py' to see live predictions")
    elif accuracy >= 50:
        print("\n⚠ Model works but not perfectly on training samples")
        print("Consider retraining with more data or different parameters")
    else:
        print("\n✗ Model has poor accuracy even on training samples")
        print("Something went wrong during training. Try training again.")


if __name__ == "__main__":
    main()
