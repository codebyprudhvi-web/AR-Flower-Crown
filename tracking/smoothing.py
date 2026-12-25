class LandmarkSmoother:

    def __init__(self, smoothing_factor=0.35):

        self.alpha = smoothing_factor
        self.previous = {}


    def smooth(self, hand_id, landmarks):

        if hand_id not in self.previous:

            self.previous[hand_id] = [
                [point.x, point.y, point.z]
                for point in landmarks
            ]

            return self.previous[hand_id]


        smoothed = []

        for i, point in enumerate(landmarks):

            old_x = self.previous[hand_id][i][0]
            old_y = self.previous[hand_id][i][1]
            old_z = self.previous[hand_id][i][2]

            new_x = (
                old_x
                + self.alpha * (point.x - old_x)
            )

            new_y = (
                old_y
                + self.alpha * (point.y - old_y)
            )

            new_z = (
                old_z
                + self.alpha * (point.z - old_z)
            )

            smoothed.append(
                [new_x, new_y, new_z]
            )


        self.previous[hand_id] = smoothed

        return smoothed


    def reset(self):

        self.previous.clear()