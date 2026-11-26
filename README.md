# AirWriting

A real-time webcam air-drawing application using OpenCV and MediaPipe Hands.

## What It Does

- Captures 1280x720 webcam video and flips frames horizontally for mirror-view interaction (`main.py`).
- Detects a single hand (`max_num_hands=1`, `min_detection_confidence=0.7`) using MediaPipe Hands.
- Tracks the index fingertip (landmark `8`) and classifies finger extension with `fingers_up()` using MediaPipe `multi_handedness` (`Left` / `Right`) for thumb orientation.
- **Draw mode**: Draws only when the index finger is raised and the other four fingers are down (`fingers[1] == 1 and sum(fingers) == 1`). Consecutive fingertip positions are connected with 10-step linear interpolation (`get_smooth_line`) and `cv2.circle` strokes (`brush_thickness = 8`) onto an in-memory canvas blended over the webcam feed (`alpha = 0.3`).
- **Top-bar UI buttons**: Moving the index fingertip into the top palette bar selects one of five BGR brush colors (`Red`, `Green`, `Blue`, `Yellow`, `Purple`) or clears the canvas (`CLEAR`).
- `utils.py` provides two standalone canvas helper functions (`create_canvas`, `merge_canvas`), though `main.py` runs its own inline canvas loop.

## Installation

Python 3.11 is recommended because `mediapipe==0.10.9` provides the `mp.solutions.hands` API used by `main.py`.

```bash
git clone https://github.com/SravyaMummana2006/AirWriting.git
cd AirWriting
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate
pip install -r requirements.txt
```

## How to Run

```bash
python main.py
```

- Raise only your index finger to draw; raise additional fingers or lower your index finger to pause drawing without clearing the canvas.
- Touch the top-left color boxes to switch brush colors, or touch `CLEAR` to reset the canvas.
- Press `q` to quit.

## Tests

Unit tests use synthetic landmark coordinates so they run without a webcam:

```bash
pytest -q
```

Verified locally on Python 3.11.9 (`mediapipe==0.10.9`): **3 passed** (see [docs/verification_log.md](docs/verification_log.md)).

## Project Layout

```text
AirWriting/
├── main.py                  # Webcam loop, UI palette, finger detection, linear stroke interpolation
├── utils.py                 # Standalone create_canvas and merge_canvas helpers
├── tests/
│   └── test_fingers_up.py   # Synthetic landmark unit tests for fingers_up() and get_smooth_line()
├── requirements.txt         # Pinned package versions
└── docs/
    ├── verification_log.md
    └── CHANGES_SUMMARY.md
```

## Known Limitations

- **Single hand only**: Configured with `max_num_hands=1`; two-handed gestures are not supported.
- **No quantitative evaluation**: Accuracy, latency, and stroke-tracking error have not been benchmarked against a labeled dataset.
- **Palm-facing mirrored assumption**: Thumb extension checks assume a horizontally flipped (`cv2.flip(frame, 1)`) palm-facing view; back-of-hand orientations can invert the thumb x-axis check.
- **No persistence**: Drawings live only in memory during the session and are not saved to disk.
- **API dependency**: Uses `mp.solutions.hands`, which was removed in MediaPipe 1.2+; use the pinned `mediapipe==0.10.9`.
