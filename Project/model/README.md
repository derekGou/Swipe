# Gesture Recognition System

A real-time hand gesture recognition system using MediaPipe for landmark detection and LSTM neural networks for temporal pattern recognition.

## Overview

This system can recognize 6 different hand gestures in real-time from a webcam feed:
- **Swipe Left**: Hand moves horizontally from right to left
- **Swipe Right**: Hand moves horizontally from left to right
- **Zoom**: Hands move together or apart (pinch/expand motion)
- **Pan**: Open palm moving around the screen area
- **SixSeven**: Custom gesture
- **None**: No gesture being performed (neutral state)

## Features

- Real-time gesture recognition at 30+ FPS
- MediaPipe-based hand and pose tracking (75 landmarks)
- LSTM neural network for temporal sequence learning
- Interactive data collection interface
- Comprehensive training with visualization
- Adjustable confidence thresholds
- Gesture smoothing and cooldown to prevent false triggers
- Detailed statistics and performance metrics

## Tech Stack

- **Python 3.8-3.11**
- **MediaPipe**: Hand and pose landmark detection
- **TensorFlow/Keras**: LSTM model training and inference
- **OpenCV**: Video capture and display
- **NumPy**: Data processing
- **scikit-learn**: Dataset splitting and evaluation
- **matplotlib**: Visualization

## Project Structure

```
gesture-recognition/
├── config.py                  # Configuration parameters
├── utils.py                   # Utility functions
├── requirements.txt           # Python dependencies
├── test_setup.py             # Test installation
├── test_camera.py            # Test MediaPipe tracking
├── collect_data.py           # Data collection script
├── train_model.py            # Model training script
├── recognize_gestures.py     # Real-time recognition
├── gesture_data/             # Collected training data
├── models/                   # Trained models
└── logs/                     # Training logs
```

## Installation

### 1. Clone or Download

Download the project files to your local machine.

### 2. Create Virtual Environment

```bash
python -m venv venv

# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Test Installation

```bash
python test_setup.py
```

This will verify all dependencies are installed and your webcam is accessible.

### 5. Test MediaPipe Tracking

```bash
python test_camera.py
```

This will show your webcam feed with hand and pose landmarks. Make sure tracking works well before proceeding.

## Quick Start

### Step 1: Collect Training Data

```bash
python collect_data.py
```

**Instructions:**
- Position yourself clearly in front of the camera
- Follow the on-screen countdown
- Perform each gesture smoothly and consistently
- Collect 30-50 samples per gesture (default: 50)
- Takes about 20-30 minutes to collect all data

**Tips for good data:**
- Keep lighting consistent
- Vary your position slightly between samples
- Vary gesture speed slightly
- Make gestures clear and distinct
- For "none" gesture, just sit naturally

### Step 2: Train the Model

```bash
python train_model.py
```

**What happens:**
- Loads all collected data
- Splits into training (80%) and test (20%) sets
- Trains LSTM neural network
- Saves best model based on validation accuracy
- Generates training plots and confusion matrix
- Shows detailed performance metrics

**Expected results:**
- Training time: 5-15 minutes (depending on hardware)
- Target accuracy: >85%
- Model saved to `models/gesture_model_best.h5`

### Step 3: Real-Time Recognition

```bash
python recognize_gestures.py
```

**Controls:**
- `q` - Quit application
- `r` - Reset statistics
- `+` - Increase confidence threshold
- `-` - Decrease confidence threshold
- `s` - Print current statistics

**What you'll see:**
- Live camera feed with landmark tracking
- Current detected gesture with confidence
- Real-time FPS counter
- Gesture detection counts
- Visual feedback for new detections

## Configuration

Edit `config.py` to customize parameters:

### Data Collection
```python
SEQUENCE_LENGTH = 15      # Frames per gesture (0.5 seconds at 30fps)
NUM_SEQUENCES = 50        # Samples to collect per gesture
```

### Model Architecture
```python
LSTM_UNITS_1 = 64        # First LSTM layer size
LSTM_UNITS_2 = 64        # Second LSTM layer size
DENSE_UNITS = 32         # Dense layer size
DROPOUT_RATE = 0.2       # Dropout rate (0.0-0.5)
```

### Training
```python
EPOCHS = 100             # Maximum training epochs
BATCH_SIZE = 32          # Training batch size
LEARNING_RATE = 0.001    # Adam optimizer learning rate
```

### Recognition
```python
CONFIDENCE_THRESHOLD = 0.7    # Minimum confidence to detect gesture
SMOOTHING_WINDOW = 10         # Predictions to smooth over
GESTURE_COOLDOWN = 15         # Frames between detections
```

## How It Works

### 1. Landmark Detection (MediaPipe)
- Detects 75 body landmarks per frame:
  - 21 landmarks per hand × 2 hands = 42 points
  - 6 arm/shoulder pose landmarks = 6 points
- Each landmark has 3 values (x, y, confidence/z)
- Total: 144 values per frame

### 2. Temporal Sequences
- Groups 15 consecutive frames into a sequence
- Each sequence represents ~0.5 seconds of motion
- Captures the temporal pattern of the gesture

### 3. LSTM Neural Network
- Learns patterns in the temporal sequences
- Two LSTM layers extract motion features
- Dense layers classify the gesture
- Output: probability distribution over 6 gesture classes

### 4. Real-Time Recognition
- Maintains a sliding window of last 15 frames
- Continuously feeds sequences to the model
- Smooths predictions over multiple frames
- Uses cooldown to prevent repeated detections

## Performance Tuning

### If Recognition is Too Sensitive
- Increase `CONFIDENCE_THRESHOLD` (0.7 → 0.85)
- Increase `GESTURE_COOLDOWN` (15 → 30)
- Increase `SMOOTHING_WINDOW` (10 → 15)

### If Recognition is Missing Gestures
- Decrease `CONFIDENCE_THRESHOLD` (0.7 → 0.5)
- Decrease `SMOOTHING_WINDOW` (10 → 5)
- Collect more training data with varied examples

### If Model Accuracy is Low
- Collect more training data (50+ samples per gesture)
- Ensure gestures are performed consistently
- Make gestures more distinct from each other
- Check that lighting is good during data collection
- Increase model size (`LSTM_UNITS_1`, `LSTM_UNITS_2`)

## Troubleshooting

### "Cannot access webcam"
- Check webcam is connected and not in use
- Try changing camera index: `cv2.VideoCapture(1)` instead of `0`
- Check camera permissions in system settings

### "Model accuracy is low"
- Collect more training data
- Perform gestures more consistently
- Ensure good lighting
- Check confusion matrix to see which gestures are confused

### "Gestures not detected in real-time"
- Lower confidence threshold with `+`/`-` keys
- Check that hands are visible to camera
- Perform gestures more clearly
- Ensure lighting matches training conditions

### "ImportError" or "ModuleNotFoundError"
- Activate virtual environment
- Run `pip install -r requirements.txt`
- Check Python version (3.8-3.11)

## Advanced Usage

### Adding New Gestures

1. Edit `config.py`:
```python
GESTURES = ['swipe_left', 'swipe_right', 'zoom', 'pan', 'sixseven', 'my_new_gesture', 'none']
```

2. Collect data for new gesture:
```bash
python collect_data.py
```

3. Retrain model:
```bash
python train_model.py
```

### Using GPU Acceleration

TensorFlow will automatically use GPU if available. To verify:
```python
import tensorflow as tf
print("GPU Available:", len(tf.config.list_physical_devices('GPU')) > 0)
```

### Viewing Training Metrics with TensorBoard

```bash
tensorboard --logdir logs/fit
```

Open browser to `http://localhost:6006`

## System Requirements

### Minimum
- CPU: Dual-core 2.0 GHz
- RAM: 4 GB
- Webcam: 720p at 30fps
- OS: Windows 10, macOS 10.14, or Ubuntu 18.04

### Recommended
- CPU: Quad-core 2.5 GHz or better
- RAM: 8 GB or more
- Webcam: 1080p at 30fps
- GPU: CUDA-compatible GPU (optional, for faster training)

## Applications

This gesture recognition system can be integrated into:
- Presentation control (navigate slides without touching keyboard)
- Media playback control (play, pause, skip, volume)
- Gaming interfaces (gesture-based game controls)
- Accessibility tools (alternative input methods)
- Smart home control (contactless device control)
- Virtual/augmented reality interaction

## Citation

This project uses:
- **MediaPipe** by Google Research: https://mediapipe.dev/
- **TensorFlow** by Google: https://www.tensorflow.org/

## License

This project is provided as-is for educational and research purposes.

## Contributing

To improve the system:
1. Collect more diverse training data
2. Experiment with different model architectures
3. Add more gesture types
4. Implement gesture sequences
5. Add application integrations

## Support

For issues or questions:
1. Check the Troubleshooting section
2. Review the configuration options
3. Ensure all dependencies are installed correctly
4. Test with `test_setup.py` and `test_camera.py`
