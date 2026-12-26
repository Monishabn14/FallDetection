# Fall Detection and Alert System

![Python](https://img.shields.io/badge/Python-3.8-3776AB?logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-4.x-5C3EE8?logo=opencv&logoColor=white)
![MediaPipe](https://img.shields.io/badge/MediaPipe-Pose-0097A7)
![YOLOv3--tiny](https://img.shields.io/badge/YOLOv3--tiny-DNN-00BFA5)
![GUI](https://img.shields.io/badge/GUI-Tkinter-4B8BBE)

A desktop computer-vision application that monitors human posture in real time from a **live webcam feed** or a **pre-recorded video**, classifies daily activities (**Standing**, **Sitting**, **Walking**, **Fall Detected**), and dispatches automated **voice** and **email alerts** when a fall occurs.

The system fuses two lightweight models running locally on CPU:
- **MediaPipe Pose** — extracts 33 body landmarks to compute hip/knee joint angles and vertical hip-to-knee relationships.
- **YOLOv3-tiny (OpenCV DNN)** — detects the `person` class (`class_id == 0` in `coco.names`) and supplies bounding-box aspect ratio (`width / height`) for horizontal fall checks.

---

## Explanation Video
https://github.com/user-attachments/assets/675c39f4-b0bc-4557-9eec-f03aafa88aff

---

## Features

- **Authenticated Desktop Entry (`login.py`)** — Styled Tkinter login gate that launches the main dashboard (`fallwithui.py`) as a separate process upon successful sign-in.
- **Dual Input Modes (`fallwithui.py`)** — Supports both real-time webcam streaming (`cv2.VideoCapture(0)`) and uploading video files (`.mp4`, `.avi`, `.mov`, `.mkv`).
- **Real-Time Activity Recognition** — Classifies posture frame-by-frame into `Standing`, `Sitting`, `Walking`, `Fall Detected`, or `Unknown` with live skeleton landmark overlays.
- **Hybrid Fall Detection Rules** — Combines pose-based vertical/angle inversion checks with YOLOv3-tiny bounding-box aspect-ratio detection.
- **Multi-Channel Alerting (`pyttsx3` + `sendmail.py`)** —
  - Local spoken warning via `pyttsx3`: *"Fall Detected Please Help !"*
  - Saves the fall snapshot to `final_fall.jpg`
  - Sends an SMTP email over Gmail TLS (`smtp.gmail.com:587`) with `final_fall.jpg` attached to configured caregivers
  - Uses a one-shot `alert` flag (`1 → 0`) per session to prevent repeated email spam during a single incident.

---

## Architecture

```mermaid
flowchart LR
    A["login.py<br/>(Tkinter Auth Gate)"] --> B["fallwithui.py<br/>(Main Tkinter GUI)"]
    B --> C{"Input Source"}
    C -->|"Live Camera"| D["cv2.VideoCapture(0)"]
    C -->|"Browse Video"| E["cv2.VideoCapture(filepath)"]
    D --> F["OpenCV Frame Loop"]
    E --> F
    F --> G["MediaPipe Pose<br/>(33 Body Landmarks)"]
    F --> H["YOLOv3-tiny DNN<br/>(224x224, conf > 0.4, NMS)"]
    G --> I["Angle & Posture Calculator<br/>(hip_angle, knee_angle, hip_y, knee_y)"]
    H --> J["Person Bounding Box<br/>(w / h Aspect Ratio)"]
    I --> K["Activity & Fall Classifier"]
    J --> K
    K --> L["Annotated OpenCV Window<br/>(Skeleton + Activity Label)"]
    K -->|"Fall Detected"| M["Alert Dispatcher<br/>(alert: 1 → 0)"]
    M --> N["pyttsx3 Voice Alert"]
    M --> O["cv2.imwrite('final_fall.jpg')"]
    O --> P["sendmail.py<br/>(Gmail SMTP TLS :587)"]
```

---

## How Classification Works

For every frame where MediaPipe detects pose landmarks and YOLOv3-tiny detects at least one `person` (`confidence > 0.4`, `class_id == 0`, NMS thresholds `0.4` / `0.6`), the app computes:

- `hip_angle` = angle at `LEFT_HIP` formed by (`LEFT_SHOULDER`, `LEFT_HIP`, `LEFT_KNEE`)
- `knee_angle` = angle at `LEFT_KNEE` formed by (`LEFT_HIP`, `LEFT_KNEE`, `LEFT_ANKLE`)
- `hip_y` = mean normalized Y-coordinate of left and right hips *(smaller Y is higher in the image)*
- `knee_y` = mean normalized Y-coordinate of left and right knees
- `ratio` = `w / h` of the detected person bounding box

Angle calculation uses the dot-product formula with `np.clip(..., -1.0, 1.0)` to avoid floating-point domain errors:

$$
\theta = \arccos\!\left(\frac{\vec{ba} \cdot \vec{bc}}{\|\vec{ba}\|\,\|\vec{bc}\|}\right) \times \frac{180^\circ}{\pi}
$$

### Rule Thresholds

| Activity | Condition |
| :--- | :--- |
| **Standing** | `hip_angle > 160°` **and** `knee_angle > 160°` **and** `knee_y > hip_y` |
| **Sitting** | `90° < hip_angle < 160°` **and** `knee_angle < 140°` |
| **Walking** | `hip_angle < 140°` **and** `knee_angle > 150°` |
| **Fall Detected** | (`knee_y < hip_y` **and** `knee_angle < 90°`) **or** `isFall(w, h)` |
| **Unknown** | Fallback when no rule matches or no person/pose is detected |

> **Threshold difference:** `isFall(w, h)` uses `w / h >= 1.20` in **live camera mode** (`start_live_camera`) and `w / h >= 0.80` in **video file mode** (`browse_video`).

---

## Project Structure

```text
FallDetection/
├── login.py                         # Tkinter login window that launches fallwithui.py
├── fallwithui.py                    # Main GUI, YOLOv3-tiny + MediaPipe Pose detection & alerts
├── sendmail.py                      # Gmail SMTP (TLS port 587) alert mailer with image attachment
├── requirements.txt                 # Pinned Python 3.8 environment dependencies
├── yolov3-tiny.cfg                  # YOLOv3-tiny network configuration
├── yolov3-tiny.weights              # Pretrained YOLOv3-tiny weights (~35.4 MB)
├── coco.names                       # 80 COCO class labels (class 0 = person)
├── background.jpeg                  # Dashboard background artwork for fallwithui.py
├── images.png                       # Auxiliary image asset in project root
├── final_fall.jpg                   # Most recently captured fall snapshot (overwritten on alert)
├── aa.mp4                           # Sample action recognition reference video
├── bb.mp4                           # Sample indoor activity clip (standing, squat, sitting)
├── fall.mp4                         # Sample fall compilation clip for testing browse_video()
├── fall_detection_explainer.mp4     # Narrated explanation video for this project
└── docs/
    ├── assets/                      # UI and detection screenshots embedded in this README
    ├── elderly activity and fall detection with alert system using mediapipe synopsis.docx
    ├── elderly activity recognition and fall detection alert system report.docx
    └── methedology.docx
```

---

## Tech Stack

| Layer | Technology |
| :--- | :--- |
| Language | Python 3.8 (recommended based on `requirements.txt` pins) |
| Computer Vision | `opencv-python`, `opencv-contrib-python` (DNN module + UI display) |
| Pose Estimation | `mediapipe==0.10.5` (`mp.solutions.pose`) |
| Object Detection | YOLOv3-tiny (`yolov3-tiny.cfg`, `yolov3-tiny.weights`, `coco.names`) |
| Numerical Ops | `numpy==1.24.4` |
| Desktop UI | `tkinter`, `pillow==10.4.0` |
| Voice Alerts | `pyttsx3==2.81` (with `pywin32` / `comtypes` on Windows) |
| Email Alerts | Python standard library `smtplib`, `ssl`, `email.mime` |

---

## Getting Started

### 1. Prerequisites

- **Python 3.8** (note: `tensorflow==2.11.0`, `mediapipe==0.10.5`, and `pywin32==304` in `requirements.txt` target Python 3.8 on Windows).
- A working webcam (only required for **Detect from Live Camera**).
- Keep `yolov3-tiny.weights`, `yolov3-tiny.cfg`, `coco.names`, and `background.jpeg` in the same working directory where you run the scripts, since paths are loaded relatively.

### 2. Installation

```bash
git clone <your-repo-url>
cd FallDetection
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure Email Alerts (Important Security Step)

Before running fall detection on real footage, update `sendmail.py` to avoid committing or exposing credentials. Replace the hardcoded sender email, app password, and recipient list with environment variables:

```python
import os

sender_email = os.environ.get("FALL_ALERT_SENDER", "")
sender_name = os.environ.get("FALL_ALERT_SENDER_NAME", "Fall Detection Alert")
password = os.environ.get("FALL_ALERT_APP_PASSWORD", "")
receiver_emails = [e.strip() for e in os.environ.get("FALL_ALERT_RECEIVERS", "").split(",") if e.strip()]
```

Then set them in your terminal (example for PowerShell):

```powershell
$env:FALL_ALERT_SENDER = "your-sender@gmail.com"
$env:FALL_ALERT_APP_PASSWORD = "your-16-char-gmail-app-password"
$env:FALL_ALERT_RECEIVERS = "caregiver1@example.com,caregiver2@example.com"
```

> Gmail requires **2-Step Verification** and a generated **App Password** for SMTP authentication on `smtp.gmail.com:587`.

### 4. Run the Application

**Option A — Launch via Login Gate:**

```bash
python login.py
```

Default demo credentials defined in `login.py` (change before real use):
- **Username:** `admin`
- **Password:** `password123`

After signing in, `login.py` launches `fallwithui.py` automatically and closes the login window.

**Option B — Launch the Main Dashboard Directly:**

```bash
python fallwithui.py
```

From the dashboard:
- Click **Detect from Live Camera** to start webcam inference.
- Click **Browse Video** to select any `.mp4`, `.avi`, `.mov`, or `.mkv` file (such as `bb.mp4` or `fall.mp4`).
- Press **`q`** inside the OpenCV window to stop detection and return to the dashboard.

---


## Documentation

Additional academic project documentation is located under [`docs/`](docs/):
- `elderly activity and fall detection with alert system using mediapipe synopsis.docx` — project abstract, aim, problem statement, and objectives.
- `methedology.docx` — structured methodology covering acquisition, pose estimation, classification, alerting, and GUI.
- `elderly activity recognition and fall detection alert system report.docx` — full project report.

---

## Future Enhancements

- Temporal fall confirmation (require N consecutive fall frames or downward velocity spike to eliminate false positives from bending/lying down).
- Configurable cooldown timer for email/SMS alerts and optional Twilio / Telegram integration.
- Multi-person tracking with independent posture history per tracked ID.
- Web dashboard or mobile caregiver notifications.
- Automated unit tests for `calculate_angle()`, `isFall()`, and posture classification rules.

---

## Disclaimer

This project is an educational/prototype monitoring tool and **is not a certified medical device**. Always validate alert reliability in your target environment and never rely on it as the sole safeguard for vulnerable individuals.
