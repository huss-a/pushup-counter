import cv2
import mediapipe as mp
from utils import calculate_angle, form_feedback
from draw import draw_counter_box, draw_timer, draw_angle_bar, draw_rep_goal, draw_form_feedback, draw_celebration, draw_graph
from audio import load_sound, play_sound
from mediapipe.framework.formats import landmark_pb2
import time

# ------------------- Setup -------------------
mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose

# Variables
counter = 0
position = None
frame_count = 0
REP_GOAL = input("How many pushups do you aim for? ")
if REP_GOAL == '':
    REP_GOAL = 10
else:
    REP_GOAL = int(REP_GOAL)
time_to_goal = None
goal_reached = False
start_time = time.time()
rep_times = []

# Load sounds
celebration_sound = load_sound("celebration.wav")
rep_sound = load_sound("beep.wav")

# ------------------- Video Capture -------------------
cap = cv2.VideoCapture("vid1.mp4")
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
fps = cap.get(cv2.CAP_PROP_FPS)
delay_ms = int(1000 / fps)

res = 1280, 720

# Create window and set fullscreen BEFORE loop
cv2.namedWindow("AI Push-Up Counter", cv2.WINDOW_NORMAL)
cv2.setWindowProperty("AI Push-Up Counter",
                      cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

with mp_pose.Pose(model_complexity=0, min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        frame_count += 1
        if frame_count % 2 != 0:
            continue

        h, w, _ = frame.shape
        elapsed = int(time.time() - start_time)
        mins, secs = divmod(elapsed, 60)
        timer_text = f'Time: {mins:02d}:{secs:02d}'

        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image.flags.writeable = False
        results = pose.process(image)
        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

        try:
            landmarks = results.pose_landmarks.landmark
            # Get coordinates (same as before)...
            left_shoulder = [landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].x,
                             landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].y]
            left_elbow = [landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].x,
                          landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].y]
            left_wrist = [landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].x,
                          landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].y]
            right_shoulder = [landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].x,
                              landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].y]
            right_elbow = [landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW.value].x,
                           landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW.value].y]
            right_wrist = [landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value].x,
                           landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value].y]

            angle = (calculate_angle(left_shoulder, left_elbow, left_wrist) +
                     calculate_angle(right_shoulder, right_elbow, right_wrist)) / 2

            # Counting
            if angle > 160:
                position = "UP"
            elif angle < 120 and position == "UP":
                position = "DOWN"
                counter += 1
                rep_times.append(time.time() - start_time)
                play_sound(rep_sound)

            feedback = form_feedback(angle)

            # Celebration
            if counter >= REP_GOAL and not goal_reached:
                goal_reached = True
                time_to_goal = timer_text[6:]
                play_sound(celebration_sound)

            # Draw all UI elements
            draw_counter_box(image, counter, position)
            draw_timer(image, timer_text, w)
            draw_angle_bar(image, angle, h, w)
            draw_rep_goal(image, counter, REP_GOAL)
            draw_form_feedback(image, feedback, h)
            draw_celebration(image, goal_reached, w, h, time_to_goal)
        except:
            pass

        # Draw body-only landmarks (same remapping logic as before)
        if results.pose_landmarks:
            face_indices = set(range(0, 11))
            body_indices = [i for i in range(
                len(results.pose_landmarks.landmark)) if i not in face_indices]
            index_map = {old_i: new_i for new_i,
                         old_i in enumerate(body_indices)}
            body_landmarks = [results.pose_landmarks.landmark[i]
                              for i in body_indices]
            body_landmarks_pb = landmark_pb2.NormalizedLandmarkList(
                landmark=body_landmarks)
            filtered_connections = []
            for conn in mp_pose.POSE_CONNECTIONS:
                a, b = conn
                if a in index_map and b in index_map:
                    filtered_connections.append((index_map[a], index_map[b]))
            mp_drawing.draw_landmarks(
                image,
                body_landmarks_pb,
                filtered_connections,
                mp_drawing.DrawingSpec(
                    color=(245, 114, 67), thickness=2, circle_radius=2),
                mp_drawing.DrawingSpec(
                    color=(245, 69, 222), thickness=2, circle_radius=2)
            )

        frame = cv2.resize(frame, res)
        cv2.imshow("AI Push-Up Counter", image)
        key = cv2.waitKey(delay_ms) & 0xff
        if key == ord('q'):
            break
        elif key == ord('r'):
            counter = 0
            REP_GOAL = 10
            start_time = time.time()
            goal_reached = False
            time_to_goal = None
            rep_times = []
            frame_count = 0
            print("Session reset")

cap.release()
cv2.destroyAllWindows()

draw_graph(rep_times, REP_GOAL)
