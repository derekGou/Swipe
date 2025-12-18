"""
Configuration file for gesture recognition system
"""

# Gesture classes
GESTURES = ['swipe_left', 'swipe_right', 'zoom', 'pan', 'sixseven', 'none']

# Dual-model gesture classes
GESTURES_NAVIGATION = ['swipe_left', 'swipe_right', 'zoom', 'sixseven', 'none']
GESTURES_ZOOMED = ['pan', 'zoom', 'none']

# Data collection parameters
SEQUENCE_LENGTH = 15  # Number of frames per gesture sequence
NUM_SEQUENCES = 50    # Number of sequences to collect per gesture
DATA_PATH = 'gesture_data'

# Model parameters
NUM_FEATURES = 144    # Features per frame (hands + arms only)
NUM_CLASSES = len(GESTURES)
NUM_CLASSES_NAVIGATION = len(GESTURES_NAVIGATION)
NUM_CLASSES_ZOOMED = len(GESTURES_ZOOMED)
LSTM_UNITS_1 = 64
LSTM_UNITS_2 = 64
DENSE_UNITS = 32
DROPOUT_RATE = 0.2

# Training parameters
EPOCHS = 100
BATCH_SIZE = 32
LEARNING_RATE = 0.001
TEST_SPLIT = 0.2
VALIDATION_SPLIT = 0.1

# Model paths
MODEL_PATH = 'models/gesture_model.h5'
BEST_MODEL_PATH = 'models/gesture_model_best.h5'

# Dual-model paths
MODEL_PATH_NAVIGATION = 'models/gesture_model_navigation.h5'
BEST_MODEL_PATH_NAVIGATION = 'models/gesture_model_navigation_best.h5'
MODEL_PATH_ZOOMED = 'models/gesture_model_zoomed.h5'
BEST_MODEL_PATH_ZOOMED = 'models/gesture_model_zoomed_best.h5'

# MediaPipe parameters
MIN_DETECTION_CONFIDENCE = 0.5
MIN_TRACKING_CONFIDENCE = 0.5

# Real-time recognition parameters
CONFIDENCE_THRESHOLD = 0.4  # Lowered from 0.7 - try this first!
SMOOTHING_WINDOW = 5         # Reduced from 10 for faster response
GESTURE_COOLDOWN = 10        # Reduced from 15 for more detections

# Pose landmark indices for arms and shoulders
ARM_POSE_INDICES = [11, 12, 13, 14, 15, 16]
# 11, 12: left and right shoulder
# 13, 14: left and right elbow
# 15, 16: left and right wrist
