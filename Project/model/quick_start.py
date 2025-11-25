"""
Quick start guide for gesture recognition system
Interactive menu to guide users through the process
"""

import os
import sys


def print_header(text):
    """Print a formatted header"""
    print("\n" + "=" * 70)
    print(text.center(70))
    print("=" * 70 + "\n")


def print_section(number, title):
    """Print a section header"""
    print(f"\n{'─' * 70}")
    print(f"  Step {number}: {title}")
    print(f"{'─' * 70}\n")


def check_installation():
    """Check if dependencies are installed"""
    print("Checking installation...")

    try:
        import cv2
        import mediapipe as mp
        import tensorflow as tf
        import numpy as np
        import sklearn
        print("✓ All dependencies installed")
        return True
    except ImportError as e:
        print(f"✗ Missing dependency: {e}")
        return False


def check_data():
    """Check if training data exists"""
    if os.path.exists('gesture_data') and len(os.listdir('gesture_data')) > 0:
        return True
    return False


def check_model():
    """Check if trained model exists"""
    if os.path.exists('models/gesture_model_best.h5') or os.path.exists('models/gesture_model.h5'):
        return True
    return False


def show_menu():
    """Display main menu and get user choice"""

    print_header("GESTURE RECOGNITION SYSTEM - Quick Start")

    # Check status
    deps_installed = check_installation()
    has_data = check_data()
    has_model = check_model()

    print("Current Status:")
    print(f"  Dependencies: {'✓ Installed' if deps_installed else '✗ Not installed'}")
    print(f"  Training Data: {'✓ Collected' if has_data else '✗ Not collected'}")
    print(f"  Trained Model: {'✓ Available' if has_model else '✗ Not trained'}")

    print("\n" + "─" * 70)
    print("\nWhat would you like to do?\n")

    options = [
        ("1", "Test Installation", "Verify all dependencies are working"),
        ("2", "Test Camera & MediaPipe", "Check webcam and landmark tracking"),
        ("3", "Collect Training Data", "Record gesture sequences (~30 min)"),
        ("4", "Train Model", "Train neural network (~10-15 min)"),
        ("5", "Run Real-Time Recognition", "Test your trained model"),
        ("6", "View Project Info", "Show project structure and files"),
        ("q", "Quit", "Exit this program")
    ]

    for opt_key, opt_title, opt_desc in options:
        print(f"  [{opt_key}] {opt_title}")
        print(f"      {opt_desc}")
        print()

    choice = input("Enter your choice: ").strip().lower()
    return choice


def run_script(script_name, description):
    """Run a Python script"""
    print_section("Running", description)

    if not os.path.exists(script_name):
        print(f"✗ Error: {script_name} not found")
        input("\nPress ENTER to continue...")
        return

    print(f"Starting {script_name}...\n")
    os.system(f"{sys.executable} {script_name}")

    input("\nPress ENTER to continue...")


def show_project_info():
    """Display project information"""
    print_section("Info", "Project Structure")

    print("Files in this project:\n")

    files = [
        ("config.py", "Configuration parameters"),
        ("utils.py", "Utility functions"),
        ("test_setup.py", "Test installation"),
        ("test_camera.py", "Test MediaPipe tracking"),
        ("collect_data.py", "Collect training data"),
        ("train_model.py", "Train the model"),
        ("recognize_gestures.py", "Real-time recognition"),
        ("requirements.txt", "Python dependencies"),
        ("README.md", "Full documentation")
    ]

    for filename, description in files:
        exists = "✓" if os.path.exists(filename) else "✗"
        print(f"  {exists} {filename:25s} - {description}")

    print("\nDirectories:\n")

    dirs = [
        ("gesture_data/", "Training data storage", check_data()),
        ("models/", "Saved models", check_model()),
        ("logs/", "Training logs", os.path.exists('logs'))
    ]

    for dirname, description, exists in dirs:
        status = "✓" if exists else "✗"
        print(f"  {status} {dirname:25s} - {description}")

    print("\n" + "─" * 70)
    print("\nRecommended workflow:")
    print("  1. Run test_setup.py to verify installation")
    print("  2. Run test_camera.py to check webcam tracking")
    print("  3. Run collect_data.py to gather training data")
    print("  4. Run train_model.py to train the neural network")
    print("  5. Run recognize_gestures.py for real-time recognition")

    print("\n" + "─" * 70)
    input("\nPress ENTER to continue...")


def show_installation_guide():
    """Show installation instructions"""
    print_section("Setup", "Installation Guide")

    print("To install all dependencies:\n")
    print("1. Create virtual environment (recommended):")
    print("   python -m venv venv")
    print()
    print("2. Activate virtual environment:")
    print("   macOS/Linux: source venv/bin/activate")
    print("   Windows: venv\\Scripts\\activate")
    print()
    print("3. Install dependencies:")
    print("   pip install -r requirements.txt")
    print()
    print("4. Test installation:")
    print("   python test_setup.py")

    input("\nPress ENTER to continue...")


def main():
    """Main menu loop"""

    while True:
        os.system('clear' if os.name == 'posix' else 'cls')

        choice = show_menu()

        if choice == '1':
            run_script('test_setup.py', 'Testing Installation')

        elif choice == '2':
            run_script('test_camera.py', 'Testing Camera & MediaPipe')

        elif choice == '3':
            if not check_installation():
                print("\n⚠ Please install dependencies first (pip install -r requirements.txt)")
                input("\nPress ENTER to continue...")
                continue
            run_script('collect_data.py', 'Collecting Training Data')

        elif choice == '4':
            if not check_data():
                print("\n⚠ Please collect training data first (run collect_data.py)")
                input("\nPress ENTER to continue...")
                continue
            run_script('train_model.py', 'Training Model')

        elif choice == '5':
            if not check_model():
                print("\n⚠ Please train a model first (run train_model.py)")
                input("\nPress ENTER to continue...")
                continue
            run_script('recognize_gestures.py', 'Real-Time Recognition')

        elif choice == '6':
            show_project_info()

        elif choice == 'q':
            print("\nGoodbye!")
            break

        else:
            print("\n✗ Invalid choice. Please try again.")
            input("\nPress ENTER to continue...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user. Goodbye!")
        sys.exit(0)
