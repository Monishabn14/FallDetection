import cv2
import mediapipe as mp
import numpy as np
import tkinter as tk
from tkinter import filedialog
from threading import Thread
from PIL import Image, ImageTk
import pyttsx3
import sendmail

engine = pyttsx3.init()

def voiceannouncement():
    engine.say("Fall Detected Please Help !")
    engine.runAndWait()

# Button callbacks
def start_live_camera():
    # Load YOLO model
    obj_id = 0
    net = cv2.dnn.readNet("yolov3-tiny.weights", "yolov3-tiny.cfg")
    classes = []
    with open("coco.names", "r") as f:
        classes = [line.strip() for line in f.readlines()]

    colors = np.random.uniform(0, 255, size=(len(classes), 3))

    layer_names = net.getLayerNames()
    outputlayers = [layer_names[i - 1] for i in net.getUnconnectedOutLayers()]

    # Initialize fall alert flag
    alert = 1

    # Fall detection function
    def isFall(w, h):
        if h == 0:  # Prevent division by zero
            return False
        ratio = float(w) / h
        if ratio >= 1.20:
            print(f"Fall detected! Ratio: {ratio}")
            return True
        return False

    # Initialize MediaPipe Pose model
    mp_pose = mp.solutions.pose
    mp_drawing = mp.solutions.drawing_utils
    pose = mp_pose.Pose()

    # Function to calculate angle
    def calculate_angle(a, b, c):
        a = np.array(a)  # First point
        b = np.array(b)  # Mid point
        c = np.array(c)  # End point

        ba = a - b
        bc = c - b
        cosine_angle = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc))
        angle = np.arccos(np.clip(cosine_angle, -1.0, 1.0))  # Prevent domain error
        return np.degrees(angle)

    # Open webcam or video file
    cap = cv2.VideoCapture(0)

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        # Convert to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(rgb_frame)

        activity = "Unknown"

        if results.pose_landmarks:
            landmarks = results.pose_landmarks.landmark

            # Extract key points
            left_shoulder = [landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER].x,
                            landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER].y]
            right_shoulder = [landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER].x,
                            landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER].y]
            left_hip = [landmarks[mp_pose.PoseLandmark.LEFT_HIP].x,
                        landmarks[mp_pose.PoseLandmark.LEFT_HIP].y]
            right_hip = [landmarks[mp_pose.PoseLandmark.RIGHT_HIP].x,
                        landmarks[mp_pose.PoseLandmark.RIGHT_HIP].y]
            left_knee = [landmarks[mp_pose.PoseLandmark.LEFT_KNEE].x,
                        landmarks[mp_pose.PoseLandmark.LEFT_KNEE].y]
            right_knee = [landmarks[mp_pose.PoseLandmark.RIGHT_KNEE].x,
                        landmarks[mp_pose.PoseLandmark.RIGHT_KNEE].y]
            left_ankle = [landmarks[mp_pose.PoseLandmark.LEFT_ANKLE].x,
                        landmarks[mp_pose.PoseLandmark.LEFT_ANKLE].y]
            right_ankle = [landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE].x,
                        landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE].y]

            # Calculate angles
            hip_angle = calculate_angle(left_shoulder, left_hip, left_knee)
            knee_angle = calculate_angle(left_hip, left_knee, left_ankle)

            # Calculate vertical distance between hips and knees
            hip_y = (left_hip[1] + right_hip[1]) / 2
            knee_y = (left_knee[1] + right_knee[1]) / 2

            height, width, _ = frame.shape

            # YOLO Object Detection
            blob = cv2.dnn.blobFromImage(frame, 0.00392, (224, 224), (0, 0, 0), True, crop=False)
            net.setInput(blob)
            outs = net.forward(outputlayers)

            class_ids = []
            confidences = []
            boxes = []
            for out in outs:
                for detection in out:
                    scores = detection[5:]
                    class_id = np.argmax(scores)
                    confidence = scores[class_id]
                    if confidence > 0.4 and class_id == 0:
                        center_x = int(detection[0] * width)
                        center_y = int(detection[1] * height)
                        w = int(detection[2] * width)
                        h = int(detection[3] * height)

                        x = int(center_x - w / 2)
                        y = int(center_y - h / 2)

                        boxes.append([x, y, w, h])
                        confidences.append(float(confidence))
                        class_ids.append(class_id)

            indexes = cv2.dnn.NMSBoxes(boxes, confidences, 0.4, 0.6)

            for i in range(len(boxes)):
                if i in indexes:
                    x, y, w, h = boxes[i]
                    label = str(classes[class_ids[i]])
                    confidence = confidences[i]

                    # Determine posture
                    if hip_angle > 160 and knee_angle > 160 and knee_y > hip_y:
                        activity = "Standing"
                    elif hip_angle > 90 and hip_angle < 160 and knee_angle < 140:
                        activity = "Sitting"
                    elif hip_angle < 140 and knee_angle > 150:
                        activity = "Walking"
                    elif knee_y < hip_y and knee_angle < 90 or isFall(w, h):
                        activity = "Fall Detected"
                        
                        if activity=="Fall Detected":
                            Thread(target=voiceannouncement(), daemon=True).start()
                            
                            
                            

                        if alert == 1:
                            cv2.imwrite("final_fall.jpg", frame)
                            print("Fall image saved!")
                            img_path = "final_fall.jpg"

                            # Uncomment below if you want to send email/sms alerts
                            sendmail.sendalert()
                            # send_sms()

                            alert = 0  # Prevent repeated alerts

            # Draw pose landmarks
            mp_drawing.draw_landmarks(frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

        # Display activity text
        cv2.putText(frame, activity, (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2, cv2.LINE_AA)

        # Show frame
        cv2.imshow('Activity Recognition', frame)

        # Exit on pressing 'q'
        if cv2.waitKey(10) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


def browse_video():
    filepath = filedialog.askopenfilename(filetypes=[("Video Files", "*.mp4 *.avi *.mov *.mkv")])
    if filepath:
        # Load YOLO model
        obj_id = 0
        net = cv2.dnn.readNet("yolov3-tiny.weights", "yolov3-tiny.cfg")
        classes = []
        with open("coco.names", "r") as f:
            classes = [line.strip() for line in f.readlines()]

        colors = np.random.uniform(0, 255, size=(len(classes), 3))

        layer_names = net.getLayerNames()
        outputlayers = [layer_names[i - 1] for i in net.getUnconnectedOutLayers()]

        # Initialize fall alert flag
        alert = 1

        # Fall detection function
        def isFall(w, h):
            if h == 0:  # Prevent division by zero
                return False
            ratio = float(w) / h
            if ratio >= 0.80:
                print(f"Fall detected! Ratio: {ratio}")
                return True
            return False

        # Initialize MediaPipe Pose model
        mp_pose = mp.solutions.pose
        mp_drawing = mp.solutions.drawing_utils
        pose = mp_pose.Pose()

        # Function to calculate angle
        def calculate_angle(a, b, c):
            a = np.array(a)  # First point
            b = np.array(b)  # Mid point
            c = np.array(c)  # End point

            ba = a - b
            bc = c - b
            cosine_angle = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc))
            angle = np.arccos(np.clip(cosine_angle, -1.0, 1.0))  # Prevent domain error
            return np.degrees(angle)

        # Open webcam or video file
        cap = cv2.VideoCapture(filepath)

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            # Convert to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = pose.process(rgb_frame)

            activity = "Unknown"

            if results.pose_landmarks:
                landmarks = results.pose_landmarks.landmark

                # Extract key points
                left_shoulder = [landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER].x,
                                landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER].y]
                right_shoulder = [landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER].x,
                                landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER].y]
                left_hip = [landmarks[mp_pose.PoseLandmark.LEFT_HIP].x,
                            landmarks[mp_pose.PoseLandmark.LEFT_HIP].y]
                right_hip = [landmarks[mp_pose.PoseLandmark.RIGHT_HIP].x,
                            landmarks[mp_pose.PoseLandmark.RIGHT_HIP].y]
                left_knee = [landmarks[mp_pose.PoseLandmark.LEFT_KNEE].x,
                            landmarks[mp_pose.PoseLandmark.LEFT_KNEE].y]
                right_knee = [landmarks[mp_pose.PoseLandmark.RIGHT_KNEE].x,
                            landmarks[mp_pose.PoseLandmark.RIGHT_KNEE].y]
                left_ankle = [landmarks[mp_pose.PoseLandmark.LEFT_ANKLE].x,
                            landmarks[mp_pose.PoseLandmark.LEFT_ANKLE].y]
                right_ankle = [landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE].x,
                            landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE].y]

                # Calculate angles
                hip_angle = calculate_angle(left_shoulder, left_hip, left_knee)
                knee_angle = calculate_angle(left_hip, left_knee, left_ankle)

                # Calculate vertical distance between hips and knees
                hip_y = (left_hip[1] + right_hip[1]) / 2
                knee_y = (left_knee[1] + right_knee[1]) / 2

                height, width, _ = frame.shape

                # YOLO Object Detection
                blob = cv2.dnn.blobFromImage(frame, 0.00392, (224, 224), (0, 0, 0), True, crop=False)
                net.setInput(blob)
                outs = net.forward(outputlayers)

                class_ids = []
                confidences = []
                boxes = []
                for out in outs:
                    for detection in out:
                        scores = detection[5:]
                        class_id = np.argmax(scores)
                        confidence = scores[class_id]
                        if confidence > 0.4 and class_id == 0:
                            center_x = int(detection[0] * width)
                            center_y = int(detection[1] * height)
                            w = int(detection[2] * width)
                            h = int(detection[3] * height)

                            x = int(center_x - w / 2)
                            y = int(center_y - h / 2)

                            boxes.append([x, y, w, h])
                            confidences.append(float(confidence))
                            class_ids.append(class_id)

                indexes = cv2.dnn.NMSBoxes(boxes, confidences, 0.4, 0.6)

                for i in range(len(boxes)):
                    if i in indexes:
                        x, y, w, h = boxes[i]
                        label = str(classes[class_ids[i]])
                        confidence = confidences[i]

                        # Determine posture
                        if hip_angle > 160 and knee_angle > 160 and knee_y > hip_y:
                            activity = "Standing"
                        elif hip_angle > 90 and hip_angle < 160 and knee_angle < 140:
                            activity = "Sitting"
                        elif hip_angle < 140 and knee_angle > 150:
                            activity = "Walking"
                        elif knee_y < hip_y and knee_angle < 90 or isFall(w, h):
                            activity = "Fall Detected"
                            
                            if activity=="Fall Detected":
                                Thread(target=voiceannouncement(), daemon=True).start()

                            if alert == 1:
                                cv2.imwrite("final_fall.jpg", frame)
                                print("Fall image saved!")
                                img_path = "final_fall.jpg"

                                # Uncomment below if you want to send email/sms alerts
                                sendmail.sendalert()
                                # send_sms()

                                alert = 0  # Prevent repeated alerts

                # Draw pose landmarks
                mp_drawing.draw_landmarks(frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

            # Display activity text
            cv2.putText(frame, activity, (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2, cv2.LINE_AA)

            # Show frame
            cv2.imshow('Activity Recognition', frame)

            # Exit on pressing 'q'
            if cv2.waitKey(10) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()


# Tkinter UI setup
root = tk.Tk()
root.title("Fall Detection and Alert System")
root.geometry("700x500")
root.resizable(False, False)

# Load background image
bg_image = Image.open("background.jpeg")  # Replace with your image file
bg_image = bg_image.resize((700, 500), Image.Resampling.LANCZOS)
bg_photo = ImageTk.PhotoImage(bg_image)

# Set background image
bg_label = tk.Label(root, image=bg_photo)
bg_label.place(relwidth=1, relheight=1)

# Header and buttons
header = tk.Label(root, text="FALL DETECTION AND ALERT SYSTEM", font=("Helvetica", 20, "bold"),
                  bg="#ffffff", fg="#0b3d91")
header.place(relx=0.5, y=50, anchor="center")

detect_btn = tk.Button(root, text="Detect from Live Camera", font=("Helvetica", 14),
                       bg="#4CAF50", fg="white", padx=20, pady=10, command=start_live_camera)
detect_btn.place(relx=0.5, y=150, anchor="center")

browse_btn = tk.Button(root, text="Browse Video", font=("Helvetica", 14),
                       bg="#2196F3", fg="white", padx=20, pady=10, command=browse_video)
browse_btn.place(relx=0.5, y=230, anchor="center")

root.mainloop()
