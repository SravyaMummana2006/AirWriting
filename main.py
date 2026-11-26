import cv2
import mediapipe as mp
import numpy as np

# Colors (BGR)
colors = [(0, 0, 255), (0, 255, 0), (255, 0, 0), (0, 255, 255), (255, 0, 255)]
color_names = ["Red", "Green", "Blue", "Yellow", "Purple"]
color_index = 0
brush_thickness = 8

# ---------------- UI Buttons ----------------
palette_y = 10
palette_height = 60
palette_spacing = 10
palette_width = 80


def draw_palette(frame):
    """Draw the top-bar color buttons and CLEAR button onto a frame."""
    for i, color in enumerate(colors):
        x = i * (palette_width + palette_spacing) + 10
        cv2.rectangle(
            frame,
            (x, palette_y),
            (x + palette_width, palette_y + palette_height),
            color,
            -1,
        )
        if i == color_index:
            cv2.rectangle(
                frame,
                (x - 2, palette_y - 2),
                (x + palette_width + 2, palette_y + palette_height + 2),
                (255, 255, 255),
                3,
            )
    clear_x = len(colors) * (palette_width + palette_spacing) + 30
    cv2.rectangle(
        frame,
        (clear_x, palette_y),
        (clear_x + 100, palette_y + palette_height),
        (50, 50, 50),
        -1,
    )
    cv2.putText(
        frame,
        "CLEAR",
        (clear_x + 10, palette_y + 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (255, 255, 255),
        2,
    )
    return frame


def check_palette_touch(x, y):
    """Check whether (x, y) falls inside a color swatch or the CLEAR button."""
    global color_index
    for i in range(len(colors)):
        px = i * (palette_width + palette_spacing) + 10
        if px <= x <= px + palette_width and palette_y <= y <= palette_y + palette_height:
            color_index = i
            return True
    clear_x = len(colors) * (palette_width + palette_spacing) + 30
    if clear_x <= x <= clear_x + 100 and palette_y <= y <= palette_y + palette_height:
        return "CLEAR"
    return False


# ---------------- Smooth line ----------------
def get_smooth_line(prev, curr, steps=5):
    """Return linearly interpolated integer points from prev to curr."""
    points = []
    dx = (curr[0] - prev[0]) / steps
    dy = (curr[1] - prev[1]) / steps
    for i in range(steps):
        points.append((int(prev[0] + dx * i), int(prev[1] + dy * i)))
    return points


def _extract_handedness_label(handedness):
    """Extract 'Left' or 'Right' label from a string or MediaPipe ClassificationList."""
    if handedness is None:
        return "Right"
    if isinstance(handedness, str):
        return handedness.strip().capitalize()
    classification = getattr(handedness, "classification", None)
    if classification:
        return str(classification[0].label).strip().capitalize()
    return "Right"


# ---------------- Finger Detection ----------------
def fingers_up(hand_landmarks, handedness="Right"):
    """Return [thumb, index, middle, ring, pinky] extension flags (1=up, 0=down).

    Thumb direction depends on MediaPipe handedness in a horizontally flipped
    (selfie-mirrored) palm-facing frame: for 'Right', thumb tip x > IP x;
    for 'Left', thumb tip x < IP x.
    """
    tips = [4, 8, 12, 16, 20]  # thumb, index, middle, ring, pinky
    label = _extract_handedness_label(handedness)
    fingers = []
    for i, tip in enumerate(tips):
        if i == 0:  # thumb
            if label == "Right":
                is_up = hand_landmarks.landmark[tip].x > hand_landmarks.landmark[tip - 1].x
            else:
                is_up = hand_landmarks.landmark[tip].x < hand_landmarks.landmark[tip - 1].x
            fingers.append(1 if is_up else 0)
        else:
            if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y:
                fingers.append(1)
            else:
                fingers.append(0)
    return fingers


def main():
    """Run the webcam air-drawing loop."""
    cap = cv2.VideoCapture(0)
    cap.set(3, 1280)  # width
    cap.set(4, 720)   # height

    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)

    canvas = np.zeros((720, 1280, 3), np.uint8)
    prev_x, prev_y = None, None

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.flip(frame, 1)  # mirror
            h, w, _ = frame.shape

            # Make display frame with semi-transparent webcam background
            alpha = 0.3  # webcam opacity
            display_frame = cv2.addWeighted(frame, alpha, canvas, 1 - alpha, 0)

            draw_palette(display_frame)

            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            result = hands.process(frame_rgb)

            if result.multi_hand_landmarks:
                hand_landmarks = result.multi_hand_landmarks[0]
                handedness = (
                    result.multi_handedness[0]
                    if getattr(result, "multi_handedness", None)
                    else "Right"
                )

                x = int(hand_landmarks.landmark[8].x * w)
                y = int(hand_landmarks.landmark[8].y * h)

                action = check_palette_touch(x, y)
                if action == "CLEAR":
                    canvas = np.zeros((720, 1280, 3), np.uint8)
                    prev_x, prev_y = None, None
                elif action:
                    prev_x, prev_y = None, None
                else:
                    fingers = fingers_up(hand_landmarks, handedness)
                    # Only draw if index finger is up and others down
                    if fingers[1] == 1 and sum(fingers) == 1:
                        if prev_x is not None and prev_y is not None:
                            points = get_smooth_line((prev_x, prev_y), (x, y), steps=10)
                            for px, py in points:
                                cv2.circle(
                                    canvas,
                                    (px, py),
                                    brush_thickness,
                                    colors[color_index],
                                    -1,
                                )
                        prev_x, prev_y = x, y
                    else:
                        prev_x, prev_y = None, None
            else:
                prev_x, prev_y = None, None

            cv2.putText(
                display_frame,
                "Air Drawing App",
                (10, 700),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (255, 255, 255),
                2,
            )

            cv2.imshow("Black Canvas Air Drawing", display_frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
    finally:
        hands.close()
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
