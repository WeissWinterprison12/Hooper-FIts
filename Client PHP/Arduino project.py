import cv2
import serial
import time

# Import Hands and drawing utilities directly (works for latest MediaPipe)
from mediapipe.python.solutions.hands import Hands
from mediapipe.python.solutions.drawing_utils import draw_landmarks, HAND_CONNECTIONS

# === Set the correct COM port for your Arduino ===
arduino = serial.Serial('COM8', 9600, timeout=1)  # Change COM port if needed
time.sleep(2)  # Give Arduino time to initialize

# Setup MediaPipe Hands
hands = Hands(max_num_hands=1)
mp_draw = draw_landmarks

# Open webcam
cap = cv2.VideoCapture(0)  # Change 0 → 1 if laptop camera doesn't open

sent_message = None  # Avoid sending duplicate messages
last_gesture_time = 0
GESTURE_DELAY = 0.5  # seconds, to prevent flickering

while True:
    success, img = cap.read()
    if not success:
        print("ERROR: Cannot open camera")
        break

    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    result = hands.process(img_rgb)

    gesture = None

    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:
            mp_draw(img, hand_landmarks, HAND_CONNECTIONS)

            # Thumb Up → HELLO
            thumb_tip = hand_landmarks.landmark[4]
            thumb_ip = hand_landmarks.landmark[3]
            index_tip = hand_landmarks.landmark[8]

            if thumb_tip.y < thumb_ip.y and thumb_tip.y < index_tip.y:
                gesture = "HELLO"

            # Fist → GOODBYE
            elif (
                hand_landmarks.landmark[8].y > hand_landmarks.landmark[6].y and
                hand_landmarks.landmark[12].y > hand_landmarks.landmark[10].y and
                hand_landmarks.landmark[16].y > hand_landmarks.landmark[14].y and
                hand_landmarks.landmark[20].y > hand_landmarks.landmark[18].y
            ):
                gesture = "GOODBYE"

    # Send to Arduino if gesture changed and enough time passed
    current_time = time.time()
    if gesture and gesture != sent_message:
        if current_time - last_gesture_time > GESTURE_DELAY:
            arduino.write((gesture + "\n").encode())
            print("Sent to Arduino:", gesture)
            sent_message = gesture
            last_gesture_time = current_time

    # Show gesture on camera
    if gesture:
        cv2.putText(img, gesture, (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    cv2.imshow("Gesture Control", img)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
cap.release()
cv2.destroyAllWindows()
arduino.close()
