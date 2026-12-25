# 🌸 AR Flower Crown

AR Flower Crown is a real-time Augmented Reality project built using Python, OpenCV, and MediaPipe.

The project uses face and hand tracking to create an interactive flower crown effect through a webcam. Flowers are placed around the user's head and respond to movement, creating a simple AR experience.

## ✨ Features

- Real-time face tracking
- Hand tracking using MediaPipe
- Virtual flower crown placement
- Multiple flower designs and colors
- Smooth movement tracking
- Falling flower animation
- Live webcam interaction

## 🛠️ Technologies Used

- Python
- OpenCV
- MediaPipe
- NumPy

## 📁 Project Structure

```text
ARFlowerCrown/
│
├── assets/
│   ├── flower_blue.png
│   ├── flower_orange.png
│   ├── flower_pink.png
│   ├── flower_purple.png
│   ├── flower_white.png
│   └── flower_yellow.png
│
├── animations/
│   └── falling_flowers.py
│
├── flowers/
│   ├── flower.py
│   └── crown.py
│
├── models/
│   ├── hand_landmarker.task
│   └── face_landmarker.task
│
├── tracking/
│   ├── hand_tracker.py
│   ├── face_tracker.py
│   └── smoothing.py
│
├── main.py
└── README.md