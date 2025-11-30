# Quick Start Guide

Get the gesture recognition webapp running in 3 steps!

## Prerequisites

- Node.js 18+ installed
- Python 3.8+ with pip
- A trained gesture recognition model (from the parent `model` directory)
- Webcam

## Step 1: Install Dependencies

```bash
# Install Node.js dependencies
npm install

# Install Python package for model conversion
pip install tensorflowjs
```

## Step 2: Convert the Model

```bash
# Run the conversion script
python convert_model.py
```

This converts your trained Keras model (.h5) to TensorFlow.js format and saves it to `public/models/`.

**If you don't have a trained model yet:**

```bash
# Go to the model directory
cd ../model

# Train a model (follow the instructions in that directory's README)
python train_model_safe.py
```

## Step 3: Run the App

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in Chrome or Edge.

## That's It!

1. Allow camera access when prompted
2. Wait for the model to load (a few seconds)
3. Perform gestures in front of your webcam
4. See real-time detection results

## Tips for Best Results

- **Use Chrome or Edge**: Best performance and WebGL support
- **Good lighting**: Face a window or bright light
- **Clear background**: Avoid clutter behind you
- **Proper distance**: Stay 3-5 feet from the camera
- **Smooth gestures**: Perform gestures deliberately and consistently

## Controls

- **+ Conf / - Conf**: Adjust confidence threshold
- **+ Motion / - Motion**: Adjust motion sensitivity
- **Reset**: Clear statistics

## Troubleshooting

### "Failed to load model"
- Make sure you ran `python convert_model.py`
- Check that `public/models/model.json` exists

### "Cannot access webcam"
- Grant camera permissions in your browser
- Close other apps using the camera

### Gestures not detected
- Decrease motion threshold (- Motion button)
- Decrease confidence threshold (- Conf button)
- Ensure hands are visible and well-lit

### Too many false detections
- Increase motion threshold (+ Motion button)
- Increase confidence threshold (+ Conf button)

## Next Steps

Check out the full [README.md](README.md) for:
- Detailed architecture explanation
- Performance optimization tips
- Development guide
- Deployment instructions
