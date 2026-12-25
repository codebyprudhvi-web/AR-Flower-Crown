import cv2
import time
import math
import random

from tracking.hand_tracker import HandTracker
from tracking.face_tracker import FaceTracker
from tracking.smoothing import LandmarkSmoother

from flowers.flower import Flower
from flowers.crown import Crown

from animations.falling_flowers import FallingFlower


# ============================================================
# PERFORMANCE SETTINGS
# ============================================================

# 960x540 gives much better performance than 1280x720.
CAMERA_WIDTH = 960
CAMERA_HEIGHT = 540

HAND_MODEL = "models/hand_landmarker.task"
FACE_MODEL = "models/face_landmarker.task"

# Number of flowers in crown.
FLOWER_COUNT = 28

# Draw hand skeleton?
# True = nice visual tracking.
# False = slightly faster.
SHOW_HAND_SKELETON = False


# ============================================================
# HAND CONNECTIONS
# ============================================================

CONNECTIONS = [

    # Thumb
    (0, 1),
    (1, 2),
    (2, 3),
    (3, 4),

    # Index
    (0, 5),
    (5, 6),
    (6, 7),
    (7, 8),

    # Middle
    (0, 9),
    (9, 10),
    (10, 11),
    (11, 12),

    # Ring
    (0, 13),
    (13, 14),
    (14, 15),
    (15, 16),

    # Pinky
    (0, 17),
    (17, 18),
    (18, 19),
    (19, 20),

    # Palm
    (5, 9),
    (9, 13),
    (13, 17)
]


# ============================================================
# CREATE TRACKERS
# ============================================================

print("Starting hand tracker...")

hand_tracker = HandTracker(
    model_path=HAND_MODEL,
    max_hands=2
)

print("Starting face tracker...")

face_tracker = FaceTracker(
    model_path=FACE_MODEL
)

hand_smoother = LandmarkSmoother(
    smoothing_factor=0.35
)


# ============================================================
# CREATE CROWN
# ============================================================

crown = Crown(
    flower_count=FLOWER_COUNT
)


# ============================================================
# CREATE FLOWERS
# ============================================================

flowers = []

for data in crown.get_flowers():

    flowers.append(
        Flower(
            x=0,
            y=0,
            size=data["size"],
            flower_type=data["type"],
            rotation=data["rotation"]
        )
    )


# ============================================================
# FALLING FLOWERS
# ============================================================

falling_flowers = []


# ============================================================
# APPLICATION STATE
# ============================================================

crown_released = False

release_timer = 0

release_cooldown = 0


# ============================================================
# CAMERA
# ============================================================

cap = cv2.VideoCapture(0)

cap.set(
    cv2.CAP_PROP_FRAME_WIDTH,
    CAMERA_WIDTH
)

cap.set(
    cv2.CAP_PROP_FRAME_HEIGHT,
    CAMERA_HEIGHT
)

# Reduce camera buffering.
cap.set(
    cv2.CAP_PROP_BUFFERSIZE,
    1
)


if not cap.isOpened():

    print(
        "ERROR: Could not open webcam."
    )

    hand_tracker.close()
    face_tracker.close()

    raise SystemExit


# ============================================================
# FPS
# ============================================================

previous_time = time.time()

fps = 0.0


# ============================================================
# DISTANCE
# ============================================================

def distance(p1, p2):

    return math.sqrt(

        (
            p1[0] - p2[0]
        ) ** 2

        +

        (
            p1[1] - p2[1]
        ) ** 2

    )


# ============================================================
# COUNT OPEN FINGERS
# ============================================================

def count_open_fingers(landmarks):

    open_count = 0

    fingers = [

        (8, 6),
        (12, 10),
        (16, 14),
        (20, 18)

    ]

    wrist = landmarks[0]

    wrist_point = (
        wrist[0],
        wrist[1]
    )

    for tip, pip in fingers:

        tip_point = (
            landmarks[tip][0],
            landmarks[tip][1]
        )

        pip_point = (
            landmarks[pip][0],
            landmarks[pip][1]
        )

        tip_distance = distance(
            tip_point,
            wrist_point
        )

        pip_distance = distance(
            pip_point,
            wrist_point
        )

        if tip_distance > pip_distance:

            open_count += 1

    # Thumb
    thumb_tip = (
        landmarks[4][0],
        landmarks[4][1]
    )

    thumb_joint = (
        landmarks[3][0],
        landmarks[3][1]
    )

    thumb_tip_distance = distance(
        thumb_tip,
        wrist_point
    )

    thumb_joint_distance = distance(
        thumb_joint,
        wrist_point
    )

    if thumb_tip_distance > thumb_joint_distance:

        open_count += 1

    return open_count


# ============================================================
# GESTURES
# ============================================================

def is_open_hand(landmarks):

    return count_open_fingers(
        landmarks
    ) >= 4


def is_closed_hand(landmarks):

    return count_open_fingers(
        landmarks
    ) <= 1


# ============================================================
# FACE DATA
# ============================================================

def get_face_data(
    result,
    width,
    height
):

    if not result.face_landmarks:

        return None

    landmarks = result.face_landmarks[0]

    forehead = landmarks[10]

    chin = landmarks[152]

    left_side = landmarks[234]

    right_side = landmarks[454]

    forehead_x = (
        forehead.x * width
    )

    forehead_y = (
        forehead.y * height
    )

    chin_x = (
        chin.x * width
    )

    chin_y = (
        chin.y * height
    )

    left_x = (
        left_side.x * width
    )

    left_y = (
        left_side.y * height
    )

    right_x = (
        right_side.x * width
    )

    right_y = (
        right_side.y * height
    )

    center_x = (
        left_x + right_x
    ) / 2

    center_y = (
        forehead_y + chin_y
    ) / 2

    face_width = abs(
        right_x - left_x
    )

    face_height = abs(
        chin_y - forehead_y
    )

    dx = (
        right_x - left_x
    )

    dy = (
        right_y - left_y
    )

    angle = math.degrees(
        math.atan2(
            dy,
            dx
        )
    )

    return {

        "center_x": center_x,

        "center_y": center_y,

        "width": face_width,

        "height": face_height,

        "angle": angle
    }


# ============================================================
# RELEASE CROWN
# ============================================================

def release_crown():

    global falling_flowers

    falling_flowers = []

    crown_flowers = crown.get_flowers()

    for data in crown_flowers:

        falling = FallingFlower(

            x=data["x"],

            y=data["y"],

            size=data["draw_size"],

            flower_type=data["type"],

            rotation=data["draw_rotation"]
        )

        direction_x = (
            data["x"]
            -
            crown.center_x
        )

        direction_y = (
            data["y"]
            -
            crown.center_y
        )

        distance_from_center = math.sqrt(

            direction_x ** 2
            +
            direction_y ** 2
        )

        if distance_from_center > 1:

            falling.velocity_x += (

                direction_x
                /
                distance_from_center
                *
                random.uniform(
                    1.0,
                    3.5
                )
            )

            falling.velocity_y += (

                direction_y
                /
                distance_from_center
                *
                random.uniform(
                    0.5,
                    2.0
                )
            )

        falling.velocity_y -= random.uniform(
            1.0,
            3.0
        )

        falling_flowers.append(
            falling
        )


# ============================================================
# DRAW FALLING FLOWERS
# ============================================================

def draw_falling_flowers(frame):

    alive = []

    for falling in falling_flowers:

        falling.update(
            frame.shape[1],
            frame.shape[0]
        )

        if falling.is_alive(
            frame.shape[0]
        ):

            # Create Flower only once for each
            # falling object.
            #
            # Store it directly on FallingFlower.
            if not hasattr(
                falling,
                "renderer"
            ):

                falling.renderer = Flower(

                    x=falling.x,

                    y=falling.y,

                    size=falling.size,

                    flower_type=falling.flower_type,

                    rotation=falling.rotation
                )

            renderer = falling.renderer

            renderer.x = falling.x
            renderer.y = falling.y
            renderer.size = falling.size
            renderer.rotation = falling.rotation

            renderer.draw(
                frame
            )

            alive.append(
                falling
            )

    return alive


# ============================================================
# HAND DRAWING
# ============================================================

def draw_hand(
    frame,
    smoothed
):

    for start, end in CONNECTIONS:

        x1 = int(
            smoothed[start][0]
            *
            frame.shape[1]
        )

        y1 = int(
            smoothed[start][1]
            *
            frame.shape[0]
        )

        x2 = int(
            smoothed[end][0]
            *
            frame.shape[1]
        )

        y2 = int(
            smoothed[end][1]
            *
            frame.shape[0]
        )

        # Main line
        cv2.line(
            frame,
            (x1, y1),
            (x2, y2),
            (255, 180, 240),
            2,
            cv2.LINE_AA
        )

    # Landmarks
    for point in smoothed:

        x = int(
            point[0]
            *
            frame.shape[1]
        )

        y = int(
            point[1]
            *
            frame.shape[0]
        )

        cv2.circle(
            frame,
            (x, y),
            3,
            (255, 255, 255),
            -1,
            cv2.LINE_AA
        )


# ============================================================
# MAIN LOOP
# ============================================================

print("")
print("==============================")
print(" AR FLOWER CROWN")
print("==============================")
print("Camera:", CAMERA_WIDTH, "x", CAMERA_HEIGHT)
print("Flowers:", FLOWER_COUNT)
print("Press Q to quit.")
print("")


while True:

    success, frame = cap.read()

    if not success:

        print(
            "ERROR: Could not read webcam frame."
        )

        break

    # --------------------------------------------------------
    # Mirror camera
    # --------------------------------------------------------

    frame = cv2.flip(
        frame,
        1
    )

    frame_height, frame_width = (
        frame.shape[:2]
    )

    # ========================================================
    # FACE TRACKING
    # ========================================================

    face_result = face_tracker.process(
        frame
    )

    face_data = get_face_data(

        face_result,

        frame_width,

        frame_height
    )

    # ========================================================
    # HAND TRACKING
    # ========================================================

    hand_result = hand_tracker.process(
        frame
    )

    left_hand = None
    right_hand = None

    smoothed_hands = []

    open_states = []
    closed_states = []

    # ========================================================
    # PROCESS HANDS
    # ========================================================

    if hand_result.hand_landmarks:

        for hand_index, landmarks in enumerate(
            hand_result.hand_landmarks
        ):

            smoothed = hand_smoother.smooth(

                hand_index,

                landmarks
            )

            smoothed_hands.append(
                smoothed
            )

            open_states.append(
                is_open_hand(
                    smoothed
                )
            )

            closed_states.append(
                is_closed_hand(
                    smoothed
                )
            )

            wrist = smoothed[0]

            wrist_x = (
                wrist[0]
                *
                frame_width
            )

            wrist_y = (
                wrist[1]
                *
                frame_height
            )

            # Screen-side classification
            if wrist_x < frame_width / 2:

                left_hand = (
                    wrist_x,
                    wrist_y
                )

            else:

                right_hand = (
                    wrist_x,
                    wrist_y
                )

            # Optional hand skeleton
            if SHOW_HAND_SKELETON:

                draw_hand(
                    frame,
                    smoothed
                )

    # ========================================================
    # GESTURE STATE
    # ========================================================

    both_open = (

        len(open_states) == 2

        and

        all(open_states)
    )

    both_closed = (

        len(closed_states) == 2

        and

        all(closed_states)
    )

    # ========================================================
    # RELEASE COOLDOWN
    # ========================================================

    if release_cooldown > 0:

        release_cooldown -= 1

    # ========================================================
    # RELEASE GESTURE
    # ========================================================

    if (

        both_closed

        and

        release_cooldown == 0

        and

        not crown_released

    ):

        print(
            "GESTURE DETECTED - FLOWERS RELEASED!"
        )

        release_crown()

        crown_released = True

        release_timer = 0

        release_cooldown = 80

    # ========================================================
    # FALLING MODE
    # ========================================================

    if crown_released:

        release_timer += 1

        falling_flowers = (
            draw_falling_flowers(
                frame
            )
        )

        if (

            release_timer > 130

            and

            len(falling_flowers) == 0

        ):

            crown_released = False

            release_timer = 0

            for data in crown.get_flowers():

                data["current_x"] = None
                data["current_y"] = None

    # ========================================================
    # NORMAL CROWN
    # ========================================================

    else:

        crown.update(

            face_data,

            left_hand,

            right_hand,

            frame_width,

            frame_height
        )

        crown_data = (
            crown.get_flowers()
        )

        for i, data in enumerate(
            crown_data
        ):

            if i >= len(flowers):
                continue

            flower = flowers[i]

            flower.update_target(

                data["x"],

                data["y"],

                data["draw_size"],

                data["draw_rotation"]
            )

            flower.update()

            flower.draw(
                frame
            )

    # ========================================================
    # FPS
    # ========================================================

    current_time = time.time()

    instant_fps = (
        1.0 /
        max(
            current_time - previous_time,
            0.0001
        )
    )

    previous_time = current_time

    # Smooth FPS number
    fps = (
        fps * 0.90
        +
        instant_fps * 0.10
    )

    # ========================================================
    # STATUS
    # ========================================================

    hands_count = 0

    if hand_result.hand_landmarks:

        hands_count = len(
            hand_result.hand_landmarks
        )

    face_detected = (
        face_data is not None
    )

    if crown_released:

        status = "FLOWERS FALLING"

    elif both_open:

        status = "HANDS OPEN"

    elif both_closed:

        status = "RELEASE!"

    elif hands_count == 2:

        status = "READY"

    else:

        status = "CROWN ACTIVE"

    # ========================================================
    # UI
    # ========================================================

    cv2.putText(

        frame,

        "AR FLOWER CROWN",

        (20, 35),

        cv2.FONT_HERSHEY_SIMPLEX,

        0.75,

        (255, 255, 255),

        2,

        cv2.LINE_AA
    )

    cv2.putText(

        frame,

        "PERFORMANCE MODE",

        (20, 65),

        cv2.FONT_HERSHEY_SIMPLEX,

        0.50,

        (255, 180, 240),

        1,

        cv2.LINE_AA
    )

    cv2.putText(

        frame,

        f"Hands: {hands_count}/2",

        (20, 95),

        cv2.FONT_HERSHEY_SIMPLEX,

        0.50,

        (255, 255, 255),

        1,

        cv2.LINE_AA
    )

    cv2.putText(

        frame,

        f"Face: {'YES' if face_detected else 'NO'}",

        (20, 120),

        cv2.FONT_HERSHEY_SIMPLEX,

        0.50,

        (255, 255, 255),

        1,

        cv2.LINE_AA
    )

    cv2.putText(

        frame,

        f"STATUS: {status}",

        (20, 145),

        cv2.FONT_HERSHEY_SIMPLEX,

        0.50,

        (255, 220, 100),

        1,

        cv2.LINE_AA
    )

    cv2.putText(

        frame,

        f"FPS: {int(fps)}",

        (20, 175),

        cv2.FONT_HERSHEY_SIMPLEX,

        0.50,

        (220, 255, 220),

        1,

        cv2.LINE_AA
    )

    cv2.putText(

        frame,

        "Open both hands -> Close both hands",

        (20, 205),

        cv2.FONT_HERSHEY_SIMPLEX,

        0.45,

        (230, 230, 230),

        1,

        cv2.LINE_AA
    )

    cv2.putText(

        frame,

        "Q = Quit",

        (
            20,
            frame_height - 20
        ),

        cv2.FONT_HERSHEY_SIMPLEX,

        0.45,

        (220, 220, 220),

        1,

        cv2.LINE_AA
    )

    # ========================================================
    # SHOW
    # ========================================================

    cv2.imshow(
        "AR Flower Crown",
        frame
    )

    # ========================================================
    # QUIT
    # ========================================================

    key = cv2.waitKey(1) & 0xFF

    if key == ord("q"):

        break


# ============================================================
# CLEANUP
# ============================================================

cap.release()

cv2.destroyAllWindows()

hand_tracker.close()

face_tracker.close()