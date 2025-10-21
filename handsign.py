import cv2
import mediapipe as mp
import time
from playsound import playsound
import threading

AUDIO_FILES = {
    "LOVE": "selamat.mp3",    # 🤟
    "FIST": "berjuang.mp3",   # ✊
    "THUMB_UP": "sukses.mp3", # 👍
}

COOLDOWN = 1.5

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

def fingers_up(hand_landmarks, handedness_label):
    lm = hand_landmarks.landmark
    tips_ids = [4, 8, 12, 16, 20]
    pip_ids = [3, 6, 10, 14, 18]
    statuses = [False]*5

    for i in range(1,5):
        statuses[i] = lm[tips_ids[i]].y < lm[pip_ids[i]].y

    thumb_tip_x = lm[4].x
    thumb_ip_x = lm[3].x
    if handedness_label == "Right":
        statuses[0] = thumb_tip_x > thumb_ip_x
    else:
        statuses[0] = thumb_tip_x < thumb_ip_x

    return statuses

def detect_gesture(statuses, hand_landmarks):
    thumb, index, middle, ring, pinky = statuses

    if not any(statuses):
        return "FIST"

    if thumb and index and not middle and not ring and pinky:
        return "LOVE"

    if thumb and not index and not middle and not ring and not pinky:
        lm = hand_landmarks.landmark
        if lm[4].y < lm[2].y:
            return "THUMB_UP"

    return None

def play_sound_async(file_path):
    t = threading.Thread(target=playsound, args=(file_path,))
    t.daemon = True
    t.start()

def main():
    cap = cv2.VideoCapture(0)
    last_played = {"LOVE":0, "FIST":0, "THUMB_UP":0}

    with mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.6,
        min_tracking_confidence=0.5) as hands:

        while True:
            ret, frame = cap.read()
            if not ret:
                break
            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb)

            gesture = None
            if results.multi_hand_landmarks:
                for i, hand_landmarks in enumerate(results.multi_hand_landmarks):
                    handedness_label = "Right"
                    if results.multi_handedness:
                        try:
                            handedness_label = results.multi_handedness[i].classification[0].label
                        except:
                            pass

                    statuses = fingers_up(hand_landmarks, handedness_label)
                    gesture = detect_gesture(statuses, hand_landmarks)

                    mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                    if gesture:
                        cv2.putText(frame, gesture, (10,60), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0,255,0), 2)

                        now = time.time()
                        if now - last_played.get(gesture, 0) > COOLDOWN:
                            last_played[gesture] = now
                            play_sound_async(AUDIO_FILES[gesture])

            cv2.imshow("Hand Sign Sound (q untuk keluar)", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()