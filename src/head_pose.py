from audioop import avg
from glob import glob
from itertools import count
import cv2
import mediapipe as mp
import numpy as np
import threading as th
import sounddevice as sd
import audio

# Global variables
x = 0
y = 0
X_AXIS_CHEAT = 0
Y_AXIS_CHEAT = 0


def pose():
    global x, y, X_AXIS_CHEAT, Y_AXIS_CHEAT

    print("🎯 HIGH SENSITIVITY Head pose detection starting...")

    mp_face_mesh = mp.solutions.face_mesh
    # 🔥 INCREASED SENSITIVITY: Lower confidence thresholds
    face_mesh = mp_face_mesh.FaceMesh(
        min_detection_confidence=0.3,  # Lowered from 0.5
        min_tracking_confidence=0.3  # Lowered from 0.5
    )
    cap = cv2.VideoCapture(0)
    mp_drawing = mp.solutions.drawing_utils

    frame_count = 0
    detection_active = False

    if not cap.isOpened():
        print("❌ Cannot access camera")
        return

    print("✅ Camera initialized with HIGH SENSITIVITY settings...")

    while cap.isOpened():
        success, image = cap.read()
        if not success:
            continue

        frame_count += 1

        image = cv2.cvtColor(cv2.flip(image, 1), cv2.COLOR_BGR2RGB)
        image.flags.writeable = False
        results = face_mesh.process(image)
        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

        img_h, img_w, img_c = image.shape
        face_3d = []
        face_2d = []
        face_ids = [33, 263, 1, 61, 291, 199]

        if results.multi_face_landmarks:
            detection_active = True
            for face_landmarks in results.multi_face_landmarks:
                for idx, lm in enumerate(face_landmarks.landmark):
                    if idx in face_ids:
                        if idx == 1:
                            nose_2d = (lm.x * img_w, lm.y * img_h)
                            nose_3d = (lm.x * img_w, lm.y * img_h, lm.z * 8000)

                        x_coord, y_coord = int(lm.x * img_w), int(lm.y * img_h)
                        face_2d.append([x_coord, y_coord])
                        face_3d.append([x_coord, y_coord, lm.z])

                face_2d = np.array(face_2d, dtype=np.float64)
                face_3d = np.array(face_3d, dtype=np.float64)

                focal_length = 1 * img_w
                cam_matrix = np.array([[focal_length, 0, img_h / 2],
                                       [0, focal_length, img_w / 2],
                                       [0, 0, 1]])
                dist_matrix = np.zeros((4, 1), dtype=np.float64)

                success, rot_vec, trans_vec = cv2.solvePnP(face_3d, face_2d, cam_matrix, dist_matrix)
                rmat, jac = cv2.Rodrigues(rot_vec)
                angles, mtxR, mtxQ, Qx, Qy, Qz = cv2.RQDecomp3x3(rmat)

                x = angles[0] * 360
                y = angles[1] * 360

                # 🚨 MUCH MORE SENSITIVE THRESHOLDS
                # Previous: y < -10 or y > 10 for left/right
                # New: y < -5 or y > 5 (more sensitive)
                if y < -5:
                    text = "Looking Left"
                elif y > 5:
                    text = "Looking Right"
                elif x < -5:  # Was -10
                    text = "Looking Down"
                elif x > 5:  # New: looking up detection
                    text = "Looking Up"
                else:
                    text = "Forward"

                # 🔥 ULTRA-SENSITIVE CHEAT FLAGS
                # Left/Right detection (was ±10, now ±5)
                X_AXIS_CHEAT = 1 if (y < -5 or y > 5) else 0

                # Up/Down detection (was only down <-5, now both directions ±3)
                Y_AXIS_CHEAT = 1 if (x < -3 or x > 3) else 0

                # More frequent logging for high sensitivity mode
                if frame_count % 30 == 0:  # Every second instead of every 2 seconds
                    print(f"🎯 Head: {int(x):3d}°,{int(y):3d}° | {text} | ⚠️ X:{X_AXIS_CHEAT} Y:{Y_AXIS_CHEAT}")
        else:
            if detection_active:
                # 🚨 NO FACE = SUSPICIOUS in high sensitivity mode
                X_AXIS_CHEAT = 1  # Flag as suspicious when no face detected
                Y_AXIS_CHEAT = 1
                if frame_count % 60 == 0:
                    print("🚨 NO FACE DETECTED - FLAGGED AS SUSPICIOUS")
            detection_active = False

        if cv2.waitKey(1) & 0xFF == 27:
            break

    cap.release()
    print("🛑 High sensitivity head pose detection stopped")


if __name__ == "__main__":
    pose()
