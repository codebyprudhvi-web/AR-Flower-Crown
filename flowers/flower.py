import cv2
import numpy as np
import math
import os
from PIL import Image


class Flower:

    # ---------------------------------------------------------
    # FLOWER FILES
    # ---------------------------------------------------------

    FLOWER_FILES = [
        "flower_pink.png",
        "flower_yellow.png",
        "flower_purple.png",
        "flower_blue.png",
        "flower_white.png",
        "flower_orange.png"
    ]

    # Shared image cache.
    # Images are loaded ONLY ONCE.
    IMAGE_CACHE = {}

    # ---------------------------------------------------------
    # CREATE FLOWER
    # ---------------------------------------------------------

    def __init__(
        self,
        x,
        y,
        size=40,
        flower_type=0,
        rotation=0
    ):

        self.x = float(x)
        self.y = float(y)

        self.target_x = float(x)
        self.target_y = float(y)

        self.size = float(size)
        self.target_size = float(size)

        self.flower_type = (
            flower_type % len(self.FLOWER_FILES)
        )

        self.rotation = float(rotation)
        self.target_rotation = float(rotation)

        # Smooth movement
        self.position_smoothing = 0.28
        self.size_smoothing = 0.15
        self.rotation_smoothing = 0.15

        # Rendering cache
        self.cached_image = None
        self.cached_size = -1
        self.cached_rotation = 999

        self.load_image()

    # ---------------------------------------------------------
    # LOAD PNG ONCE
    # ---------------------------------------------------------

    def load_image(self):

        filename = self.FLOWER_FILES[self.flower_type]

        path = os.path.join(
            "assets",
            filename
        )

        if path in Flower.IMAGE_CACHE:

            self.image = Flower.IMAGE_CACHE[path]
            return

        if not os.path.exists(path):

            print(
                f"WARNING: Flower not found: {path}"
            )

            self.image = None
            return

        try:

            pil_image = Image.open(
                path
            ).convert("RGBA")

            image = np.array(
                pil_image
            )

            Flower.IMAGE_CACHE[path] = image

            self.image = image

            print(
                f"Loaded: {path}"
            )

        except Exception as error:

            print(
                f"ERROR loading {path}: {error}"
            )

            self.image = None

    # ---------------------------------------------------------
    # UPDATE TARGET
    # ---------------------------------------------------------

    def update_target(
        self,
        x,
        y,
        size=None,
        rotation=None
    ):

        self.target_x = float(x)
        self.target_y = float(y)

        if size is not None:
            self.target_size = float(size)

        if rotation is not None:
            self.target_rotation = float(rotation)

    # ---------------------------------------------------------
    # UPDATE POSITION
    # ---------------------------------------------------------

    def update(self):

        self.x += (
            self.target_x - self.x
        ) * self.position_smoothing

        self.y += (
            self.target_y - self.y
        ) * self.position_smoothing

        self.size += (
            self.target_size - self.size
        ) * self.size_smoothing

        difference = (
            self.target_rotation
            -
            self.rotation
        )

        while difference > 180:
            difference -= 360

        while difference < -180:
            difference += 360

        self.rotation += (
            difference
            *
            self.rotation_smoothing
        )

    # ---------------------------------------------------------
    # CREATE FALLBACK FLOWER
    # ---------------------------------------------------------

    def create_fallback(self):

        size = max(
            20,
            int(self.size)
        )

        canvas_size = int(
            size * 2.5
        )

        canvas = np.zeros(
            (
                canvas_size,
                canvas_size,
                4
            ),
            dtype=np.uint8
        )

        center = (
            canvas_size // 2,
            canvas_size // 2
        )

        colors = [
            (255, 100, 190, 255),
            (100, 180, 255, 255),
            (180, 100, 255, 255),
            (255, 200, 70, 255),
            (245, 245, 255, 255),
            (255, 140, 80, 255)
        ]

        color = colors[
            self.flower_type
        ]

        radius = int(
            size * 0.40
        )

        petal_radius = int(
            size * 0.28
        )

        for i in range(6):

            angle = (
                2 * math.pi * i / 6
            )

            px = int(
                center[0]
                +
                math.cos(angle) * radius
            )

            py = int(
                center[1]
                +
                math.sin(angle) * radius
            )

            cv2.circle(
                canvas,
                (px, py),
                petal_radius,
                color,
                -1,
                cv2.LINE_AA
            )

        cv2.circle(
            canvas,
            center,
            int(size * 0.20),
            (255, 220, 80, 255),
            -1,
            cv2.LINE_AA
        )

        return canvas

    # ---------------------------------------------------------
    # PREPARE IMAGE
    #
    # IMPORTANT:
    # We don't resize/rotate unnecessarily.
    # ---------------------------------------------------------

    def prepare_image(self):

        # Quantize size.
        # This prevents a new image being created
        # for tiny size changes.
        render_size = max(
            10,
            int(round(self.size / 4.0) * 4)
        )

        # Quantize rotation.
        render_rotation = int(
            round(self.rotation / 10.0) * 10
        )

        # Reuse existing image
        if (
            self.cached_image is not None
            and
            self.cached_size == render_size
            and
            self.cached_rotation == render_rotation
        ):

            return self.cached_image

        # Original image
        if self.image is None:

            image = self.create_fallback()

        else:

            image = self.image

        target_height = max(
            12,
            int(render_size * 2.0)
        )

        original_height = image.shape[0]
        original_width = image.shape[1]

        scale = (
            target_height /
            original_height
        )

        target_width = max(
            12,
            int(
                original_width * scale
            )
        )

        image = cv2.resize(
            image,
            (
                target_width,
                target_height
            ),
            interpolation=cv2.INTER_AREA
        )

        # Rotate only when needed.
        if render_rotation != 0:

            h, w = image.shape[:2]

            center = (
                w // 2,
                h // 2
            )

            matrix = cv2.getRotationMatrix2D(
                center,
                render_rotation,
                1.0
            )

            image = cv2.warpAffine(
                image,
                matrix,
                (w, h),
                flags=cv2.INTER_LINEAR,
                borderMode=cv2.BORDER_CONSTANT,
                borderValue=(0, 0, 0, 0)
            )

        self.cached_image = image
        self.cached_size = render_size
        self.cached_rotation = render_rotation

        return image

    # ---------------------------------------------------------
    # FAST ALPHA BLENDING
    # ---------------------------------------------------------

    @staticmethod
    def alpha_blend(
        frame,
        image,
        x,
        y
    ):

        h, w = image.shape[:2]

        cx = int(x)
        cy = int(y)

        x1 = cx - w // 2
        y1 = cy - h // 2

        x2 = x1 + w
        y2 = y1 + h

        frame_h, frame_w = frame.shape[:2]

        # Completely outside
        if (
            x2 <= 0
            or y2 <= 0
            or x1 >= frame_w
            or y1 >= frame_h
        ):
            return

        sx1 = 0
        sy1 = 0
        sx2 = w
        sy2 = h

        if x1 < 0:

            sx1 = -x1
            x1 = 0

        if y1 < 0:

            sy1 = -y1
            y1 = 0

        if x2 > frame_w:

            sx2 -= (
                x2 - frame_w
            )

            x2 = frame_w

        if y2 > frame_h:

            sy2 -= (
                y2 - frame_h
            )

            y2 = frame_h

        source = image[
            sy1:sy2,
            sx1:sx2
        ]

        destination = frame[
            y1:y2,
            x1:x2
        ]

        if source.shape[0] == 0:
            return

        alpha = (
            source[:, :, 3:4]
            .astype(np.float32)
            / 255.0
        )

        foreground = (
            source[:, :, :3]
            .astype(np.float32)
        )

        background = (
            destination
            .astype(np.float32)
        )

        result = (
            foreground * alpha
            +
            background * (1.0 - alpha)
        )

        destination[:] = (
            result.astype(np.uint8)
        )

    # ---------------------------------------------------------
    # DRAW FLOWER
    # ---------------------------------------------------------

    def draw(self, frame):

        image = self.prepare_image()

        self.alpha_blend(
            frame,
            image,
            self.x,
            self.y
        )