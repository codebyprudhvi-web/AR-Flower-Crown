import random
import math


class FallingFlower:

    def __init__(
        self,
        x,
        y,
        size,
        flower_type,
        rotation=0
    ):

        self.x = float(x)
        self.y = float(y)

        self.size = float(size)

        self.flower_type = flower_type

        self.rotation = rotation

        # ----------------------------------------------------
        # Initial movement
        # ----------------------------------------------------

        self.velocity_x = random.uniform(
            -4.5,
            4.5
        )

        self.velocity_y = random.uniform(
            -7.0,
            -2.0
        )

        # ----------------------------------------------------
        # Gravity
        # ----------------------------------------------------

        self.gravity = random.uniform(
            0.20,
            0.32
        )

        # ----------------------------------------------------
        # Rotation
        # ----------------------------------------------------

        self.rotation_speed = random.uniform(
            -8.0,
            8.0
        )

        # ----------------------------------------------------
        # Wind
        # ----------------------------------------------------

        self.wind = random.uniform(
            -0.025,
            0.025
        )

        # ----------------------------------------------------
        # Lifetime
        # ----------------------------------------------------

        self.life = 1.0

        self.fade_speed = random.uniform(
            0.003,
            0.007
        )

        # ----------------------------------------------------
        # Natural movement phase
        # ----------------------------------------------------

        self.time = random.uniform(
            0,
            math.pi * 2
        )


    # ========================================================
    # UPDATE FALLING FLOWER
    # ========================================================

    def update(
        self,
        frame_width,
        frame_height
    ):

        # ----------------------------------------------------
        # Gravity
        # ----------------------------------------------------

        self.velocity_y += self.gravity


        # ----------------------------------------------------
        # Wind
        # ----------------------------------------------------

        self.velocity_x += self.wind


        # Keep horizontal speed reasonable

        self.velocity_x = max(
            -8.0,
            min(
                8.0,
                self.velocity_x
            )
        )


        # ----------------------------------------------------
        # Natural side-to-side movement
        # ----------------------------------------------------

        self.time += 0.08

        wave = (
            math.sin(
                self.time
            )
            * 0.12
        )


        # ----------------------------------------------------
        # Update position
        # ----------------------------------------------------

        self.x += (
            self.velocity_x
            +
            wave
        )

        self.y += (
            self.velocity_y
        )


        # ----------------------------------------------------
        # Rotate
        # ----------------------------------------------------

        self.rotation += (
            self.rotation_speed
        )


        # ----------------------------------------------------
        # Fade near bottom
        # ----------------------------------------------------

        if self.y > frame_height * 0.72:

            self.life -= (
                self.fade_speed
                * 1.5
            )

        else:

            self.life -= (
                self.fade_speed
            )


        # ----------------------------------------------------
        # Prevent negative life
        # ----------------------------------------------------

        self.life = max(
            0.0,
            self.life
        )


    # ========================================================
    # CHECK WHETHER FLOWER IS STILL ALIVE
    # ========================================================

    def is_alive(
        self,
        frame_height
    ):

        return (

            self.life > 0

            and

            self.y <
            frame_height + 100

        )