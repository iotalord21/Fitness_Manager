class RepCounter:
    def __init__(self, angle_func, min_angle, max_angle):
        self.reps = 0
        self.stage = None
        self.angle_func = angle_func
        self.min_angle = min_angle
        self.max_angle = max_angle

    def update(self, landmarks):
        angle = self.angle_func(landmarks)
        if angle > self.max_angle:
            self.stage = "down"
        if angle < self.min_angle and self.stage == "down":
            self.stage = "up"
            self.reps += 1
        return self.reps
