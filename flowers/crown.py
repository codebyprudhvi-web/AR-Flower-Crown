import math


class Crown:

    def __init__(self, flower_count=28):

        self.flower_count = flower_count

        # Current crown center
        self.center_x = 0
        self.center_y = 0

        # Target crown center
        self.target_center_x = 0
        self.target_center_y = 0

        # Current crown size
        self.radius_x = 180
        self.radius_y = 80

        self.target_radius_x = 180
        self.target_radius_y = 80

        # Head angle
        self.angle = 0
        self.target_angle = 0

        # Flower information
        self.flowers = []

        # Smoothness
        self.position_smoothing = 0.15
        self.size_smoothing = 0.12
        self.rotation_smoothing = 0.12

        # Flower types
        flower_types = [
            0,
            1,
            2,
            3,
            4,
            5
        ]

        # Create crown flower definitions
        for i in range(self.flower_count):

            self.flowers.append({

                "x": 0,
                "y": 0,

                "size": 35,

                "draw_size": 35,

                "type": flower_types[
                    i % len(flower_types)
                ],

                "rotation": 0,

                "draw_rotation": 0,

                "current_x": None,

                "current_y": None
            })

    # =========================================================
    # UPDATE CROWN
    # =========================================================

    def update(
        self,
        face_data,
        left_hand,
        right_hand,
        frame_width,
        frame_height
    ):

        # -----------------------------------------------------
        # If face detected
        # -----------------------------------------------------

        if face_data is not None:

            face_x = face_data["center_x"]
            face_y = face_data["center_y"]

            face_width = face_data["width"]
            face_height = face_data["height"]

            face_angle = face_data["angle"]

            # Crown sits slightly ABOVE the face center
            self.target_center_x = face_x

            self.target_center_y = (
                face_y
                -
                face_height * 0.32
            )

            # Crown size follows head size
            self.target_radius_x = max(
                120,
                face_width * 0.72
            )

            self.target_radius_y = max(
                55,
                face_height * 0.28
            )

            # Head tilt
            self.target_angle = face_angle

        # -----------------------------------------------------
        # Hands can influence crown position
        # -----------------------------------------------------

        if left_hand is not None and right_hand is not None:

            hand_center_x = (
                left_hand[0]
                +
                right_hand[0]
            ) / 2

            hand_center_y = (
                left_hand[1]
                +
                right_hand[1]
            ) / 2

            # Only a small influence.
            # This keeps the flowers attached to the head
            # instead of jumping directly to the hands.

            self.target_center_x = (
                self.target_center_x * 0.82
                +
                hand_center_x * 0.18
            )

            self.target_center_y = (
                self.target_center_y * 0.82
                +
                hand_center_y * 0.18
            )

        # -----------------------------------------------------
        # First frame
        # -----------------------------------------------------

        if self.center_x == 0:

            self.center_x = (
                self.target_center_x
            )

            self.center_y = (
                self.target_center_y
            )

        # -----------------------------------------------------
        # Smooth crown movement
        # -----------------------------------------------------

        self.center_x += (
            self.target_center_x
            -
            self.center_x
        ) * self.position_smoothing

        self.center_y += (
            self.target_center_y
            -
            self.center_y
        ) * self.position_smoothing

        # -----------------------------------------------------
        # Smooth crown size
        # -----------------------------------------------------

        self.radius_x += (
            self.target_radius_x
            -
            self.radius_x
        ) * self.size_smoothing

        self.radius_y += (
            self.target_radius_y
            -
            self.radius_y
        ) * self.size_smoothing

        # -----------------------------------------------------
        # Smooth head rotation
        # -----------------------------------------------------

        angle_difference = (
            self.target_angle
            -
            self.angle
        )

        while angle_difference > 180:
            angle_difference -= 360

        while angle_difference < -180:
            angle_difference += 360

        self.angle += (
            angle_difference
            *
            self.rotation_smoothing
        )

        # -----------------------------------------------------
        # Generate curved crown
        # -----------------------------------------------------

        self.generate_crown()

    # =========================================================
    # GENERATE FLOWERS
    # =========================================================

    def generate_crown(self):

        count = len(self.flowers)

        if count == 0:
            return

        # Crown covers roughly 210 degrees.
        #
        # This leaves the front/lower area open,
        # producing a natural crown shape.

        start_angle = math.radians(195)
        end_angle = math.radians(345)

        total_angle = (
            end_angle
            -
            start_angle
        )

        rotation_radians = math.radians(
            self.angle
        )

        for i, flower in enumerate(
            self.flowers
        ):

            if count == 1:

                t = 0.5

            else:

                t = i / (
                    count - 1
                )

            angle = (
                start_angle
                +
                total_angle * t
            )

            # -------------------------------------------------
            # Ellipse position
            # -------------------------------------------------

            local_x = (
                math.cos(angle)
                *
                self.radius_x
            )

            local_y = (
                math.sin(angle)
                *
                self.radius_y
            )

            # -------------------------------------------------
            # Rotate crown with head
            # -------------------------------------------------

            rotated_x = (
                local_x
                *
                math.cos(rotation_radians)
                -
                local_y
                *
                math.sin(rotation_radians)
            )

            rotated_y = (
                local_x
                *
                math.sin(rotation_radians)
                +
                local_y
                *
                math.cos(rotation_radians)
            )

            target_x = (
                self.center_x
                +
                rotated_x
            )

            target_y = (
                self.center_y
                +
                rotated_y
            )

            # -------------------------------------------------
            # Slight natural variation
            # -------------------------------------------------

            variation = math.sin(
                i * 2.37
            ) * 5

            target_y += variation

            # -------------------------------------------------
            # Flower size
            # -------------------------------------------------

            size_variation = (
                1.0
                +
                math.sin(i * 1.71)
                * 0.12
            )

            flower_size = (
                34
                *
                size_variation
            )

            # Slightly larger flowers near center
            center_distance = abs(
                t - 0.5
            )

            flower_size *= (
                1.08
                -
                center_distance * 0.15
            )

            # -------------------------------------------------
            # Flower rotation
            # -------------------------------------------------

            flower_rotation = (
                math.degrees(angle)
                +
                self.angle
                -
                90
            )

            # -------------------------------------------------
            # Smooth flower position
            # -------------------------------------------------

            if flower["current_x"] is None:

                flower["current_x"] = (
                    target_x
                )

                flower["current_y"] = (
                    target_y
                )

            else:

                flower["current_x"] += (

                    target_x
                    -
                    flower["current_x"]

                ) * 0.20

                flower["current_y"] += (

                    target_y
                    -
                    flower["current_y"]

                ) * 0.20

            # -------------------------------------------------
            # Save data
            # -------------------------------------------------

            flower["x"] = (
                flower["current_x"]
            )

            flower["y"] = (
                flower["current_y"]
            )

            flower["size"] = flower_size

            flower["draw_size"] = flower_size

            flower["rotation"] = (
                flower_rotation
            )

            # Smooth rotation
            rotation_difference = (
                flower_rotation
                -
                flower["draw_rotation"]
            )

            while rotation_difference > 180:
                rotation_difference -= 360

            while rotation_difference < -180:
                rotation_difference += 360

            flower["draw_rotation"] += (
                rotation_difference
                * 0.15
            )

    # =========================================================
    # GET FLOWERS
    # =========================================================

    def get_flowers(self):

        return self.flowers