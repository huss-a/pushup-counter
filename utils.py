import numpy as np


def calculate_angle(a, b, c):
    a = np.array(a)
    b = np.array(b)
    c = np.array(c)
    radians = np.arctan2(c[1]-b[1], c[0]-b[0]) - \
        np.arctan2(a[1]-b[1], a[0]-b[0])
    angle = np.abs(radians * 180.0 / np.pi)
    if angle > 180.0:
        angle = 360 - angle
    return angle


def form_feedback(angle):
    if angle > 160:
        return "Fully Extended"
    elif 130 < angle <= 160:
        return "Good!"
    elif 100 < angle <= 130:
        return "Go Deeper!"
    else:
        return "Perfect Rep!"
