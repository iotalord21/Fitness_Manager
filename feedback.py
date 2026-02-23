def give_feedback(angle, min_angle=50, max_angle=160):
    if angle < min_angle:
        return "Go lower!"
    elif angle > max_angle:
        return "Too high, lower slowly!"
    else:
        return "Perfect rep!"
