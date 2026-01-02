import cv2
import mediapipe as mp
import keyboard
import pygetwindow as gw
import time

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)

# Start video capture
cap = cv2.VideoCapture(0)

# Cooldown settings to prevent multiple rapid triggers
last_action_time = 0
cooldown = 1  # seconds

# Define the title of your browser window (adjust as needed!)
BROWSER_WINDOW_TITLE = "YouTube"  # Change if necessary (e.g., "Google Chrome", "YouTube - Brave")

def focus_browser():
    try:
        windows = gw.getWindowsWithTitle(BROWSER_WINDOW_TITLE)
        if windows:
            window = windows[0]
            window.activate()
    except Exception as e:
        print(f"Window focus error: {e}")

def detect_gesture(landmarks):
    thumb_tip = landmarks[4].y
    index_tip = landmarks[8].y
    middle_tip = landmarks[12].y
    ring_tip = landmarks[16].y
    pinky_tip = landmarks[20].y
    wrist_y = landmarks[0].y

    # Gesture conditions
    if thumb_tip < index_tip and thumb_tip < middle_tip:
        return "Play/Pause"
    elif index_tip < thumb_tip and index_tip < middle_tip:
        return "Next Track"
    elif all(tip > wrist_y for tip in [index_tip, middle_tip, ring_tip, pinky_tip]):
        return "Previous Track"
    elif index_tip < middle_tip < ring_tip:
        return "Volume Up"
    elif index_tip > middle_tip > ring_tip:
        return "Volume Down"
    else:
        return "Unknown"

def perform_action(gesture):
    focus_browser()  # Bring browser window to focus before sending key
    time.sleep(0.1)  # Small delay for window activation

    if gesture == "Play/Pause":
        keyboard.send("space")
    elif gesture == "Next Track":
        keyboard.send("right")
    elif gesture == "Previous Track":
        keyboard.send("left")
    elif gesture == "Volume Up":
        keyboard.send("volume up")
    elif gesture == "Volume Down":
        keyboard.send("volume down")

def main():
    global last_action_time
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(rgb_frame)

        gesture = "No Hand Detected"

        if result.multi_hand_landmarks:
            for hand_landmarks in result.multi_hand_landmarks:
                mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                # Gesture recognition
                lm_list = hand_landmarks.landmark
                gesture = detect_gesture(lm_list)

                # Perform action with cooldown
                if gesture != "Unknown" and (time.time() - last_action_time) > cooldown:
                    perform_action(gesture)
                    last_action_time = time.time()

        # Display gesture on screen
        cv2.putText(frame, f'Gesture: {gesture}', (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.imshow("Gesture Media Control (Auto-Focus)", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()



