# Naruto Hand Effects

A real-time webcam application that detects your hands and creates Naruto-inspired visual energy effects using MediaPipe and OpenCV.

## Features

- **Right Hand**: Displays a blue Rasengan-like energy sphere centered around the right palm
- **Left Hand**: Displays a blue/white Chidori-like lightning energy effect centered around the left palm
- **Both Hands**: Displays a supernatural black flame energy effect between the hands when both are detected
- **Real-time Tracking**: Effects follow your hands smoothly as they move
- **Gesture Recognition**: 
  - Open hand -> normal effect
  - Fist -> stronger/larger effect
- **Performance Optimized**: Targets approximately 30 FPS
- **Cross-platform**: Works on Windows, macOS, and Linux

## Requirements

- Python 3.7+
- OpenCV
- MediaPipe
- NumPy

## Installation

1. **Clone or download this repository**

2. **Activate the virtual environment** (Windows PowerShell):
   ```
   .\.venv\Scripts\Activate.ps1
   ```

3. **Install dependencies**:
   ```
   pip install -r requirements.txt
   ```

   Or directly use the virtual environment's Python:
   ```
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

## Usage

1. **Activate the virtual environment** (if not already activated):
   ```
   .\.venv\Scripts\Activate.ps1
   ```

2. **Run the application**:
   ```
   .\.venv\Scripts\python.exe main.py
   ```

   Or if activation is disabled:
   ```
   .\.venv\Scripts\python.exe main.py
   ```

3. **Controls**:
   - Show your right hand to see the Rasengan effect
   - Show your left hand to see the Chidori effect
   - Show both hands to see the Black Flame interaction effect
   - Press 'Q' to quit the application

## How It Works

### Hand Detection
The application uses MediaPipe's Hand Landmarker API (the modern Tasks API) to detect hand landmarks in real-time from your webcam feed.

### Effect Rendering
- **Rasengan Effect**: Procedurally generated animated energy sphere with multiple concentric layers, rotating spiral patterns, and particle effects
- **Chidori Effect**: Procedurally generated lightning effect with branching bolts, central energy core, sparks, and flickering animation
- **Black Flame Effect**: Supernatural dark energy effect that appears between both hands, featuring organic curling flames, dark purple/red energy edges, rising smoke, and depth through multiple transparency layers

### Hand Mapping
Because the webcam feed is mirrored by default, the application accounts for this to ensure that:
- Your physical right hand triggers the Rasengan effect
- Your physical left hand triggers the Chidori effect
- Both hands together trigger the Black Flame effect

This behavior can be adjusted by setting `MIRROR_CAMERA = False` in `main.py` if needed.

### Model Download
The application automatically downloads the required MediaPipe Hand Landmarker model (`hand_landmarker.task`) to the `models/` directory on first run.

## Project Structure

```
naruto-hand-effects/
│
├── .venv/                    # Virtual environment
│
├── main.py                   # Main application entry point
│
├── requirements.txt          # Python dependencies
│
├── models/                   # MediaPipe model files
│   └── hand_landmarker.task  # Hand landmark detection model
│
├── effects/                  # Visual effect implementations
│   ├── __init__.py
│   ├── rasengan.py           # Rasengan effect
│   ├── chidori.py            # Chidori effect
│   └── black_flame.py        # Black Flame effect (both hands interaction)
│
├── utils/                    # Utility functions
│   ├── __init__.py
│   └── hand_utils.py         # Hand detection, palm calculation, smoothing, gesture recognition
│
�└�└── README.md                 # This file
```

## MediaPipe Model Information

The application uses MediaPipe's Hand Landmarker model which:
- Detects up to 2 hands
- Provides 21 hand landmarks per hand
- Includes handedness classification (left/right)
- Is optimized for real-time performance

The model is automatically downloaded from:
https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task

## Troubleshooting

### Webcam Not Opening
- Ensure your webcam is connected and not being used by another application
- Try changing `cv2.VideoCapture(0)` to `cv2.VideoCapture(1)` or other indices in `main.py` if you have multiple cameras

### Model Download Failure
- Check your internet connection
- The models directory should be writable
- You can manually download the model from the URL above and place it in `models/hand_landmarker.task`

### Poor Performance
- Close other applications that might be using your camera or CPU
- The application targets ~30 FPS but actual performance depends on your hardware

### Effects Not Aligned with Hands
- Try adjusting the `MIRROR_CAMERA` setting in `main.py`
- Ensure good lighting for optimal hand detection

## License

This project is for educational and entertainment purposes only.

## Acknowledgments

- MediaPipe by Google for hand tracking capabilities
- OpenCV for computer vision functions
- NumPy for numerical operations
- Inspired by the Naruto anime series