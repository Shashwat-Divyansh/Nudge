import cv2
import mediapipe as mp
import time

mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils
pose = mp_pose.Pose()

# ---- SLOUCH THRESHOLD (tune this live) ----
# posture_ratio = (vertical gap between nose and shoulder line) / (shoulder width)
# Higher ratio = more visible "neck" = sitting upright.
# Lower ratio = head has dropped toward the shoulder line = slouching.
# The on-screen text shows your live ratio. Sit up straight, note the number,
# then slouch and note that number. Set SLOUCH_THRESHOLD roughly halfway between
# the two so upright reads "Good posture" and slouched reads "Slouching".
# Raise this number if it calls good posture "Slouching"; lower it if it's too lenient.
SLOUCH_THRESHOLD = 0.5

cap = cv2.VideoCapture(0)

# FPS tracking: fps updates once per second (smoothed), total_frames/session_start
# give a true average printed when you quit, e.g. to compare well-lit vs dim rooms.
fps = 0.0
frame_count = 0
fps_timer = time.time()
total_frames = 0
session_start = time.time()

while True:
    ret, frame = cap.read()
    if not ret:
        break

    total_frames += 1
    frame_count += 1
    if time.time() - fps_timer >= 1.0:
        fps = frame_count / (time.time() - fps_timer)
        frame_count = 0
        fps_timer = time.time()

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = pose.process(rgb)

    status = "No person detected"
    status_color = (180, 180, 180)  # gray (BGR)

    if results.pose_landmarks:
        landmarks = results.pose_landmarks.landmark

        nose = landmarks[mp_pose.PoseLandmark.NOSE]
        left_shoulder = landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER]
        right_shoulder = landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER]

        # Midpoint height of the two shoulders (normalized 0-1 image coords, y grows downward)
        shoulder_mid_y = (left_shoulder.y + right_shoulder.y) / 2

        # Vertical gap between nose and shoulder line. Nose sits above the
        # shoulders when upright, so this is normally a positive number.
        neck_gap = shoulder_mid_y - nose.y

        # Shoulder width, used only to normalize for camera distance so the
        # ratio stays roughly constant whether you sit close or far from the webcam.
        shoulder_width = abs(left_shoulder.x - right_shoulder.x)

        posture_ratio = neck_gap / shoulder_width if shoulder_width > 0 else 0

        if posture_ratio < SLOUCH_THRESHOLD:
            status = f"Slouching ({posture_ratio:.2f})"
            status_color = (0, 0, 255)  # red (BGR)
        else:
            status = f"Good posture ({posture_ratio:.2f})"
            status_color = (0, 200, 0)  # green (BGR)

        mp_drawing.draw_landmarks(
            frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS,
            mp_drawing.DrawingSpec(color=status_color, thickness=2, circle_radius=3),
            mp_drawing.DrawingSpec(color=status_color, thickness=2)
        )

    cv2.putText(frame, status, (20, 40), cv2.FONT_HERSHEY_SIMPLEX,
                1.0, status_color, 2, cv2.LINE_AA)

    # Colored border as an extra glanceable cue
    cv2.rectangle(frame, (0, 0), (frame.shape[1] - 1, frame.shape[0] - 1), status_color, 8)

    cv2.putText(frame, f"FPS: {fps:.1f}", (20, frame.shape[0] - 20),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2, cv2.LINE_AA)

    cv2.imshow('Posture Test', frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

elapsed = time.time() - session_start
avg_fps = total_frames / elapsed if elapsed > 0 else 0
print(f"Average FPS this session: {avg_fps:.1f} over {total_frames} frames in {elapsed:.1f}s")