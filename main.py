import cv2
import mediapipe as mp
import serial

com = 'COM10' #use the current communication channel
arduino = serial.Serial(com, 9600, timeout=1)

def text_to_command(text):
    text = text.lower()

    if text == "peace":
        return "1"
    elif text == "middle finger":
        return "2"
    elif text == "thumbs up":
        return "3"
    else: 
        return "none"
    
def send_to_arduino(data, arduinoa = arduino):
    arduinoa.write((data + "\n").encode())
    

def is_thumb_up(hand_landmarks, handedness):
    thumb_tip = hand_landmarks.landmark[mp.solutions.hands.HandLandmark.THUMB_TIP]
    thumb_ip = hand_landmarks.landmark[mp.solutions.hands.HandLandmark.THUMB_IP]
    thumb_mcp = hand_landmarks.landmark[mp.solutions.hands.HandLandmark.THUMB_MCP]
    index_tip = hand_landmarks.landmark[mp.solutions.hands.HandLandmark.INDEX_FINGER_TIP]
    middle_tip = hand_landmarks.landmark[mp.solutions.hands.HandLandmark.MIDDLE_FINGER_TIP]
    ring_tip = hand_landmarks.landmark[mp.solutions.hands.HandLandmark.RING_FINGER_TIP]
    pinky_tip = hand_landmarks.landmark[mp.solutions.hands.HandLandmark.PINKY_TIP]
    
    thumb_highest = thumb_tip.y < min(index_tip.y, middle_tip.y, ring_tip.y, pinky_tip.y)
    thumb_extended = thumb_tip.x > thumb_ip.x > thumb_mcp.x if handedness.classification[0].label == 'left' else thumb_tip.x < thumb_ip.x < thumb_mcp.x

    fingers_curled = (
        index_tip.y > hand_landmarks.landmark[mp.solutions.hands.HandLandmark.INDEX_FINGER_PIP].y and
        middle_tip.y > hand_landmarks.landmark[mp.solutions.hands.HandLandmark.MIDDLE_FINGER_PIP].y and
        ring_tip.y > hand_landmarks.landmark[mp.solutions.hands.HandLandmark.RING_FINGER_PIP].y and
        pinky_tip.y > hand_landmarks.landmark[mp.solutions.hands.HandLandmark.PINKY_PIP].y
    )
    
    return thumb_highest and thumb_extended and fingers_curled

def is_peace_sign(hand_landmarks):
    index_tip = hand_landmarks.landmark[mp.solutions.hands.HandLandmark.INDEX_FINGER_TIP]
    middle_tip = hand_landmarks.landmark[mp.solutions.hands.HandLandmark.MIDDLE_FINGER_TIP]
    ring_tip = hand_landmarks.landmark[mp.solutions.hands.HandLandmark.RING_FINGER_TIP]
    pinky_tip = hand_landmarks.landmark[mp.solutions.hands.HandLandmark.PINKY_TIP]
    
    index_pip = hand_landmarks.landmark[mp.solutions.hands.HandLandmark.INDEX_FINGER_PIP]
    middle_pip = hand_landmarks.landmark[mp.solutions.hands.HandLandmark.MIDDLE_FINGER_PIP]
    ring_pip = hand_landmarks.landmark[mp.solutions.hands.HandLandmark.RING_FINGER_PIP]
    pinky_pip = hand_landmarks.landmark[mp.solutions.hands.HandLandmark.PINKY_PIP]
    
    # index and meddle fingers exteneded mofo
    index_extended = index_tip.y < index_pip.y
    middle_extended = middle_tip.y < middle_pip.y
    
    # rinf and pinky extended
    ring_curled = ring_tip.y > ring_pip.y
    pinky_curled = pinky_tip.y > pinky_pip.y
    
    # index and midlle fingers are apart
    fingers_apart = abs(index_tip.x - middle_tip.x) > 0.03
    
    return index_extended and middle_extended and ring_curled and pinky_curled and fingers_apart

def is_middle_finger(hand_landmarks):
    middle_tip = hand_landmarks.landmark[mp.solutions.hands.HandLandmark.MIDDLE_FINGER_TIP]
    middle_pip = hand_landmarks.landmark[mp.solutions.hands.HandLandmark.MIDDLE_FINGER_PIP]
    
    index_tip = hand_landmarks.landmark[mp.solutions.hands.HandLandmark.INDEX_FINGER_TIP]
    index_pip = hand_landmarks.landmark[mp.solutions.hands.HandLandmark.INDEX_FINGER_PIP]
    
    ring_tip = hand_landmarks.landmark[mp.solutions.hands.HandLandmark.RING_FINGER_TIP]
    ring_pip = hand_landmarks.landmark[mp.solutions.hands.HandLandmark.RING_FINGER_PIP]
    
    pinky_tip = hand_landmarks.landmark[mp.solutions.hands.HandLandmark.PINKY_TIP]
    pinky_pip = hand_landmarks.landmark[mp.solutions.hands.HandLandmark.PINKY_PIP]
    
    middle_extended = middle_tip.y < middle_pip.y
    index_curled = index_tip.y > index_pip.y
    ring_curled = ring_tip.y > ring_pip.y
    pinky_curled = pinky_tip.y > pinky_pip.y
    
    return middle_extended and index_curled and ring_curled and pinky_curled

def detect_gesture(hand_landmarks, handedness):
    if is_peace_sign(hand_landmarks):
        return "PEACE"
    elif is_middle_finger(hand_landmarks):
        return "MIDDLE FINGER"
    elif is_thumb_up(hand_landmarks, handedness):
        return "THUMBS UP"
    else:
        return None

def main():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("yrror")
        return
    
    mp_hands = mp.solutions.hands
    mp_drawing = mp.solutions.drawing_utils
    
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=2,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.5
    )
    
    fps = 0
    
    print(" 'q' to fuck off")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("u")
            break
        
        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb_frame)
        
        if results.multi_hand_landmarks and results.multi_handedness:
            for hand_landmarks, handedness_info in zip(results.multi_hand_landmarks, results.multi_handedness):
                mp_drawing.draw_landmarks(
                    frame,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS,
                    mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=4),
                    mp_drawing.DrawingSpec(color=(255, 0, 0), thickness=2, circle_radius=2)
                )

                gesture = detect_gesture(hand_landmarks, handedness_info)
                handedness_label = handedness_info.classification[0].label
                
                
                if gesture:
                    h, w, _ = frame.shape
                    x_min = int(min([lm.x for lm in hand_landmarks.landmark]) * w)
                    y_min = int(min([lm.y for lm in hand_landmarks.landmark]) * h) - 20
                    
                    text = f"{gesture} ({handedness_label})"
                    cmd = text_to_command(gesture)
                    send_to_arduino(cmd)
                    font = cv2.FONT_HERSHEY_SIMPLEX
                    font_scale = 0.8
                    thickness = 2
                    (text_width, text_height), _ = cv2.getTextSize(text, font, font_scale, thickness)
                    
                    cv2.rectangle(frame, (x_min, y_min - text_height - 10), 
                                 (x_min + text_width, y_min + 10), (0, 0, 0), -1)
                    
                    cv2.putText(frame, text, (x_min, y_min), font, font_scale, 
                               (255, 255, 255), thickness, cv2.LINE_AA)
        
        cv2.imshow('project bindass', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    hands.close()

if __name__ == "__main__":
    main()