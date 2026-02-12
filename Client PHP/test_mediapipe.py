import mediapipe as mp

hands = mp.solutions.hands.Hands(max_num_hands=1)
print("Mediapipe Hands loaded successfully!")
