# Swipe - Gesture-Controlled Presentation System

A gesture-controlled presentation tool that uses computer vision and machine learning to recognize hand gestures in real-time. Control your slides using natural hand movements instead of clickers or keyboards.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Setup Guide](#setup-guide) - **Start here for installation**
- [How to Use](#how-to-use)
- [Quick Reference](#quick-reference)
- [How It Works](#how-it-works)
- [Project Structure](#project-structure)
- [Technical Architecture](#technical-architecture)
- [Supported Gestures](#supported-gestures)
- [Documentation](#documentation)
- [Troubleshooting](#troubleshooting)
- [Team](#team)

---

## 🎯 Overview

**Swipe** is a gesture-controlled presentation system designed for controlling presentations through hand movements. Using MediaPipe for real-time hand tracking and LSTM neural networks for temporal pattern recognition, the system can identify and classify gestures with over 90% accuracy.

### Key Technologies

- **Frontend**: Next.js 15, React 19, TypeScript, Tailwind CSS
- **Computer Vision**: OpenCV + MediaPipe Holistic for hand and body tracking
- **Machine Learning**: TensorFlow/Keras LSTM networks for temporal pattern recognition
- **Real-Time Processing**: Sliding window approach for continuous gesture detection

---

## ✨ Features

- ✅ **Gesture-Controlled Navigation**: Navigate slides with hand gestures
- ✅ **Real-Time Recognition**: Detects gestures in real-time from webcam feed
- ✅ **Web-Based Interface**: Modern Next.js application with PDF viewer
- ✅ **Dual-Window Presenter Mode**: Separate presenter and audience views
- ✅ **Zoom and Pan**: Zoom into slides and pan across content
- ✅ **High Accuracy**: Achieves 90-95% accuracy with proper training data
- ✅ **Keyboard Backup Controls**: Fallback keyboard shortcuts
- ✅ **Easy Data Collection**: Interactive UI for collecting training samples

---

## 🚀 Setup Guide

Follow these steps to set up and run Swipe from scratch.

### Prerequisites

Ensure you have the following installed:

- **Node.js** 16 or higher - [Download](https://nodejs.org/)
- **Python** 3.8 or higher - [Download](https://www.python.org/downloads/)
- **pip** (Python package manager)
- **Git** - [Download](https://git-scm.com/downloads)
- **Webcam** (built-in or external, 720p or better)
- **Modern web browser** (Chrome recommended)

### Step 1: Clone the Repository

```bash
# Clone the repository
git clone <repository-url>

# Navigate to the project directory
cd project_team_22/Project
```

### Step 2: Set Up the ML Model (Python Backend)

The ML model handles gesture recognition using computer vision and LSTM neural networks.

#### 2.1 Install Python Dependencies

```bash
# Navigate to the model directory
cd model

# Install required packages
pip install -r requirements.txt
```

**For Apple Silicon (M1/M2/M3 Macs):**
```bash
pip install tensorflow-macos tensorflow-metal
```

**Verify installation:**
```bash
python -c "import cv2, mediapipe, tensorflow; print('✓ All packages installed successfully!')"
```

#### 2.2 Collect Training Data

Train the model with your own gesture data for best accuracy.

```bash
# Run the data collection script
python collect_data_selective.py
```

**Instructions:**
1. A webcam window will open showing your camera feed
2. Press number keys **1-8** to record different gestures:
   - **1**: Swipe left (hand moves right to left)
   - **2**: Swipe right (hand moves left to right)
   - **3**: Zoom in (pinch outward)
   - **4**: Zoom out (pinch inward)
   - **5**: Point (point with index finger)
   - **6**: Pan (open palm movement)
   - **7**: Custom gesture
   - **8**: None (no gesture/idle state)
3. When you press a key, you'll see a 3-second countdown
4. Perform the gesture smoothly during the countdown
5. Repeat: Collect **30-50 samples per gesture** for best results
6. Press **ESC** or **Q** to quit

**Tips for collecting good data:**
- ✓ Be consistent with your gesture movements (same speed, same motion)
- ✓ Ensure good lighting (face a window or lamp)
- ✓ Keep yourself centered in the frame, 3-5 feet from camera
- ✓ Avoid cluttered backgrounds
- ✓ Make gestures distinct from each other

#### 2.3 Train the Model

After collecting data, train the LSTM neural network:

```bash
# Train the navigation model (main gestures)
python train_model_navigation.py

# Optionally train the zoomed state model
python train_model_zoomed.py
```

**What happens during training:**
- Loads your collected gesture data from `gesture_data/` directory
- Trains an LSTM neural network (~5-10 minutes on CPU, 1-2 minutes on GPU)
- Saves the trained model as `gesture_model_navigation.h5`
- Displays training/validation accuracy and loss graphs
- **Target accuracy**: >85% validation accuracy

**Troubleshooting training:**
- If accuracy is low (<70%), collect more data (aim for 50+ samples per gesture)
- Ensure data is balanced (similar number of samples for each gesture)
- Check that gestures are performed consistently

#### 2.4 Test Gesture Recognition

Verify the model works correctly before using it in the web app:

```bash
# Run real-time gesture recognition test
python recognize_gestures_navigation.py
```

**What you'll see:**
- Webcam window opens with your live feed
- Hand landmarks displayed in real-time
- Current gesture prediction shown with confidence score
- Probability distribution for all gestures

**Testing tips:**
- Perform each gesture and verify it's recognized correctly
- Check confidence scores (should be >0.7 for good recognition)
- Press **Q** to quit

### Step 3: Set Up the Frontend (Web Application)

The frontend is a Next.js web application providing the user interface.

#### 3.1 Install Node.js Dependencies

```bash
# Navigate to the frontend directory (from project_team_22/Project)
cd frontend

# Install all dependencies
npm install
```

This installs:
- Next.js framework
- React and React DOM
- TypeScript compiler
- Tailwind CSS for styling
- PDF viewer libraries
- UI components (Shadcn)
- Testing libraries

#### 3.2 Verify Installation

```bash
# Check that all packages installed correctly
npm list --depth=0

# Should show Next.js 15.5.6, React 19.1.0, etc.
```

### Step 4: Run the Application

#### 4.1 Start the Frontend Development Server

```bash
# In the Project/frontend directory
npm run dev
```

You should see output like:
```
  ▲ Next.js 15.5.6
  - Local:        http://localhost:3000
  - Ready in 2.3s
```

#### 4.2 Access the Application

1. Open your web browser
2. Navigate to **http://localhost:3000**
3. You should see the Swipe welcome screen

#### 4.3 Start Using Swipe

Follow the on-screen setup wizard:

1. **Welcome Screen**: Click "Begin!" to start
2. **Upload PDF**: Upload a presentation file (drag-and-drop or click to browse)
3. **Test Gestures**: Allow camera access and test your gestures
4. **Begin Presentation**: Click "Begin" to enter presenter mode

**For detailed usage instructions**, see the [User Manual](docs/user_manual.md).

---

## 📖 How to Use

### Quick Usage Summary

1. **Upload a PDF presentation** on the setup screen
2. **Test your camera and gestures** to ensure everything works
3. **Click "Begin"** to enter presentation mode
4. **Two windows open:**
   - **Presentation View** (main window): Shows slides to your audience
   - **Presenter View** (popup): Your control panel with gesture camera
5. **Use gestures to control:**
   - Swipe right: Next slide
   - Swipe left: Previous slide
   - Zoom gestures: Zoom in/out
   - Pan: Navigate zoomed content
6. **Keyboard shortcuts available** as backup (arrow keys, +/- for zoom)

For complete instructions, see [User Manual](docs/user_manual.md).

## 🔬 How It Works

### The Three-Phase Pipeline

```
┌─────────────────┐      ┌──────────────┐      ┌────────────────┐
│ Data Collection │  →   │   Training   │  →   │   Inference    │
│   (model.py)    │      │  (train.py)  │      │ (inference.py) │
└─────────────────┘      └──────────────┘      └────────────────┘
```

### 1. Data Collection Phase

**Captures temporal sequences of landmarks:**

- Records **30 consecutive frames** per gesture (~1 second at 30fps)
- Extracts **300 landmark coordinates** per frame:
  - Left hand: 21 points × 4 values (x, y, z, visibility) = 84
  - Right hand: 21 points × 4 values = 84
  - Pose: 33 points × 4 values = 132
- Result: Each gesture sample is a **(30, 300)** numpy array
- Collects 30-50 samples per gesture for robust training

**Why sequences?** Motion gestures are defined by **change over time**, not static positions:

```
Swipe Right:
Frame 1:  hand_x = 0.2 (left side)
Frame 15: hand_x = 0.5 (middle)
Frame 30: hand_x = 0.8 (right side)
Pattern: x-coordinates INCREASING → "swipe_right"

Swipe Left:
Frame 1:  hand_x = 0.8 (right side)
Frame 15: hand_x = 0.5 (middle)
Frame 30: hand_x = 0.2 (left side)
Pattern: x-coordinates DECREASING → "swipe_left"
```

### 2. Training Phase

**LSTM Architecture learns temporal patterns:**

```
Input: (batch, 30 frames, 300 features)
  ↓
LSTM Layer 1 (128 units)
  - Processes each frame sequentially
  - Learns basic motion patterns (direction, speed)
  - Output: (batch, 30, 128)
  ↓
LSTM Layer 2 (64 units)
  - Combines frame-level features
  - Learns gesture signatures
  - Output: (batch, 64)
  ↓
Dense Layers (64 → 8)
  - Classifies gesture type
  - Output: (batch, 8) probabilities
```

**Training process:**
- Split data: 80% training, 20% validation
- Batch size: 16 samples
- Loss function: Categorical cross-entropy
- Optimizer: Adam (learning rate: 0.001)
- Early stopping: Halts when validation loss plateaus
- Typical training time: 5-10 minutes on CPU

**What the LSTM learns:**
- "x increasing + y stable = swipe right"
- "distance between hands expanding = zoom in"
- "single finger extended + pointing motion = point"

### 3. Inference Phase

**Sliding window for continuous recognition:**

```python
# Maintains rolling buffer of 30 frames
sequence = deque(maxlen=30)

while camera_active:
    frame = capture_frame()
    landmarks = extract_landmarks(frame)
    sequence.append(landmarks)

    if len(sequence) == 30:
        prediction = model.predict(sequence)
        # [0.02, 0.95, 0.01, ...] → "swipe_right" (95% confidence)
        display_gesture(prediction)
```

**Real-time performance:**
- Processes ~30 frames per second
- Predictions updated continuously as new frames arrive
- Smoothing applied to reduce jitter

---

## 📁 Project Structure

```
Project/
├── src/
│   └── model/
│       ├── model.py              # Data collection script
│       ├── train.py              # LSTM training pipeline
│       ├── inference.py          # Real-time recognition
│       ├── data/                 # Training data (auto-generated)
│       │   ├── swipe_left/
│       │   ├── swipe_right/
│       │   ├── zoomin/
│       │   ├── zoomout/
│       │   ├── point/
│       │   ├── pan/
│       │   ├── sixseven/
│       │   └── none/
│       ├── gesture_lstm_model.h5     # Trained model
│       ├── label_encoder.npy         # Gesture labels
│       └── training_history.png      # Accuracy/loss plots
│
├── docs/
│   ├── requirements.md           # Project requirements
│   ├── test_plan.md              # Testing strategy
│   ├── test_report.md            # Test results
│   └── charter.md                # Project charter
│
├── requirements.txt              # Python dependencies
├── QUICK_START.md                # 5-minute setup guide
├── USAGE_GUIDE.md                # Detailed documentation
└── README.md                     # This file
```

---

## 🚀 Quick Reference

### Running the Application

**Frontend (Web App):**
```bash
cd frontend
npm run dev
# Access at http://localhost:3000
```

**Testing ML Model:**
```bash
cd model
python recognize_gestures_navigation.py
```

### Production Build

```bash
# Build for production
cd frontend
npm run build

# Start production server
npm start
```

### Running Tests

```bash
# Frontend tests
cd frontend
npm test

# Linting
npm run lint

# Type checking
npx tsc --noEmit
```

For complete setup instructions, see the [Setup Guide](#setup-guide) above.

---

## 🏗️ Technical Architecture

### Data Flow

```
Camera Feed
    ↓
MediaPipe Holistic
    ↓ (extracts 75 landmark points)
Landmark Extraction (300 values/frame)
    ↓
Sequence Buffer (30 frames)
    ↓
LSTM Model
    ↓ (processes temporal patterns)
Softmax Classification (8 gesture probabilities)
    ↓
Prediction Smoothing
    ↓
Display Gesture + Confidence
```

### Model Architecture Details

```python
Sequential([
    # Layer 1: Motion Pattern Detector
    LSTM(128, return_sequences=True, input_shape=(30, 300)),
    BatchNormalization(),
    Dropout(0.3),

    # Layer 2: Gesture Signature Recognizer
    LSTM(64),
    BatchNormalization(),
    Dropout(0.3),

    # Layer 3: Feature Combiner
    Dense(64, activation='relu'),
    Dropout(0.2),

    # Layer 4: Gesture Classifier
    Dense(8, activation='softmax')
])
```

**Total Parameters:** ~500,000 trainable parameters

**Key Design Decisions:**

1. **Why LSTM?**
   - Has internal memory that processes sequences
   - Perfect for temporal patterns (motion over time)
   - Can distinguish direction (left vs right swipe)

2. **Why 30 frames?**
   - 1 second at 30fps = natural gesture duration
   - Long enough to capture full motion
   - Short enough for responsive detection

3. **Why 300 features?**
   - Captures both hands + body pose
   - Provides context (body orientation helps classification)
   - Redundancy improves robustness

---

## 🤚 Supported Gestures

| ID | Gesture | Description | Use Case |
|----|---------|-------------|----------|
| 1 | `swipe_left` | Swipe hand right → left | Previous slide |
| 2 | `swipe_right` | Swipe hand left → right | Next slide |
| 3 | `zoomin` | Pinch then pull apart | Zoom in / Enlarge |
| 4 | `zoomout` | Hands apart then together | Zoom out / Shrink |
| 5 | `point` | Point with index finger | Select / Highlight |
| 6 | `pan` | Open palm and move | Navigate / Pan view |
| 7 | `sixseven` | Custom gesture | User-defined action |
| 8 | `none` | No gesture (idle) | Neutral state |

### Adding Custom Gestures

1. Modify `GESTURES` dictionary in `model.py`
2. Collect training data for new gesture
3. Retrain model with updated dataset
4. Define action in your application

---

## 🗺️ Development Roadmap

### Phase 1: Core ML System ✅ (Current)
- [x] Data collection pipeline
- [x] LSTM model architecture
- [x] Training pipeline with validation
- [x] Real-time inference engine
- [x] Documentation

### Phase 2: Application Integration (In Progress)
- [ ] Backend API server (Flask/FastAPI)
- [ ] Frontend web interface (React/Vue)
- [ ] Presentation software integration (PowerPoint, Google Slides)
- [ ] Gesture customization UI

### Phase 3: Enhancements (Planned)
- [ ] Data augmentation (time shifting, speed variation)
- [ ] Bidirectional LSTM for improved accuracy
- [ ] Multi-hand gesture support
- [ ] Custom gesture creation from UI
- [ ] Export to TensorFlow Lite (mobile deployment)

### Phase 4: Production (Future)
- [ ] Cloud deployment
- [ ] Multi-user support
- [ ] Gesture analytics dashboard
- [ ] Mobile app (iOS/Android)
- [ ] Browser extension

---

## 📚 Documentation

### For End Users
- **[docs/user_manual.md](docs/user_manual.md)**: Simple guide for operating the web app

### For Developers
- **[QUICK_START.md](QUICK_START.md)**: Get started in 5 minutes
- **[USAGE_GUIDE.md](USAGE_GUIDE.md)**: Comprehensive technical guide
- **[DEPLOYMENT_QUICKSTART.md](DEPLOYMENT_QUICKSTART.md)**: Deploy to Vercel in 5 minutes
- **[VERCEL_DEPLOYMENT_GUIDE.md](VERCEL_DEPLOYMENT_GUIDE.md)**: Extended deployment guide

### Project Documentation
- **[docs/charter.md](docs/charter.md)**: Project charter and goals
- **[docs/requirements.md](docs/requirements.md)**: Detailed requirements
- **[docs/user_stories.md](docs/user_stories.md)**: User personas and stories
- **[docs/use_cases.md](docs/use_cases.md)**: System use cases
- **[docs/test_plan.md](docs/test_plan.md)**: Testing strategy
- **[docs/test_report.md](docs/test_report.md)**: Test results
- **[docs/domain_model.md](docs/domain_model.md)**: Domain model diagram

---

## 🛠️ Troubleshooting

### Common Issues and Solutions

#### Camera Issues

**Problem: Camera won't turn on in web app**
- Check browser permissions (Settings > Privacy > Camera)
- Ensure no other application is using the camera
- Refresh the page and allow camera access when prompted
- Try a different browser (Chrome recommended)

**Problem: Camera won't open during data collection**
```bash
# Try different camera index in Python scripts
# Edit collect_data_selective.py, change:
cv2.VideoCapture(1)  # instead of 0
```

#### Gesture Recognition Issues

**Problem: Low model accuracy (<70%)**
- Collect more training data (aim for 50+ samples per gesture)
- Be more consistent in gesture performance (same speed, same motion)
- Check data balance (equal number of samples for each gesture)
- Improve lighting and remove cluttered background
- Ensure gestures are distinct from each other

**Problem: Gestures not recognized in real-time**
- Improve lighting (face a light source, avoid backlighting)
- Move closer or farther from camera (3-5 feet is optimal)
- Make more exaggerated, deliberate gestures
- Ensure hands are clearly visible against the background
- Use keyboard shortcuts as backup

**Problem: MediaPipe not detecting hands**
- Improve lighting conditions
- Move to 3-5 feet from camera
- Ensure hands are visible against background
- Check camera permissions in browser/system
- Clean camera lens if blurry

**Problem: Model predicts "none" for everything**
- Too many "none" samples in training data
- Rebalance dataset (delete excess "none" samples)
- Collect more samples for underrepresented gestures
- Retrain the model

#### Installation Issues

**Problem: `pip install` fails**
```bash
# Update pip first
pip install --upgrade pip

# Install packages individually to identify issues
pip install opencv-python
pip install mediapipe
pip install tensorflow

# On macOS with Apple Silicon:
pip install tensorflow-macos tensorflow-metal
```

**Problem: `npm install` fails**
```bash
# Clear npm cache
npm cache clean --force

# Delete node_modules and package-lock.json
rm -rf node_modules package-lock.json

# Reinstall
npm install
```

**Problem: Port 3000 already in use**
```bash
# Kill the process on port 3000 (macOS/Linux)
lsof -ti:3000 | xargs kill -9

# Or use a different port
PORT=3001 npm run dev
```

#### Presenter Mode Issues

**Problem: Presenter window won't open**
- Check if browser is blocking pop-ups
- Allow pop-ups for localhost in browser settings
- Try clicking "Begin" again
- Check browser console for errors (F12)

**Problem: Windows not syncing**
- Ensure both windows are from the same browser
- Check BroadcastChannel API support (works in modern browsers)
- Refresh both windows
- Try closing and reopening presenter mode

---

## 🔬 Technical Details

### Performance Metrics

- **Accuracy**: 90-95% (with good training data)
- **Inference Speed**: 30 FPS on modern laptop
- **Model Size**: ~6 MB (.h5 file)
- **Training Time**: 5-10 minutes (CPU), 1-2 minutes (GPU)
- **Data Collection Time**: 30-60 minutes for full dataset

### Hardware Requirements

**Minimum:**
- CPU: Dual-core processor
- RAM: 4 GB
- Webcam: 720p, 30fps
- Storage: 500 MB

**Recommended:**
- CPU: Quad-core processor (or GPU)
- RAM: 8 GB
- Webcam: 1080p, 60fps
- Storage: 2 GB

### Dependencies

```
opencv-python>=4.8.0      # Computer vision
mediapipe>=0.10.0         # Hand/pose tracking
tensorflow>=2.13.0        # Deep learning
numpy>=1.24.0             # Numerical operations
scikit-learn>=1.3.0       # ML utilities
matplotlib>=3.7.0         # Visualization
```

---

## 🎓 Learning Resources

### Understanding the Technology

- **MediaPipe**: https://google.github.io/mediapipe/
- **LSTM Networks**: http://colah.github.io/posts/2015-08-Understanding-LSTMs/
- **TensorFlow/Keras**: https://www.tensorflow.org/tutorials
- **Gesture Recognition Survey**: Academic papers on gesture recognition techniques

### Related Projects

- MediaPipe Hands: Real-time hand tracking
- Action Recognition: Video classification with LSTMs
- Pose Estimation: Body landmark detection

---

## 👥 Team

**SE101 Project - Team 22**

*University of Waterloo*

---

## 📄 License

This project is part of an academic course requirement.

---

## 🙏 Acknowledgments

- **MediaPipe** by Google Research for hand tracking
- **TensorFlow** team for deep learning framework
- **OpenCV** community for computer vision tools
- SE101 instruction team for project guidance

---

## 📞 Support

For issues, questions, or contributions:
1. Check [USAGE_GUIDE.md](USAGE_GUIDE.md) for detailed documentation
2. Review [troubleshooting section](#troubleshooting)
3. Contact team members for assistance

---

**Last Updated**: 2025-01-16
**Version**: 1.0.0
**Status**: Active Development
