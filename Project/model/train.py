"""
GESTURE RECOGNITION TRAINING SCRIPT
====================================
This script trains an LSTM neural network to recognize gestures from temporal landmark data.

KEY CONCEPTS:
1. TEMPORAL LEARNING: LSTM processes sequences to learn motion patterns over time
2. LSTM MEMORY: Each frame updates the model's "memory" of the gesture
3. CLASSIFICATION: Model outputs probability distribution over 8 gesture classes

HOW IT WORKS:
- Input: 30 frames × 300 landmarks = shape (30, 300) per sample
- LSTM Layer 1: Learns basic motion patterns (direction, speed)
- LSTM Layer 2: Learns complex gesture signatures
- Output: 8 probabilities (one per gesture class)

USAGE:
    python train.py

The script will:
1. Load and validate training data
2. Split into train/test sets
3. Train LSTM model with early stopping
4. Save trained model and training history
5. Display accuracy metrics and loss curves
"""

import os
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from tensorflow.keras.utils import to_categorical
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout, BatchNormalization
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau, ModelCheckpoint
from tensorflow.keras.optimizers import Adam
import json
from datetime import datetime

# ============================================
# CONFIGURATION
# ============================================
# Get the directory where this script is located
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(SCRIPT_DIR, "data")

GESTURES = ['swipe_left', 'swipe_right', 'zoomin', 'zoomout',
            'point', 'pan', 'sixseven', 'none']

SEQUENCE_LENGTH = 30  # Frames per gesture
BATCH_SIZE = 16       # Samples per training batch
EPOCHS = 100          # Maximum training epochs
LEARNING_RATE = 0.001 # Initial learning rate

MODEL_NAME = os.path.join(SCRIPT_DIR, "gesture_lstm_model.keras")
HISTORY_NAME = os.path.join(SCRIPT_DIR, "training_history.json")
LABEL_ENCODER_NAME = os.path.join(SCRIPT_DIR, "label_encoder.npy")

# ============================================
# DATA LOADING & VALIDATION
# ============================================

def load_data():
    """
    Load gesture sequences from disk and validate.

    Returns:
        X: numpy array of shape (num_samples, 30, 300)
        y: list of gesture labels
        label_counts: dictionary of samples per gesture
    """
    X = []
    y = []
    label_counts = {}

    print("="*60)
    print("LOADING GESTURE DATA")
    print("="*60)

    for gesture in GESTURES:
        gesture_path = os.path.join(DATA_PATH, gesture)

        if not os.path.exists(gesture_path):
            print(f"⚠ WARNING: Missing folder for '{gesture}'")
            label_counts[gesture] = 0
            continue

        count = 0
        for file in os.listdir(gesture_path):
            if file.endswith(".npy"):
                try:
                    seq = np.load(os.path.join(gesture_path, file))

                    # Validate sequence shape
                    if seq.shape[0] != SEQUENCE_LENGTH:
                        print(f"✗ SKIP: {gesture}/{file} - Wrong length {seq.shape[0]}")
                        continue

                    if seq.shape[1] != 300:
                        print(f"✗ SKIP: {gesture}/{file} - Wrong features {seq.shape[1]}")
                        continue

                    X.append(seq)
                    y.append(gesture)
                    count += 1

                except Exception as e:
                    print(f"✗ ERROR loading {gesture}/{file}: {e}")
                    continue

        label_counts[gesture] = count
        status = "✓" if count >= 30 else "⚠" if count >= 10 else "✗"
        print(f"{status} {gesture:15} {count:3} samples")

    if len(X) == 0:
        raise ValueError("No valid gesture sequences found! Run data collection first.")

    X = np.array(X)

    print("="*60)
    print(f"Total samples loaded: {len(X)}")
    print(f"Data shape: {X.shape}")
    print(f"  - Samples: {X.shape[0]}")
    print(f"  - Sequence length: {X.shape[1]} frames")
    print(f"  - Features per frame: {X.shape[2]} landmarks")
    print("="*60 + "\n")

    return X, y, label_counts

def check_data_balance(label_counts):
    """
    Check if dataset is balanced and warn about imbalances.

    A balanced dataset is crucial for good model performance.
    If one gesture has 100 samples and another has 10,
    the model will be biased toward the over-represented class.
    """
    print("="*60)
    print("DATA BALANCE CHECK")
    print("="*60)

    counts = [c for c in label_counts.values() if c > 0]
    if not counts:
        return False

    min_count = min(counts)
    max_count = max(counts)
    ratio = max_count / min_count if min_count > 0 else float('inf')

    print(f"Min samples: {min_count}")
    print(f"Max samples: {max_count}")
    print(f"Imbalance ratio: {ratio:.2f}x")

    if ratio > 3:
        print("⚠ WARNING: Significant class imbalance detected!")
        print("  Recommendation: Collect more samples for under-represented gestures")
        print("  Target: ~equal samples for all gestures\n")
    else:
        print("✓ Dataset is reasonably balanced\n")

    if min_count < 20:
        print("⚠ WARNING: Some gestures have very few samples!")
        print("  Minimum recommended: 20 samples per gesture")
        print("  Ideal: 30-50 samples per gesture\n")
        return False

    print("="*60 + "\n")
    return True

def encode_labels(y):
    """
    Convert string labels to numerical format for training.

    Example:
        ['swipe_left', 'none', 'swipe_right']
        -> [0, 7, 1]
        -> [[1,0,0,0,0,0,0,0], [0,0,0,0,0,0,0,1], [0,1,0,0,0,0,0,0]]

    This is called "one-hot encoding" - each class becomes a binary vector.
    """
    label_encoder = LabelEncoder()
    labels_encoded = label_encoder.fit_transform(y)
    y_categorical = to_categorical(labels_encoded)

    print("="*60)
    print("LABEL ENCODING")
    print("="*60)
    for idx, cls in enumerate(label_encoder.classes_):
        print(f"  {idx}: {cls}")
    print("="*60 + "\n")

    # Save label encoder for inference
    np.save(LABEL_ENCODER_NAME, label_encoder.classes_)

    return y_categorical, label_encoder

# ============================================
# MODEL ARCHITECTURE
# ============================================

def build_model(sequence_length, num_features, num_classes):
    """
    Build LSTM model for gesture recognition.

    Architecture:
    1. LSTM Layer 1 (128 units):
       - Processes each frame sequentially
       - Learns basic motion patterns (direction, speed)
       - return_sequences=True: outputs for each timestep

    2. Dropout (30%):
       - Randomly drops connections during training
       - Prevents overfitting (memorizing training data)

    3. LSTM Layer 2 (64 units):
       - Processes output of first LSTM
       - Learns complex gesture signatures
       - return_sequences=False: single output vector

    4. Dense layers:
       - Combine learned features
       - Final layer: 8 outputs (one per gesture)
       - Softmax: converts to probabilities (sum = 1.0)
    """

    model = Sequential([
        # First LSTM layer - learns basic motion patterns
        LSTM(128,
             return_sequences=True,
             activation='tanh',
             recurrent_activation='sigmoid',
             input_shape=(sequence_length, num_features),
             name='lstm_motion_detector'),

        BatchNormalization(name='batch_norm_1'),
        Dropout(0.3, name='dropout_1'),

        # Second LSTM layer - learns gesture signatures
        LSTM(64,
             activation='tanh',
             recurrent_activation='sigmoid',
             name='lstm_gesture_recognizer'),

        BatchNormalization(name='batch_norm_2'),
        Dropout(0.3, name='dropout_2'),

        # Dense layers - classification
        Dense(64, activation='relu', name='dense_features'),
        Dropout(0.2, name='dropout_3'),
        Dense(num_classes, activation='softmax', name='output')
    ])

    # Compile with optimizer and loss function
    optimizer = Adam(learning_rate=LEARNING_RATE)
    model.compile(
        optimizer=optimizer,
        loss='categorical_crossentropy',  # Standard for multi-class classification
        metrics=['accuracy']
    )

    return model

# ============================================
# TRAINING
# ============================================

def create_callbacks():
    """
    Create training callbacks for better model training.

    Callbacks are functions called during training:

    1. EarlyStopping:
       - Monitors validation loss
       - Stops if no improvement for 15 epochs
       - Restores best weights
       - Prevents wasting time on plateaus

    2. ReduceLROnPlateau:
       - Reduces learning rate when stuck
       - Helps model fine-tune when progress slows

    3. ModelCheckpoint:
       - Saves best model during training
       - Ensures we keep the best version
    """

    early_stopping = EarlyStopping(
        monitor='val_loss',
        patience=15,
        restore_best_weights=True,
        verbose=1
    )

    reduce_lr = ReduceLROnPlateau(
        monitor='val_loss',
        factor=0.5,
        patience=5,
        min_lr=0.00001,
        verbose=1
    )

    checkpoint = ModelCheckpoint(
        MODEL_NAME,
        monitor='val_accuracy',
        save_best_only=True,
        verbose=1
    )

    return [early_stopping, reduce_lr, checkpoint]

def train_model(model, X_train, y_train, X_test, y_test):
    """
    Train the LSTM model.

    Training process:
    1. Model sees training samples in batches
    2. Makes predictions
    3. Calculates error (loss)
    4. Adjusts weights to reduce error
    5. Repeats for multiple epochs

    Validation:
    - After each epoch, tests on unseen data
    - Prevents overfitting
    - Guides early stopping
    """

    print("="*60)
    print("TRAINING MODEL")
    print("="*60)
    print(f"Training samples: {len(X_train)}")
    print(f"Testing samples: {len(X_test)}")
    print(f"Batch size: {BATCH_SIZE}")
    print(f"Max epochs: {EPOCHS}")
    print("="*60 + "\n")

    callbacks = create_callbacks()

    history = model.fit(
        X_train, y_train,
        validation_data=(X_test, y_test),
        batch_size=BATCH_SIZE,
        epochs=EPOCHS,
        callbacks=callbacks,
        verbose=1
    )

    return history

# ============================================
# EVALUATION & VISUALIZATION
# ============================================

def evaluate_model(model, X_test, y_test, label_encoder):
    """
    Evaluate model performance on test data.
    """
    print("\n" + "="*60)
    print("MODEL EVALUATION")
    print("="*60)

    loss, accuracy = model.evaluate(X_test, y_test, verbose=0)

    print(f"Test Loss: {loss:.4f}")
    print(f"Test Accuracy: {accuracy*100:.2f}%")

    # Per-class accuracy
    predictions = model.predict(X_test, verbose=0)
    pred_classes = np.argmax(predictions, axis=1)
    true_classes = np.argmax(y_test, axis=1)

    print("\nPer-Gesture Accuracy:")
    print("-" * 40)
    for i, gesture in enumerate(label_encoder.classes_):
        mask = true_classes == i
        if mask.sum() > 0:
            class_acc = (pred_classes[mask] == true_classes[mask]).mean()
            print(f"  {gesture:15} {class_acc*100:6.2f}%")

    print("="*60 + "\n")

    return loss, accuracy

def plot_training_history(history):
    """
    Visualize training progress.

    Two plots:
    1. Accuracy: Should increase over time
    2. Loss: Should decrease over time

    Gap between train and validation indicates overfitting.
    """

    plt.figure(figsize=(12, 4))

    # Accuracy plot
    plt.subplot(1, 2, 1)
    plt.plot(history.history['accuracy'], label='Train Accuracy')
    plt.plot(history.history['val_accuracy'], label='Val Accuracy')
    plt.xlabel('Epoch')
    plt.ylabel('Accuracy')
    plt.title('Model Accuracy Over Time')
    plt.legend()
    plt.grid(True)

    # Loss plot
    plt.subplot(1, 2, 2)
    plt.plot(history.history['loss'], label='Train Loss')
    plt.plot(history.history['val_loss'], label='Val Loss')
    plt.xlabel('Epoch')
    plt.ylabel('Loss')
    plt.title('Model Loss Over Time')
    plt.legend()
    plt.grid(True)

    plt.tight_layout()
    plt.savefig('training_history.png', dpi=150)
    print("✓ Saved training history plot: training_history.png\n")
    plt.show()

def save_training_info(history, label_encoder, final_accuracy):
    """Save training metadata for future reference."""

    info = {
        'timestamp': datetime.now().isoformat(),
        'gestures': label_encoder.classes_.tolist(),
        'num_classes': len(label_encoder.classes_),
        'sequence_length': SEQUENCE_LENGTH,
        'final_accuracy': float(final_accuracy),
        'epochs_trained': len(history.history['accuracy']),
        'final_train_accuracy': float(history.history['accuracy'][-1]),
        'final_val_accuracy': float(history.history['val_accuracy'][-1]),
        'final_train_loss': float(history.history['loss'][-1]),
        'final_val_loss': float(history.history['val_loss'][-1])
    }

    with open(HISTORY_NAME, 'w') as f:
        json.dump(info, f, indent=2)

    print(f"✓ Saved training info: {HISTORY_NAME}\n")

# ============================================
# MAIN TRAINING PIPELINE
# ============================================

def main():
    """Execute complete training pipeline."""

    print("\n" + "="*60)
    print("GESTURE RECOGNITION MODEL TRAINING")
    print("="*60)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60 + "\n")

    # Step 1: Load data
    X, y, label_counts = load_data()

    # Step 2: Check data quality
    if not check_data_balance(label_counts):
        print("⚠ WARNING: Dataset has quality issues")
        response = input("Continue anyway? (y/n): ")
        if response.lower() != 'y':
            print("Training cancelled. Collect more data first.")
            return

    # Step 3: Encode labels
    y_encoded, label_encoder = encode_labels(y)
    num_classes = len(label_encoder.classes_)

    # --------------------------------------------
    # CLASS WEIGHT ADJUSTMENT
    # Make the "none" class 10× heavier
    # --------------------------------------------
    from sklearn.utils.class_weight import compute_class_weight

    # Convert one-hot to integers for class weight calc
    y_int = np.argmax(y_encoded, axis=1)

    # Compute balanced weights
    class_weights = compute_class_weight(
        class_weight='balanced',
        classes=np.unique(y_int),
        y=y_int
    )

    # Convert to dict
    class_weights = {i: w for i, w in enumerate(class_weights)}

    # Identify index of "none"
    none_index = np.where(label_encoder.classes_ == "none")[0][0]

    # Increase weight of "none" by 5×
    class_weights[none_index] *= 5

    print("\nAdjusted class weights:")
    for i, w in class_weights.items():
        print(f"  {label_encoder.classes_[i]:15} -> {w:.4f}")
    print()


    # Step 4: Split data (80% train, 20% test)
    print("="*60)
    print("SPLITTING DATA")
    print("="*60)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y_encoded,
        test_size=0.2,
        shuffle=True,
        stratify=y_encoded,  # Maintain class distribution
        random_state=42
    )
    print(f"Training set: {len(X_train)} samples")
    print(f"Testing set: {len(X_test)} samples")
    print("="*60 + "\n")

    # Step 5: Build model
    print("="*60)
    print("BUILDING MODEL")
    print("="*60)
    num_features = X.shape[2]
    model = build_model(SEQUENCE_LENGTH, num_features, num_classes)
    model.summary()
    print("="*60 + "\n")

    # Step 6: Train model
    history = train_model(model, X_train, y_train, X_test, y_test)

    # Step 7: Evaluate model
    loss, accuracy = evaluate_model(model, X_test, y_test, label_encoder)

    # Step 8: Save results
    print("="*60)
    print("SAVING MODEL & RESULTS")
    print("="*60)
    model.save(MODEL_NAME)
    print(f"✓ Saved model: {MODEL_NAME}")

    save_training_info(history, label_encoder, accuracy)
    plot_training_history(history)

    print("="*60)
    print("TRAINING COMPLETE!")
    print("="*60)
    print(f"Final Accuracy: {accuracy*100:.2f}%")
    print(f"Model saved: {MODEL_NAME}")
    print("\nNext steps:")
    print("  1. Run inference script to test live gesture recognition")
    print("  2. If accuracy is low, collect more training data")
    print("  3. Integrate with presentation software")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
