"""
Model training script for gesture recognition
Trains an LSTM neural network on collected gesture data
"""

import os
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.metrics import confusion_matrix, classification_report
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.callbacks import TensorBoard, EarlyStopping, ModelCheckpoint
from tensorflow.keras.utils import to_categorical

from config import (
    GESTURES, SEQUENCE_LENGTH, DATA_PATH, NUM_FEATURES, NUM_CLASSES,
    LSTM_UNITS_1, LSTM_UNITS_2, DENSE_UNITS, DROPOUT_RATE,
    EPOCHS, BATCH_SIZE, LEARNING_RATE, TEST_SPLIT,
    MODEL_PATH, BEST_MODEL_PATH
)
from utils import create_label_map


def load_dataset():
    """
    Load all collected gesture data from disk

    Returns:
        X: numpy array of shape (num_samples, SEQUENCE_LENGTH, NUM_FEATURES)
        y: numpy array of shape (num_samples, NUM_CLASSES) - one-hot encoded labels
        label_map: dictionary mapping gesture names to integer labels
    """

    print("Loading dataset...")

    sequences = []
    labels = []
    label_map = create_label_map(GESTURES)

    for gesture in GESTURES:
        gesture_path = os.path.join(DATA_PATH, gesture)

        if not os.path.exists(gesture_path):
            print(f"  ⚠ Warning: No data found for gesture '{gesture}'")
            continue

        sequence_dirs = [d for d in os.listdir(gesture_path)
                        if os.path.isdir(os.path.join(gesture_path, d))]

        for sequence_dir in sequence_dirs:
            sequence_path = os.path.join(gesture_path, sequence_dir)
            window = []

            # Load all frames in sequence
            for frame_num in range(SEQUENCE_LENGTH):
                npy_path = os.path.join(sequence_path, f'{frame_num}.npy')

                if os.path.exists(npy_path):
                    keypoints = np.load(npy_path)
                    window.append(keypoints)
                else:
                    print(f"  ⚠ Missing frame: {npy_path}")
                    break

            # Only use complete sequences
            if len(window) == SEQUENCE_LENGTH:
                sequences.append(window)
                labels.append(label_map[gesture])

        print(f"  ✓ Loaded {len([l for l in labels if l == label_map[gesture]])} sequences for '{gesture}'")

    # Convert to numpy arrays
    X = np.array(sequences)
    y = to_categorical(labels, num_classes=NUM_CLASSES).astype(int)

    print(f"\n✓ Dataset loaded:")
    print(f"  Total sequences: {len(X)}")
    print(f"  Input shape: {X.shape}")
    print(f"  Output shape: {y.shape}")

    return X, y, label_map


def build_model():
    """
    Build LSTM model for gesture recognition

    Returns:
        Compiled Keras model
    """

    print("\nBuilding model...")

    model = Sequential([
        # First LSTM layer - learns basic motion patterns
        LSTM(LSTM_UNITS_1, return_sequences=True, activation='relu',
             input_shape=(SEQUENCE_LENGTH, NUM_FEATURES)),
        Dropout(DROPOUT_RATE),

        # Second LSTM layer - learns complex patterns
        LSTM(LSTM_UNITS_2, return_sequences=False, activation='relu'),
        Dropout(DROPOUT_RATE),

        # Dense layers for classification
        Dense(DENSE_UNITS, activation='relu'),
        Dropout(DROPOUT_RATE),

        # Output layer - probability for each gesture
        Dense(NUM_CLASSES, activation='softmax')
    ])

    # Compile model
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
    """
    Plot training and validation metrics

    Args:
        history: Keras training history object
        save_path: Path to save the plot
    """

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # Accuracy plot
    axes[0].plot(history.history['categorical_accuracy'], label='Train Accuracy', linewidth=2)
    axes[0].plot(history.history['val_categorical_accuracy'], label='Val Accuracy', linewidth=2)
    axes[0].set_title('Model Accuracy', fontsize=14, fontweight='bold')
    axes[0].set_xlabel('Epoch', fontsize=12)
    axes[0].set_ylabel('Accuracy', fontsize=12)
    axes[0].legend(fontsize=11)
    axes[0].grid(True, alpha=0.3)

    # Loss plot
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


def plot_confusion_matrix(y_true, y_pred, save_path='confusion_matrix.png'):
    """
    Plot confusion matrix

    Args:
        y_true: True labels (integer class indices)
        y_pred: Predicted labels (integer class indices)
        save_path: Path to save the plot
    """

    cm = confusion_matrix(y_true, y_pred)

    fig, ax = plt.subplots(figsize=(10, 8))

    im = ax.imshow(cm, interpolation='nearest', cmap=plt.cm.Blues)
    ax.figure.colorbar(im, ax=ax)

    ax.set(xticks=np.arange(cm.shape[1]),
           yticks=np.arange(cm.shape[0]),
           xticklabels=GESTURES,
           yticklabels=GESTURES,
           title='Confusion Matrix',
           ylabel='True label',
           xlabel='Predicted label')

    plt.setp(ax.get_xticklabels(), rotation=45, ha="right", rotation_mode="anchor")

    # Add text annotations
    thresh = cm.max() / 2.
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            ax.text(j, i, format(cm[i, j], 'd'),
                   ha="center", va="center",
                   color="white" if cm[i, j] > thresh else "black",
                   fontsize=12, fontweight='bold')

    fig.tight_layout()
    plt.savefig(save_path, dpi=150)
    print(f"✓ Confusion matrix saved: {save_path}")

    plt.show()


def evaluate_model(model, X_test, y_test):
    """
    Evaluate model performance on test set

    Args:
        model: Trained Keras model
        X_test: Test input data
        y_test: Test labels (one-hot encoded)
    """

    print("\n" + "=" * 70)
    print("MODEL EVALUATION")
    print("=" * 70)

    # Predict on test set
    y_pred = model.predict(X_test, verbose=0)
    y_pred_classes = np.argmax(y_pred, axis=1)
    y_test_classes = np.argmax(y_test, axis=1)

    # Overall accuracy
    test_loss, test_accuracy = model.evaluate(X_test, y_test, verbose=0)
    print(f"\nTest Loss: {test_loss:.4f}")
    print(f"Test Accuracy: {test_accuracy * 100:.2f}%")

    # Classification report
    print("\n" + "-" * 70)
    print("CLASSIFICATION REPORT")
    print("-" * 70)
    print(classification_report(y_test_classes, y_pred_classes,
                                target_names=GESTURES,
                                digits=4))

    # Confusion matrix
    print("-" * 70)
    print("CONFUSION MATRIX")
    print("-" * 70)
    cm = confusion_matrix(y_test_classes, y_pred_classes)
    print(cm)

    # Per-class accuracy
    print("\n" + "-" * 70)
    print("PER-CLASS ACCURACY")
    print("-" * 70)
    for i, gesture in enumerate(GESTURES):
        class_mask = y_test_classes == i
        class_accuracy = np.mean(y_pred_classes[class_mask] == i) if class_mask.any() else 0
        print(f"  {gesture:15s}: {class_accuracy * 100:6.2f}%")

    # Plot visualizations
    plot_confusion_matrix(y_test_classes, y_pred_classes)

    return test_accuracy


def main():
    """Main training pipeline"""

    print("=" * 70)
    print("GESTURE RECOGNITION MODEL TRAINING")
    print("=" * 70)
    print()

    # Check if data exists
    if not os.path.exists(DATA_PATH):
        print(f"✗ Error: Data directory '{DATA_PATH}' not found")
        print("\nPlease run 'python collect_data.py' first to collect training data")
        return

    # Load dataset
    try:
        X, y, label_map = load_dataset()
    except Exception as e:
        print(f"\n✗ Error loading dataset: {e}")
        return

    if len(X) == 0:
        print("\n✗ Error: No data loaded")
        print("\nPlease run 'python collect_data.py' to collect training data")
        return

    # Check minimum samples
    min_samples = 10
    if len(X) < min_samples:
        print(f"\n⚠ Warning: Very few samples ({len(X)}). Recommend at least {min_samples * len(GESTURES)}")
        response = input("Continue anyway? (y/n): ")
        if response.lower() != 'y':
            return

    # Split dataset
    print("\nSplitting dataset...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=TEST_SPLIT, random_state=42, stratify=np.argmax(y, axis=1)
    )

    print(f"  Training samples: {len(X_train)}")
    print(f"  Test samples: {len(X_test)}")

    # Build model
    model = build_model()

    # Create callbacks
    print("\nSetting up training callbacks...")

    log_dir = os.path.join('logs', 'fit')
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

    # Train model
    print("\n" + "=" * 70)
    print("TRAINING")
    print("=" * 70)
    print(f"Epochs: {EPOCHS}")
    print(f"Batch size: {BATCH_SIZE}")
    print(f"Learning rate: {LEARNING_RATE}")
    print()

    history = model.fit(
        X_train, y_train,
        validation_data=(X_test, y_test),
        epochs=EPOCHS,
        batch_size=BATCH_SIZE,
        callbacks=[tb_callback, early_stop, checkpoint],
        verbose=1
    )

    # Save final model
    model.save(MODEL_PATH)
    print(f"\n✓ Model saved: {MODEL_PATH}")
    print(f"✓ Best model saved: {BEST_MODEL_PATH}")

    # Plot training history
    plot_training_history(history)

    # Evaluate model
    test_accuracy = evaluate_model(model, X_test, y_test)

    # Final summary
    print("\n" + "=" * 70)
    print("TRAINING COMPLETE")
    print("=" * 70)
    print(f"✓ Final test accuracy: {test_accuracy * 100:.2f}%")

    if test_accuracy >= 0.85:
        print("✓ Excellent! Model meets target accuracy (≥85%)")
    elif test_accuracy >= 0.70:
        print("⚠ Good, but could be better. Consider collecting more data")
    else:
        print("⚠ Low accuracy. Recommendations:")
        print("  - Collect more training data")
        print("  - Ensure gestures are performed consistently")
        print("  - Check if gestures are too similar")

    print(f"\nModel saved at: {MODEL_PATH}")
    print(f"Best model saved at: {BEST_MODEL_PATH}")
    print("\nNext step: Run 'python recognize_gestures.py' for real-time recognition")

    # Show TensorBoard command
    print("\nTo view training metrics in TensorBoard, run:")
    print(f"  tensorboard --logdir {log_dir}")


if __name__ == "__main__":
    main()
