import cv2
import numpy as np
from mediapipe.framework.formats import landmark_pb2
import time
import matplotlib.pyplot as plt
import math


def draw_counter_box(image, counter, position):
    cv2.rectangle(image, (0, 0), (270, 90), (245, 110, 16), -1)
    cv2.putText(image, 'REPS', (15, 20),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
    cv2.putText(image, str(counter), (10, 70),
                cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 2)
    cv2.putText(image, 'STAGE', (110, 20),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
    cv2.putText(image, str(position), (100, 70),
                cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 2)


def draw_timer(image, timer_text, w):
    cv2.putText(image, timer_text, (w - 200, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)


def draw_angle_bar(image, angle, h, w):
    bar = np.interp(angle, (90, 160), (int(0.9*h), int(0.2*h)))
    percent = np.interp(angle, (90, 160), (0, 100))
    cv2.rectangle(image, (w-60, int(0.2*h)),
                  (w-40, int(0.9*h)), (255, 255, 255), 3)
    cv2.rectangle(image, (w-60, int(bar)),
                  (w-40, int(0.9*h)), (245, 117, 16), -1)
    cv2.putText(image, f'{int(percent)}%', (w-120, int(0.18*h)),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)


def draw_rep_goal(image, counter, REP_GOAL):
    goal_bar_height = 20
    goal_bar_width = 200
    goal_bar_x = 10
    goal_bar_y = 130
    progress = int((counter / REP_GOAL) * goal_bar_width)
    progress = min(progress, goal_bar_width)
    cv2.rectangle(image, (goal_bar_x, goal_bar_y), (goal_bar_x +
                  goal_bar_width, goal_bar_y + goal_bar_height), (50, 50, 50), -1)
    cv2.rectangle(image, (goal_bar_x, goal_bar_y), (goal_bar_x +
                  progress, goal_bar_y + goal_bar_height), (0, 255, 0), -1)
    cv2.putText(image, f'Goal: {REP_GOAL}', (goal_bar_x, goal_bar_y - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)


def draw_form_feedback(image, feedback, h):
    cv2.putText(image, feedback, (10, h-50),
                cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3, cv2.LINE_AA)


def draw_celebration(image, goal_reached, w, h, time_to_goal):
    if goal_reached:
        cv2.putText(image, f"GOAL ACHIEVED in {time_to_goal}!", (w//2 - 250, h//10),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 255), 3, cv2.LINE_AA)
        color = (0, 255, 0) if int(time.time()*2) % 2 == 0 else (0, 200, 255)
        cv2.rectangle(image, (0, 0), (w, h), color, 10)


def draw_graph(rep_times):
    if len(rep_times) > 0:
        total_reps = len(rep_times)

        fig = plt.figure(figsize=(8, 5))
        mgr = plt.get_current_fig_manager()

        mgr.full_screen_toggle()

        fig.canvas.manager.set_window_title("Pushup Analysis")
        plt.plot(rep_times, range(1, total_reps + 1),
                 marker='o', color='blue', linewidth=2)

        # --- Set y-axis scale ---
        plt.yticks(range(0, total_reps + 1, 1))  # each tick = 1 rep
        plt.ylim(0, math.ceil(total_reps + 1))   # extend slightly above max

        plt.title('Push-ups Over Time')
        plt.xlabel('Time (seconds)')
        plt.ylabel('Reps Completed')
        plt.grid(True, which='both', linestyle='--', alpha=0.6)
        plt.tight_layout()
        plt.show()
    else:
        print("No reps recorded.")
