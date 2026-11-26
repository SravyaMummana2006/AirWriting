# AirCanvas Writing 🖌️

AirCanvas is an interactive hand-gesture-based drawing application that allows users to write or draw in the air, capturing their motions onto a digital canvas in real-time. This project uses computer vision to detect hand movements and convert them into smooth digital strokes.


## Features ✨

- Draw on a virtual canvas using hand gestures.  
- Detects hand movement without the need for a stylus.  
- Real-time display of hand gestures converted into digital strokes.  
- Clean and minimal interface without cluttering points or landmarks.  
- Works with standard webcams.  

## Demo

Run the application using:

```bash
python aircanvas.py
```
Move your hand in front of the camera to draw in real-time. Press q to quit the application.

## Installation 

Clone the repository:
```bash
git clone https://github.com/SravyaMummana2006/aircanvas.git
cd aircanvas
```
Create a virtual environment (optional but recommended):
```bash
python -m venv venv
source venv/bin/activate      # On Linux/Mac
venv\Scripts\activate         # On Windows
```
Install dependencies:
```bash
pip install -r requirements.txt
```
Dependencies include: opencv-python, mediapipe, numpy.
## usage
Run the main Python script:
```bash
python main.py
```

Allow camera access.

Move your hand in front of the camera to draw.

Press q to quit the application.

Customize brush color or thickness directly in the script if needed.
## How It Works 

Uses MediaPipe to detect hand landmarks.

Tracks the tip of the index finger as a virtual pen.

Captures movements and draws lines on a blank canvas.

Combines OpenCV windows to display both the hand and the drawing simultaneously.
## folder structure
AirWriting
├─ main.py           # Main script
├─ requirements.txt       # Python dependencies
├─ README.md              # Project description
├─ images/                # Preview images or screenshots
└─ utils/                 # Optional helper modules
## Future Enhancements 

Save drawings as images or videos.

Multiple brush colors and effects.

Gesture-based commands (erase, undo, change color).

Integration with GUI frameworks for a polished interface.

