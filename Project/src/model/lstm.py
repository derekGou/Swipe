import os
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from tensorflow.keras.utils import to_categorical
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.callbacks import EarlyStopping

# -----------------------------
# Configuration
# -----------------------------
DATA_PATH = "data"
GESTURES = ['swipe_left', 'swipe_right', 'zoomin', 'zoomout',
            'point', 'pan', 'sixseven', 'none']

SEQUENCE_LENGTH = 30
BATCH_SIZE = 16
EPOCHS = 80
MODEL_NAME = "gesture_lstm_model.h5"

# -----------------------------
# Load data
# -----------------------------
X, y = [], []

print("Loading gesture sequences...")

for gesture in GESTURES:
    gesture_path = os.path.join(DATA_PATH, gesture)

    if not os.path.exists(gesture_path):
        print(f"[WARNING] Missing gesture folder: {gesture_path}")
        continue

    for file in os.listdir(gesture_path):
        if file.endswith(".npy"):
            seq = np.load(os.path.join(gesture_path, file))

            # Validate shape
            if seq.shape[0] != SEQUENCE_LENGTH:
                print(f"[ERROR] Invalid sequence length in {file}: {seq.shape}")
                continue

            X.append(seq)
            y.append(gesture)

X = np.array(X)
print(f"Loaded {len(X)} samples.")

if len(X) == 0:
    raise ValueError("No gesture sequences found. Record gestures first.")

# -----------------------------
# Encode labels
# -----------------------------
label_encoder = LabelEncoder()
labels_encoded = label_encoder.fit_transform(y)
y = to_categorical(labels_encoded)

num_classes = len(np.unique(labels_encoded))

print(f"Detected {num_classes} classes:")
for idx, cls in enumerate(label_encoder.classes_):
    print(f"  {idx}: {cls}")

print("X shape:", X.shape)
print("y shape:", y.shape)

# -----------------------------
# Shuffle & split
# -----------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    shuffle=True,
    stratify=y
)

# -----------------------------
# Build LSTM Model
# -----------------------------
num_features = X.shape[2]

model = Sequential([
    LSTM(128, return_sequences=True,
         activation='tanh', recurrent_activation='sigmoid',
         input_shape=(SEQUENCE_LENGTH, num_features)),

    Dropout(0.3),

    LSTM(64,
         activation='tanh', recurrent_activation='sigmoid'),

    Dropout(0.3),

    Dense(64, activation='relu'),
    Dense(num_classes, activation='softmax')
])

model.compile(
    optimizer='adam',
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

model.summary()

# -----------------------------
# Train Model
# -----------------------------
callbacks = [
    EarlyStopping(patience=12, restore_best_weights=True, monitor='val_loss')
]

history = model.fit(
    X_train, y_train,
    validation_data=(X_test, y_test),
    batch_size=BATCH_SIZE,
    epochs=EPOCHS,
    callbacks=callbacks,
    verbose=1
)

# -----------------------------
# Save Model
# -----------------------------
model.save(MODEL_NAME)
print(f"Model saved as {MODEL_NAME}")
print("Training finished successfully.")
