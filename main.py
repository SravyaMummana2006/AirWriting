import cv2
import mediapipe as mp
import numpy as np

# ---------------- Setup ----------------
cap = cv2.VideoCapture(0)
cap.set(3, 1280)  # width
cap.set(4, 720)   # height

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)

# Canvas for drawing
canvas = np.zeros((720,1280,3), np.uint8)
prev_x, prev_y = None, None

# Colors (BGR)
colors = [(0,0,255), (0,255,0), (255,0,0), (0,255,255), (255,0,255)]
color_names = ["Red", "Green", "Blue", "Yellow", "Purple"]
color_index = 0
brush_thickness = 8

# ---------------- UI Buttons ----------------
palette_y = 10
palette_height = 60
palette_spacing = 10
palette_width = 80

def draw_palette(frame):
    for i, color in enumerate(colors):
        x = i*(palette_width+palette_spacing) + 10
        cv2.rectangle(frame, (x, palette_y), 
                      (x+palette_width, palette_y+palette_height), color, -1)
        if i == color_index:
            cv2.rectangle(frame, (x-2, palette_y-2), 
                          (x+palette_width+2, palette_y+palette_height+2), (255,255,255), 3)
    # Clear button
    clear_x = len(colors)*(palette_width+palette_spacing) + 30
    cv2.rectangle(frame, (clear_x, palette_y), (clear_x+100, palette_y+palette_height), (50,50,50), -1)
    cv2.putText(frame, 'CLEAR', (clear_x+10, palette_y+40), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,255), 2)
    return frame

def check_palette_touch(x, y):
    global color_index
    for i in range(len(colors)):
        px = i*(palette_width+palette_spacing) + 10
        if px <= x <= px+palette_width and palette_y <= y <= palette_y+palette_height:
            color_index = i
            return True
    # Clear button
    clear_x = len(colors)*(palette_width+palette_spacing) + 30
    if clear_x <= x <= clear_x+100 and palette_y <= y <= palette_y+palette_height:
        return "CLEAR"
    return False

# ---------------- Smooth line ----------------
def get_smooth_line(prev, curr, steps=5):
    points = []
    dx = (curr[0]-prev[0])/steps
    dy = (curr[1]-prev[1])/steps
    for i in range(steps):
        points.append((int(prev[0]+dx*i), int(prev[1]+dy*i)))
    return points

# ---------------- Finger Detection ----------------
def fingers_up(hand_landmarks):
    tips = [4,8,12,16,20]  # thumb, index, middle, ring, pinky
    fingers = []
    for i, tip in enumerate(tips):
        if i == 0:  # thumb
            if hand_landmarks.landmark[tip].x < hand_landmarks.landmark[tip-1].x:
                fingers.append(1)
            else:
                fingers.append(0)
        else:
            if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip-2].y:
                fingers.append(1)
            else:
                fingers.append(0)
    return fingers  # list of 0/1, 1=finger up

# ---------------- Main loop ----------------
while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)  # mirror
    h, w, c = frame.shape

    # Make display frame with semi-transparent webcam background
    alpha = 0.3  # webcam opacity
    display_frame = cv2.addWeighted(frame, alpha, canvas, 1-alpha, 0)

    # Draw UI palette on display frame
    draw_palette(display_frame)

    # Hand detection
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(frame_rgb)

    if result.multi_hand_landmarks:
        hand_landmarks = result.multi_hand_landmarks[0]

        x = int(hand_landmarks.landmark[8].x * w)
        y = int(hand_landmarks.landmark[8].y * h)

        # Check palette or clear
        action = check_palette_touch(x, y)
        if action == "CLEAR":
            canvas = np.zeros((720,1280,3), np.uint8)
            prev_x, prev_y = None, None
        elif action:
            prev_x, prev_y = None, None
        else:
            fingers = fingers_up(hand_landmarks)
            # Only draw if index finger is up and others down
            if fingers[1]==1 and sum(fingers)==1:
                if prev_x is not None and prev_y is not None:
                    points = get_smooth_line((prev_x, prev_y), (x, y), steps=10)
                    for px, py in points:
                        cv2.circle(canvas, (px, py), brush_thickness, colors[color_index], -1)
                prev_x, prev_y = x, y
            else:
                prev_x, prev_y = None, None
    else:
        prev_x, prev_y = None, None

    # Display text
    cv2.putText(display_frame, 'Air Drawing App', (10,700), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,255), 2)

    cv2.imshow("Black Canvas Air Drawing", display_frame)

    key = cv2.waitKey(1) & 0xFF
    if key==ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
