# Gesture Recognition System - Project Overview

## Project Goal

Build an intelligent system that can watch a person through a camera and understand what hand gestures they are performing in real-time. The system should recognize specific gestures accurately enough to be used for controlling applications, presentations, or other interactive software.

## Core Concept

Instead of requiring physical input devices like keyboards or mice, users can control software through natural hand movements captured by a standard webcam. The system learns to recognize patterns in how people move their hands over short time periods.

## How It Works - High Level

### 1. **Motion Tracking**
- Camera captures video of a person
- System identifies key points on the person's body and hands (75 specific locations)
- These points include finger tips, joints, wrists, shoulders, elbows, etc.
- For each point, we track its position in 2D space (horizontal and vertical coordinates)

### 2. **Temporal Sequences**
- Rather than looking at a single frozen moment, the system captures **motion over time**
- Each gesture is represented by 15 consecutive snapshots (about half a second)
- This creates a "motion signature" - a unique pattern of how those 75 points move during the gesture
- Example: A "swipe left" shows hand points moving from right to left over the sequence

### 3. **Learning from Examples**
- Collect 30-50 examples of each gesture performed by actual people
- Each example is a sequence showing how the 75 tracked points moved during that gesture
- The system learns the common patterns that make a "swipe left" different from a "zoom"
- It learns to ignore irrelevant variations (height, speed, hand size, distance from camera)

### 4. **Pattern Recognition**
- A neural network processes these motion sequences
- It learns multi-layered patterns:
  - **Basic patterns**: "Points moving left", "Points getting closer together"
  - **Complex patterns**: "Open hand moving horizontally at moderate speed" = swipe
  - **Gesture signatures**: The complete temporal pattern that defines each gesture type

### 5. **Real-Time Classification**
- When watching a live video feed, the system:
  - Tracks the 75 body/hand points continuously
  - Buffers the last 15 frames of motion
  - Feeds this sequence to the trained neural network
  - Gets back probabilities for each gesture type
  - Outputs the most likely gesture (if confidence is high enough)

## Recognized Gestures

The system currently recognizes **6 distinct gesture classes**:

1. **Swipe Left** - Hand moves horizontally from right to left
2. **Swipe Right** - Hand moves horizontally from left to right
3. **Zoom** - Hands move together or apart (pinching or expanding motion)
4. **Pan** - Open palm moving around the screen area
5. **SixSeven** - Custom gesture for specific application needs
6. **None** - No gesture being performed (neutral state)

## Data Representation

### Input Data Structure
- **75 landmark points** tracked per frame
  - 21 points per hand (2 hands) = 42 points
  - 33 points for body pose (shoulders, elbows, hips, etc.)
- **3 values per point**: horizontal position, vertical position, detection confidence
- **Total per frame**: 75 × 3 = 225 numerical values
- **Sequence**: 15 frames × 225 values = **3,375 numbers** represent one gesture

### Why This Approach Works
- **Motion, not static poses**: Captures the *change* in positions over time
- **Distance normalization**: Adjusts for how far person is from camera
- **Temporal patterns**: Same gesture performed at different speeds still recognized
- **Multiple tracking points**: Robust even if some points are briefly obscured

## Training Process

### Data Collection
1. Person sits in front of camera
2. Presses a key to indicate which gesture they'll perform
3. System counts down briefly
4. Person performs the gesture
5. System captures the 15-frame sequence with all landmark positions
6. Repeat 30-50 times per gesture for variety

### Model Training
1. **Load Data**: All collected gesture sequences from disk
2. **Validate Quality**: Ensure sequences have correct format and enough samples
3. **Split Dataset**: 80% for training, 20% for testing
4. **Train Neural Network**:
   - Feed it thousands of gesture examples
   - Network learns to identify patterns that distinguish gestures
   - Adjusts internal parameters to minimize mistakes
   - Periodically tests on unseen data to avoid overfitting
5. **Save Trained Model**: Store the learned patterns for later use

### Quality Measures
- **Accuracy**: Percentage of gestures correctly identified
- **Per-gesture performance**: Some gestures may be easier to recognize than others
- **Confusion analysis**: Which gestures get mixed up with each other
- **Real-time testing**: Does it work well on live camera feed?

## Design Decisions

### Why 15 frames?
- Long enough to capture the motion pattern
- Short enough for responsive, real-time detection
- At 30fps, this is 0.5 seconds - natural gesture duration
- Shorter = faster response, but less motion information
- Longer = more context, but slower and requires longer gestures

### Why remove depth (Z coordinate)?
- Reduces data dimensionality by 25% (300 → 225 values)
- Simpler model, faster training
- Most gestures are defined by 2D screen-space movement
- Depth estimation from single camera is less reliable anyway
- Keeps the system focused on what matters most

### Why combine zoom in/out?
- They're fundamentally the same gesture in opposite directions
- Easier to learn one pattern with directional variation
- Reduces number of classes from 8 to 6
- Application can interpret the direction from the motion details if needed

### Why temporal sequences instead of single frames?
- **Critical insight**: Gestures are defined by *motion*, not static hand shapes
- A hand in mid-swipe looks the same whether swiping left or right
- Only the sequence of positions reveals the direction
- Temporal learning is essential for gesture recognition

## Challenges & Solutions

### Challenge: Camera distance variation
**Solution**: Normalize all positions relative to hand size (wrist to fingertip distance)

### Challenge: Different gesture speeds
**Solution**: Neural network learns patterns across varying speeds during training

### Challenge: Partial occlusion (hand briefly off-screen)
**Solution**: Track multiple points; system robust to brief missing data

### Challenge: False positives (detecting gestures when none performed)
**Solution**: Include "none" class in training; use confidence thresholds

### Challenge: Data imbalance (more samples of some gestures)
**Solution**: Apply class weights during training to balance importance

## Success Criteria

A successful system should:
- ✅ Recognize gestures with >85% accuracy on test data
- ✅ Respond in real-time (<100ms latency)
- ✅ Work across different users without retraining
- ✅ Handle varying lighting conditions
- ✅ Minimize false positives (not detect gestures that aren't being performed)
- ✅ Be usable for actual application control (presentations, media, etc.)

## Future Enhancements

Potential improvements:
- **More gestures**: Expand vocabulary (rotate, click, grab, etc.)
- **Two-hand gestures**: Coordinated movements with both hands
- **Continuous recognition**: Detect sequences of gestures
- **User adaptation**: Fine-tune model for individual users
- **Context awareness**: Different gesture sets for different applications
- **Confidence feedback**: Visual indicator of recognition certainty

## Applications

This gesture recognition system can be used for:
- **Presentation control**: Navigate slides without touching keyboard
- **Media playback**: Play, pause, skip, volume control
- **Gaming interfaces**: Gesture-based game controls
- **Accessibility tools**: Alternative input method for users with limited mobility
- **Smart home control**: Contactless device control
- **Virtual/augmented reality**: Natural interaction without controllers
