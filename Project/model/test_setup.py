"""
Test script to verify all dependencies are installed correctly
"""

import sys

def test_imports():
    """Test if all required packages can be imported"""

    print("Testing imports...\n")

    try:
        import cv2
        print(f"✓ OpenCV: {cv2.__version__}")
    except ImportError as e:
        print(f"✗ OpenCV: Failed to import - {e}")
        return False

    try:
        import mediapipe as mp
        print(f"✓ MediaPipe: {mp.__version__}")
    except ImportError as e:
        print(f"✗ MediaPipe: Failed to import - {e}")
        return False

    try:
        import tensorflow as tf
        print(f"✓ TensorFlow: {tf.__version__}")

        # Check for GPU
        gpus = tf.config.list_physical_devices('GPU')
        if gpus:
            print(f"  GPU(s) available: {len(gpus)}")
        else:
            print("  Running on CPU (GPU not available)")
    except ImportError as e:
        print(f"✗ TensorFlow: Failed to import - {e}")
        return False

    try:
        import numpy as np
        print(f"✓ NumPy: {np.__version__}")
    except ImportError as e:
        print(f"✗ NumPy: Failed to import - {e}")
        return False

    try:
        import sklearn
        print(f"✓ scikit-learn: {sklearn.__version__}")
    except ImportError as e:
        print(f"✗ scikit-learn: Failed to import - {e}")
        return False

    try:
        import matplotlib
        print(f"✓ matplotlib: {matplotlib.__version__}")
    except ImportError as e:
        print(f"✗ matplotlib: Failed to import - {e}")
        return False

    print("\n✓ All imports successful!")
    return True


def test_camera():
    """Test if webcam is accessible"""

    print("\nTesting camera access...")

    try:
        import cv2
        cap = cv2.VideoCapture(0)

        if not cap.isOpened():
            print("✗ Cannot access webcam")
            return False

        ret, frame = cap.read()
        cap.release()

        if ret:
            print(f"✓ Webcam accessible (Resolution: {frame.shape[1]}x{frame.shape[0]})")
            return True
        else:
            print("✗ Cannot read from webcam")
            return False

    except Exception as e:
        print(f"✗ Camera test failed - {e}")
        return False


def main():
    """Run all tests"""

    print("=" * 60)
    print("Gesture Recognition System - Setup Test")
    print("=" * 60)
    print()

    imports_ok = test_imports()
    camera_ok = test_camera()

    print("\n" + "=" * 60)

    if imports_ok and camera_ok:
        print("✓ All tests passed! System is ready.")
        print("\nNext steps:")
        print("1. Run 'python test_camera.py' to test MediaPipe tracking")
        print("2. Run 'python collect_data.py' to collect gesture data")
        print("3. Run 'python train_model.py' to train the model")
        print("4. Run 'python recognize_gestures.py' for real-time recognition")
        return 0
    else:
        print("✗ Some tests failed. Please fix the issues above.")
        print("\nTo install dependencies, run:")
        print("  pip install -r requirements.txt")
        return 1


if __name__ == "__main__":
    sys.exit(main())
