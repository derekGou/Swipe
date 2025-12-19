"""
Training script for navigation gesture model (5 gestures)
Trains model for use when NOT zoomed in: swipe_left, swipe_right, zoom, sixseven, none
"""

import os
import shutil
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
from sklearn.model_selection import train_test_split
from sklearn.metrics import confusion_matrix, classification_report
from sklearn.utils.class_weight import compute_class_weight
import tensorflow as tf
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.callbacks import TensorBoard, EarlyStopping, ModelCheckpoint
from tensorflow.keras.utils import to_categorical

from config import (
    GESTURES_NAVIGATION as GESTURES, SEQUENCE_LENGTH, DATA_PATH, NUM_FEATURES, NUM_CLASSES_NAVIGATION as NUM_CLASSES,
    LSTM_UNITS_1, LSTM_UNITS_2, DENSE_UNITS, DROPOUT_RATE,
    EPOCHS, BATCH_SIZE, LEARNING_RATE, TEST_SPLIT,
    MODEL_PATH_NAVIGATION as MODEL_PATH, BEST_MODEL_PATH_NAVIGATION as BEST_MODEL_PATH
)
from utils import create_label_map


def backup_existing_models():
    """
    Backup existing models with timestamp

    Returns:
        str: Backup directory path or None if no models exist
    """

    if not os.path.exists(BEST_MODEL_PATH) and not os.path.exists(MODEL_PATH):
        print("No existing models to backup")
        return None

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = os.path.join('models', f'backup_{timestamp}')
    os.makedirs(backup_dir, exist_ok=True)

    backed_up = []

    if os.path.exists(BEST_MODEL_PATH):
        backup_path = os.path.join(backup_dir, 'gesture_model_navigation_best.h5')
        shutil.copy2(BEST_MODEL_PATH, backup_path)
        backed_up.append('gesture_model_navigation_best.h5')

    if os.path.exists(MODEL_PATH):
        backup_path = os.path.join(backup_dir, 'gesture_model_navigation.h5')
        shutil.copy2(MODEL_PATH, backup_path)
        backed_up.append('gesture_model_navigation.h5')

    if backed_up:
        print(f"✓ Backed up models to: {backup_dir}")
        for filename in backed_up:
            print(f"  - {filename}")
        return backup_dir

    return None


def load_dataset():
    """Load all collected gesture data from disk"""

    print("Loading dataset...")

    sequences = []
    labels = []
    label_map = create_label_map(GESTURES)

    gesture_counts = {}

    for gesture in GESTURES:
        gesture_path = os.path.join(DATA_PATH, gesture)

        if not os.path.exists(gesture_path):
            print(f"  ⚠ Warning: No data found for gesture '{gesture}'")
            gesture_counts[gesture] = 0
            continue

        sequence_dirs = [d for d in os.listdir(gesture_path)
                        if os.path.isdir(os.path.join(gesture_path, d))]

        for sequence_dir in sequence_dirs:
            sequence_path = os.path.join(gesture_path, sequence_dir)
            window = []

            for frame_num in range(SEQUENCE_LENGTH):
                npy_path = os.path.join(sequence_path, f'{frame_num}.npy')

                if os.path.exists(npy_path):
                    keypoints = np.load(npy_path)
                    window.append(keypoints)
                else:
                    break

            if len(window) == SEQUENCE_LENGTH:
                sequences.append(window)
                labels.append(label_map[gesture])

        count = len([l for l in labels if l == label_map[gesture]])
        gesture_counts[gesture] = count
        print(f"  ✓ Loaded {count} sequences for '{gesture}'")

    X = np.array(sequences)
    y = to_categorical(labels, num_classes=NUM_CLASSES).astype(int)

    print(f"\n✓ Dataset loaded:")
    print(f"  Total sequences: {len(X)}")
    print(f"  Input shape: {X.shape}")
    print(f"  Output shape: {y.shape}")

    return X, y, label_map, gesture_counts


def build_model():
    """Build LSTM model for gesture recognition"""

    print("\nBuilding model...")

    model = Sequential([
        LSTM(LSTM_UNITS_1, return_sequences=True, activation='relu',
             input_shape=(SEQUENCE_LENGTH, NUM_FEATURES)),
        Dropout(DROPOUT_RATE),

        LSTM(LSTM_UNITS_2, return_sequences=False, activation='relu'),
        Dropout(DROPOUT_RATE),

        Dense(DENSE_UNITS, activation='relu'),
        Dropout(DROPOUT_RATE),

        Dense(NUM_CLASSES, activation='softmax')
    ])

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=LEARNING_RATE),
        loss='categorical_crossentropy',
        metrics=['categorical_accuracy']
    )

    print("✓ Model built successfully")
    print("\nModel architecture:")
    model.summary()

    return model


def plot_training_history(history, save_path='training_history.png'):
    """Plot training and validation metrics"""

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    axes[0].plot(history.history['categorical_accuracy'], label='Train Accuracy', linewidth=2)
    axes[0].plot(history.history['val_categorical_accuracy'], label='Val Accuracy', linewidth=2)
    axes[0].set_title('Model Accuracy', fontsize=14, fontweight='bold')
    axes[0].set_xlabel('Epoch', fontsize=12)
    axes[0].set_ylabel('Accuracy', fontsize=12)
    axes[0].legend(fontsize=11)
    axes[0].grid(True, alpha=0.3)

    axes[1].plot(history.history['loss'], label='Train Loss', linewidth=2)
    axes[1].plot(history.history['val_loss'], label='Val Loss', linewidth=2)
    axes[1].set_title('Model Loss', fontsize=14, fontweight='bold')
    axes[1].set_xlabel('Epoch', fontsize=12)
    axes[1].set_ylabel('Loss', fontsize=12)
    axes[1].legend(fontsize=11)
    axes[1].grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    print(f"\n✓ Training history plot saved: {save_path}")

    plt.show()


def evaluate_model(model, X_test, y_test):
    """Evaluate model performance on test set"""

    print("\n" + "=" * 70)
    print("MODEL EVALUATION")
    print("=" * 70)

    y_pred = model.predict(X_test, verbose=0)
    y_pred_classes = np.argmax(y_pred, axis=1)
    y_test_classes = np.argmax(y_test, axis=1)

    test_loss, test_accuracy = model.evaluate(X_test, y_test, verbose=0)
    print(f"\nTest Loss: {test_loss:.4f}")
    print(f"Test Accuracy: {test_accuracy * 100:.2f}%")

    print("\n" + "-" * 70)
    print("CLASSIFICATION REPORT")
    print("-" * 70)
    print(classification_report(y_test_classes, y_pred_classes,
                                labels=list(range(NUM_CLASSES)),
                                target_names=GESTURES,
                                digits=4,
                                zero_division=0))

    print("-" * 70)
    print("PER-CLASS ACCURACY")
    print("-" * 70)
    for i, gesture in enumerate(GESTURES):
        class_mask = y_test_classes == i
        class_accuracy = np.mean(y_pred_classes[class_mask] == i) if class_mask.any() else 0
        print(f"  {gesture:15s}: {class_accuracy * 100:6.2f}%")

    return test_accuracy


def compare_with_old_model(X_test, y_test, backup_dir):
    """Compare new model with backed up model"""

    if not backup_dir:
        return

    old_model_path = os.path.join(backup_dir, 'gesture_model_best.h5')

    if not os.path.exists(old_model_path):
        return

    print("\n" + "=" * 70)
    print("COMPARISON WITH OLD MODEL")
    print("=" * 70)

    try:
        old_model = load_model(old_model_path)
        old_loss, old_accuracy = old_model.evaluate(X_test, y_test, verbose=0)

        new_model = load_model(BEST_MODEL_PATH)
        new_loss, new_accuracy = new_model.evaluate(X_test, y_test, verbose=0)

        print(f"\nOld model accuracy: {old_accuracy * 100:.2f}%")
        print(f"New model accuracy: {new_accuracy * 100:.2f}%")

        diff = (new_accuracy - old_accuracy) * 100

        if diff > 0:
            print(f"\n✓ Improvement: +{diff:.2f}%")
        elif diff < 0:
            print(f"\n⚠ Regression: {diff:.2f}%")
            print(f"  Old model might be better. Backup available at: {backup_dir}")
        else:
            print(f"\n= No change in accuracy")

    except Exception as e:
        print(f"Could not compare models: {e}")


def main():
    """Main training pipeline with safety features"""

    print("=" * 70)
    print("SAFE GESTURE RECOGNITION MODEL TRAINING")
    print("=" * 70)
    print()

    # Check if data exists
    if not os.path.exists(DATA_PATH):
        print(f"✗ Error: Data directory '{DATA_PATH}' not found")
        print("\nPlease run 'python collect_data_selective.py' first")
        return

    # Backup existing models
    print("Checking for existing models...")
    backup_dir = backup_existing_models()

    if backup_dir:
        print("\n✓ Your old models are safe!")
        response = input("\nContinue with training? (y/n): ")
        if response.lower() != 'y':
            print("Cancelled")
            return

    print()

    # Load dataset
    try:
        X, y, label_map, gesture_counts = load_dataset()
    except Exception as e:
        print(f"\n✗ Error loading dataset: {e}")
        return

    if len(X) == 0:
        print("\n✗ Error: No data loaded")
        print("\nPlease run 'python collect_data_selective.py' to collect data")
        return

    # Check data balance
    print("\n" + "-" * 70)
    print("DATA BALANCE CHECK")
    print("-" * 70)

    min_count = min(gesture_counts.values())
    max_count = max(gesture_counts.values())

    for gesture, count in gesture_counts.items():
        status = "✓" if count >= 30 else "⚠"
        print(f"  {status} {gesture:15s}: {count:3d} sequences")

    if min_count < 20:
        print(f"\n⚠ Warning: Some gestures have very few samples (min: {min_count})")
        print("  Recommend at least 30 samples per gesture for good accuracy")

    if max_count / min_count > 3 if min_count > 0 else False:
        print(f"\n⚠ Warning: Data imbalance detected")
        print(f"  Max samples: {max_count}, Min samples: {min_count}")
        print("  Consider collecting more data for underrepresented gestures")

    # Split dataset
    print("\n" + "-" * 70)
    print("Splitting dataset...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=TEST_SPLIT, random_state=42, stratify=np.argmax(y, axis=1)
    )

    print(f"  Training samples: {len(X_train)}")
    print(f"  Test samples: {len(X_test)}")

    # Build model
    model = build_model()

    # Setup callbacks
    print("\nSetting up training callbacks...")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_dir = os.path.join('logs', 'fit', timestamp)
    os.makedirs(log_dir, exist_ok=True)
    os.makedirs('models', exist_ok=True)

    tb_callback = TensorBoard(log_dir=log_dir, histogram_freq=1)

    early_stop = EarlyStopping(
        monitor='val_loss',
        patience=20,
        restore_best_weights=True,
        verbose=1
    )

    checkpoint = ModelCheckpoint(
        BEST_MODEL_PATH,
        monitor='val_categorical_accuracy',
        save_best_only=True,
        mode='max',
        verbose=1
    )

    print("  ✓ TensorBoard logging enabled")
    print("  ✓ Early stopping enabled (patience=20)")
    print("  ✓ Model checkpointing enabled")

    # Compute balanced class weights to handle data imbalance
    y_train_classes = np.argmax(y_train, axis=1)
    unique_classes = np.unique(y_train_classes)

    # Calculate balanced weights based on sample counts
    class_weights_array = compute_class_weight(
        class_weight='balanced',
        classes=unique_classes,
        y=y_train_classes
    )

    # Convert to dictionary
    class_weights = {int(cls): weight for cls, weight in zip(unique_classes, class_weights_array)}

    # Apply additional boost to "none" to reduce false positives
    none_index = GESTURES.index('none') if 'none' in GESTURES else None
    none_boost = 1.5  # Extra 50% boost on top of balanced weight

    if none_index is not None and none_index in class_weights:
        original_weight = class_weights[none_index]
        class_weights[none_index] *= none_boost
        print(f"\n💡 'none' weight: {original_weight:.2f} (balanced) × {none_boost} (boost) = {class_weights[none_index]:.2f}")

    # Reduce "sixseven" weight to make it less dominant
    sixseven_index = GESTURES.index('sixseven') if 'sixseven' in GESTURES else None
    if sixseven_index is not None and sixseven_index in class_weights:
        original_weight = class_weights[sixseven_index]
        class_weights[sixseven_index] = 0.45  # Reduce to 0.45
        print(f"💡 'sixseven' weight: {original_weight:.2f} (balanced) → 0.45 (reduced)")

    # Fill in any missing classes with 1.0
    for i in range(NUM_CLASSES):
        if i not in class_weights:
            class_weights[i] = 1.0

    print("\n" + "-" * 70)
    print("CLASS WEIGHTS (auto-balanced + adjustments)")
    print("-" * 70)
    for i, gesture in enumerate(GESTURES):
        weight = class_weights.get(i, 1.0)
        if gesture == 'none' and none_index is not None and none_index in class_weights:
            print(f"  {gesture:15s}: {weight:.2f} ⬆️ (balanced + {none_boost}x boost)")
        elif gesture == 'sixseven' and sixseven_index is not None and sixseven_index in class_weights:
            print(f"  {gesture:15s}: {weight:.2f} ⬇️ (reduced to prevent dominance)")
        else:
            print(f"  {gesture:15s}: {weight:.2f} (balanced)")
    print("\nℹ️  Weights: 'none' boosted to reduce false positives, 'sixseven' reduced to 0.45")

    # Train model
    print("\n" + "=" * 70)
    print("TRAINING")
    print("=" * 70)
    print(f"Epochs: {EPOCHS}")
    print(f"Batch size: {BATCH_SIZE}")
    print(f"Learning rate: {LEARNING_RATE}")
    print()

    response = input("Start training? (y/n): ")
    if response.lower() != 'y':
        print("Cancelled")
        return

    history = model.fit(
        X_train, y_train,
        validation_data=(X_test, y_test),
        epochs=EPOCHS,
        batch_size=BATCH_SIZE,
        callbacks=[tb_callback, early_stop, checkpoint],
        class_weight=class_weights,  # Apply class weights
        verbose=1
    )

    # Save final model
    model.save(MODEL_PATH)
    print(f"\n✓ Model saved: {MODEL_PATH}")
    print(f"✓ Best model saved: {BEST_MODEL_PATH}")

    # Plot training history
    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    plot_path = f'training_history_{timestamp_str}.png'
    plot_training_history(history, plot_path)

    # Also save as latest
    plot_training_history(history, 'training_history.png')

    # Evaluate model
    test_accuracy = evaluate_model(model, X_test, y_test)

    # Compare with old model if exists
    if backup_dir:
        compare_with_old_model(X_test, y_test, backup_dir)

    # Final summary
    print("\n" + "=" * 70)
    print("TRAINING COMPLETE")
    print("=" * 70)
    print(f"✓ Final test accuracy: {test_accuracy * 100:.2f}%")

    if backup_dir:
        print(f"\n✓ Old models backed up to: {backup_dir}")
        print("  You can restore them if needed")

    print(f"\n✓ New model saved: {BEST_MODEL_PATH}")
    print("\nNext step: Run 'python recognize_gestures_fixed.py' to test it!")


if __name__ == "__main__":
    main()
