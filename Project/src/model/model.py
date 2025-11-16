import cv2, time, mediapipe as mp, numpy as np, os, keyboard

mp_holistic = mp.solutions.holistic
DATA_PATH = 'data'
gestures = {1:'swipe_left', 2:'swipe_right', 3:'zoomin', 4:'zoomout', 5:'point', 6:'pan', 7:'sixseven', 8:'none'}
sequence_length = 30

cap = cv2.VideoCapture(0)

def record_gesture(num, holistic):
    time.sleep(1)
    print(f"Recording gesture {num}")
    sequence = []
    gesture_path = os.path.join(DATA_PATH, gestures[num])
    os.makedirs(gesture_path, exist_ok=True)
    existing_files = [f for f in os.listdir(gesture_path) if f.endswith('.npy')]
    seq_nums = [int(os.path.splitext(f)[0]) for f in existing_files if os.path.splitext(f)[0].isdigit()]
    seq_num = max(seq_nums) + 1 if seq_nums else 0

    for _ in range(sequence_length):
        ret, frame = cap.read()
        results = holistic.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        lh = []
        rh = []
        pose = []

        if results.left_hand_landmarks:
            lh = [[lm.x, lm.y, lm.z, lm.visibility] for lm in results.left_hand_landmarks.landmark] # 21
        lh += [[0.0, 0.0, 0.0, 0.0]] * (21 - len(lh))
        if results.right_hand_landmarks:
            rh = [[lm.x, lm.y, lm.z, lm.visibility] for lm in results.right_hand_landmarks.landmark] # 21
        rh += [[0.0, 0.0, 0.0, 0.0]] * (21 - len(rh))
        if results.pose_landmarks:
            pose = [[lm.x, lm.y, lm.z, lm.visibility] for lm in results.pose_landmarks.landmark] # 33
        pose += [[0.0, 0.0, 0.0, 0.0]] * (33 - len(pose))

        print(len(lh))
        print(len(rh))
        print(len(pose))
        # Flatten them into one long vector
        landmarks = np.array(lh + rh + pose).flatten()
        sequence.append(landmarks)
        cv2.imshow('Data Collection', frame)
        if cv2.waitKey(10) & 0xFF == ord('q'):
            break
        
    if len(sequence) != sequence_length:
        print("Incomplete sequence, not saved.")
        return

    np.save(os.path.join(gesture_path, f'{seq_num}.npy'), np.array(sequence))
    print(f"Saved gesture {gestures[num]} #{seq_num}")

with mp_holistic.Holistic(min_detection_confidence=0.5, min_tracking_confidence=0.5) as holistic:
    print("Press keys 1-8 to record gestures, ESC to quit.")

    while True:
        ret, frame = cap.read()
        cv2.imshow('Data Collection', frame)
        if keyboard.is_pressed('1'):
            record_gesture(1, holistic)
        elif keyboard.is_pressed('2'):
            record_gesture(2, holistic)
        elif keyboard.is_pressed('3'):
            record_gesture(3, holistic)
        elif keyboard.is_pressed('4'):
            record_gesture(4, holistic)
        elif keyboard.is_pressed('5'):
            record_gesture(5, holistic)
        elif keyboard.is_pressed('6'):
            record_gesture(6, holistic)
        elif keyboard.is_pressed('7'):
            record_gesture(7, holistic)
        elif keyboard.is_pressed('8'):
            record_gesture(8, holistic)
        elif keyboard.is_pressed('esc'):
            break

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

cap.release()
cv2.destroyAllWindows()
