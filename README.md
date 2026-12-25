# 🌸 AR Flower Crown

AR Flower Crown is a real-time Augmented Reality project developed using Python, OpenCV, and MediaPipe.

The project uses a webcam to detect the user's face and hands. Based on the face position, virtual flowers are arranged around the head to create a flower crown effect. It also includes falling flower animations to make the experience more interactive.

## Features

- Real-time face tracking
- Hand tracking
- Virtual flower crown effect
- Different flower colors and designs
- Smooth movement tracking
- Falling flower animation
- Live webcam interaction

## Technologies Used

- Python
- OpenCV – For webcam access and image processing
- MediaPipe – For face and hand tracking
- NumPy – For numerical operations

## Project Structure

```text
ARFlowerCrown/
│
├── animations/
│   └── falling_flowers.py
│
├── assets/
│   ├── flower_blue.png
│   ├── flower_orange.png
│   ├── flower_pink.png
│   ├── flower_purple.png
│   ├── flower_white.png
│   └── flower_yellow.png
│
├── flowers/
│   ├── flower.py
│   └── crown.py
│
├── models/
│   ├── face_landmarker.task
│   └── hand_landmarker.task
│
├── tracking/
│   ├── face_tracker.py
│   ├── hand_tracker.py
│   └── smoothing.py
│
├── main.py
├── requirements.txt
└── README.md
```

## Installation

1. Clone the repository:

```bash
git clone https://github.com/codebyprudhvi-web/AR-Flower-Crown.git
```

2. Open the project folder:

```bash
cd AR-Flower-Crown
```

3. Create a virtual environment:

```bash
python -m venv venv
```

4. Activate the environment (Windows):

```bash
venv\Scripts\activate
```

5. Install the required libraries:

```bash
pip install -r requirements.txt
```

6. Run the project:

```bash
python main.py
```

Make sure your webcam is connected before running the application.

## How It Works

The webcam captures live video, and MediaPipe detects the user's face and hand landmarks. The project uses the detected face position to arrange flowers around the head. OpenCV handles the image processing and displays the final result. A falling flower animation is also included.

## What I Learned

While developing this project, I learned about face and hand tracking, image processing, working with webcam input, and creating animations using Python. I also gained experience in organizing Python projects and using Git and GitHub.

## Future Improvements

- Add more flower designs and styles.
- Improve tracking performance.
- Add more AR effects.
- Add an option to capture photos and videos.

## Author

**Prudhvi Reddy**

GitHub: https://github.com/codebyprudhvi-web