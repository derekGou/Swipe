# Gesture Recognition Web App

Real-time gesture recognition webapp using MediaPipe Holistic for hand tracking and TensorFlow.js for gesture classification.

## Features

- **Real-time Detection**: Recognizes gestures instantly using webcam
- **6 Gesture Classes**: swipe_left, swipe_right, zoom, pan, sixseven, none
- **Motion Detection**: Only detects gestures when there's actual hand movement (reduces false positives)
- **Smooth UI**: Modern, responsive interface with live statistics
- **Adjustable Thresholds**: Fine-tune confidence and motion thresholds on the fly
- **Performance Optimized**: Runs at 30+ FPS in browser

## Setup Instructions

### 1. Install Dependencies

```bash
npm install
```

### 2. Convert the Trained Model

The webapp needs the trained Keras model (.h5) converted to TensorFlow.js format.

First, install tensorflowjs Python package:

```bash
pip install tensorflowjs
```

Then run the conversion script:

```bash
# From the gesture-recognition-webapp directory
python convert_model.py
```

This will:
- Load the trained model from `../model/models/gesture_model_best.h5`
- Convert it to TensorFlow.js format
- Save it to `public/models/`

**Manual Conversion (Alternative):**

If the script doesn't work, you can manually convert:

```bash
# Navigate to where your trained model is
cd ../model

# Convert the model
tensorflowjs_converter \
    --input_format keras \
    models/gesture_model_best.h5 \
    ../gesture-recognition-webapp/public/models
```

### 3. Run the Development Server

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

## Usage

1. **Allow Camera Access**: The browser will ask for webcam permission
2. **Wait for Initialization**: Model and MediaPipe will load (takes a few seconds)
3. **Perform Gestures**: Move your hands in front of the camera
4. **See Results**: Detected gestures appear in the top-left panel

### Controls

- **+ Conf / - Conf**: Adjust confidence threshold (higher = more strict)
- **+ Motion / - Motion**: Adjust motion threshold (higher = less sensitive)
- **Reset**: Clear statistics and reset counters

### Gesture Guide

| Gesture | How to Perform |
|---------|----------------|
| **swipe_left** | Swipe hand from right to left |
| **swipe_right** | Swipe hand from left to right |
| **zoom** | Pinch and spread hands |
| **pan** | Open palm, move around |
| **sixseven** | Move hand up and down |
| **none** | Stand still (no movement) |

## Project Structure

```
gesture-recognition-webapp/
├── app/
│   ├── page.tsx              # Main page
│   ├── layout.tsx            # Root layout
│   └── globals.css           # Global styles
├── components/
│   └── GestureDetector.tsx   # Main gesture detection component
├── hooks/
│   └── useGestureRecognition.ts  # Gesture recognition logic
├── lib/
│   ├── types.ts              # TypeScript types and config
│   └── keypoints.ts          # Keypoint extraction and motion detection
├── public/
│   └── models/               # TensorFlow.js model files (after conversion)
│       ├── model.json
│       └── group1-shard*.bin
└── convert_model.py          # Model conversion script
```

## How It Works

### 1. Hand Tracking (MediaPipe Holistic)

- Uses MediaPipe Holistic to detect and track:
  - Pose landmarks (arms and shoulders)
  - Left hand landmarks (21 points)
  - Right hand landmarks (21 points)
- Extracts 144 features per frame:
  - 6 arm/shoulder points × 3 coords = 18 features
  - 21 left hand points × 3 coords = 63 features
  - 21 right hand points × 3 coords = 63 features

### 2. Gesture Recognition (TensorFlow.js)

- Collects sequences of 15 frames
- Runs LSTM model to classify the sequence
- Applies smoothing over 5 predictions for stability
- Uses motion validation to prevent false positives

### 3. Motion Detection

- Calculates frame-to-frame movement
- Requires minimum motion threshold to detect gestures
- Validates motion direction matches gesture type:
  - Swipe gestures → horizontal motion
  - Sixseven → vertical motion
  - Zoom/pan → general motion

## Performance Tips

1. **Good Lighting**: Face a window or use good lighting
2. **Clear Background**: Avoid cluttered backgrounds
3. **Proper Distance**: Stay 3-5 feet from camera
4. **Smooth Movements**: Perform gestures consistently
5. **Chrome/Edge**: Use Chrome or Edge for best performance

## Troubleshooting

### Model Loading Error

**Problem**: "Failed to load gesture recognition model"

**Solution**:
1. Ensure you've converted the model using `convert_model.py`
2. Check that `public/models/model.json` exists
3. Verify the model was trained (run `train_model_safe.py` in the parent model directory)

### Camera Not Working

**Problem**: "Cannot access webcam"

**Solution**:
1. Grant camera permissions in your browser
2. Close other apps using the camera
3. Try a different browser
4. Check browser console for specific errors

### Low FPS

**Problem**: App runs slowly

**Solution**:
1. Close other browser tabs/apps
2. Use Chrome or Edge (better WebGL support)
3. Reduce browser window size
4. Check GPU acceleration is enabled in browser settings

### Too Many False Detections

**Problem**: Detects gestures when you're not moving

**Solution**:
1. Increase motion threshold (use + Motion button)
2. Increase confidence threshold (use + Conf button)
3. Ensure good lighting conditions

### Gestures Not Detected

**Problem**: Gestures aren't being recognized

**Solution**:
1. Decrease motion threshold (use - Motion button)
2. Decrease confidence threshold (use - Conf button)
3. Ensure hands are visible in frame
4. Perform gestures more deliberately
5. Check if model was trained well (>85% accuracy)

## Development

### Build for Production

```bash
npm run build
```

### Run Production Build

```bash
npm start
```

### Type Checking

```bash
npx tsc --noEmit
```

### Linting

```bash
npm run lint
```

## Browser Compatibility

- ✅ Chrome 90+
- ✅ Edge 90+
- ✅ Safari 14+ (may have reduced performance)
- ✅ Firefox 88+ (may have reduced performance)

**Recommended**: Chrome or Edge for best performance and WebGL support.

## Technologies Used

- **Next.js 15**: React framework with App Router
- **TypeScript**: Type-safe development
- **TailwindCSS**: Utility-first styling
- **MediaPipe Tasks Vision**: Hand and pose tracking
- **TensorFlow.js**: In-browser machine learning
- **React Hooks**: State management and side effects

## License

This project is part of the SE101 course project.

## Credits

- MediaPipe by Google
- TensorFlow.js by Google
- Next.js by Vercel
