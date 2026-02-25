# # CODE FOR DETECTION AND DISPLACEMENT ESTIMATION OF A CAR USING YOLOv8 AND PYQT5
# import sys
# import cv2
# import numpy as np
# from PyQt5.QtWidgets import (
#     QApplication, QWidget, QLabel, QPushButton,
#     QVBoxLayout, QHBoxLayout, QFileDialog
# )
# from PyQt5.QtGui import QPixmap, QImage
# from PyQt5.QtCore import Qt
# from ultralytics import YOLO

# MODEL = "yolov8n.pt"

# class ImageViewer(QWidget):
#     def __init__(self):
#         super().__init__()

#         self.setWindowTitle("Car Displacement Estimation")
#         self.setGeometry(200, 100, 1100, 650)

#         self.model = YOLO(MODEL)

#         self.img1 = None
#         self.img2 = None
#         self.centroid1 = None
#         self.centroid2 = None

#         # UI
#         self.image_label = QLabel(self)
#         self.image_label.setAlignment(Qt.AlignCenter)

#         self.status_label = QLabel("Load two images", self)
#         self.status_label.setAlignment(Qt.AlignCenter)
#         self.status_label.setStyleSheet("font-size:16px; font-weight:bold;")

#         # Buttons
#         self.btn_img1 = QPushButton("Open Image 1")
#         self.btn_img2 = QPushButton("Open Image 2")
#         self.btn_calc = QPushButton("Calculate Displacement")

#         self.btn_img1.clicked.connect(self.load_image1)
#         self.btn_img2.clicked.connect(self.load_image2)
#         self.btn_calc.clicked.connect(self.calculate_displacement)

#         # Left panel
#         left_panel = QVBoxLayout()
#         left_panel.addWidget(self.btn_img1)
#         left_panel.addWidget(self.btn_img2)
#         left_panel.addWidget(self.btn_calc)
#         left_panel.addStretch()

#         main_layout = QHBoxLayout()
#         main_layout.addLayout(left_panel)
#         main_layout.addWidget(self.image_label)
#         main_layout.addWidget(self.status_label)

#         self.setLayout(main_layout)

#     # ------------------------------------
#     def load_image1(self):
#         path, _ = QFileDialog.getOpenFileName(
#             self, "Select Image 1", "", "Images (*.png *.jpg *.jpeg)"
#         )
#         if path:
#             self.img1 = cv2.imread(path)
#             self.centroid1, img_draw = self.detect_car_and_centroid(self.img1)
#             self.display_image(img_draw)
#             self.status_label.setText("Image 1 loaded")

#     # ------------------------------------
#     def load_image2(self):
#         path, _ = QFileDialog.getOpenFileName(
#             self, "Select Image 2", "", "Images (*.png *.jpg *.jpeg)"
#         )
#         if path:
#             self.img2 = cv2.imread(path)
#             self.centroid2, img_draw = self.detect_car_and_centroid(self.img2)
#             self.display_image(img_draw)
#             self.status_label.setText("Image 2 loaded")

#     # ------------------------------------
#     def detect_car_and_centroid(self, img):
#         results = self.model(img)[0]

#         for box in results.boxes:
#             cls = int(box.cls)
#             if results.names[cls] == "car":
#                 x1, y1, x2, y2 = map(int, box.xyxy[0])

#                 cx = int((x1 + x2) / 2)
#                 cy = int((y1 + y2) / 2)

#                 cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
#                 cv2.circle(img, (cx, cy), 6, (0, 0, 255), -1)

#                 return (cx, cy), img

#         return None, img

#     # ------------------------------------
#     def calculate_displacement(self):
#         if self.centroid1 is None or self.centroid2 is None:
#             self.status_label.setText("Car not detected in both images")
#             return

#         dx = self.centroid2[0] - self.centroid1[0]
#         dy = self.centroid2[1] - self.centroid1[1]
#         distance = np.sqrt(dx**2 + dy**2)

#         self.status_label.setText(
#             f"ΔX: {dx}px | ΔY: {dy}px | Distance: {distance:.2f}px"
#         )

#     # ------------------------------------
#     def display_image(self, img):
#         img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
#         h, w, ch = img_rgb.shape
#         qt_img = QImage(
#             img_rgb.data, w, h, ch * w, QImage.Format_RGB888
#         )
#         pixmap = QPixmap.fromImage(qt_img).scaled(
#             750, 550, Qt.KeepAspectRatio
#         )
#         self.image_label.setPixmap(pixmap)


# # Run App
# app = QApplication(sys.argv)
# window = ImageViewer()
# window.show()
# sys.exit(app.exec_())



# # CODE FOR LIVE CAMERA VIEWER WITH RECORDING AND IMAGE CAPTURE USING PYQT5 AND YOLOv8

# import sys
# import cv2
# import time
# import numpy as np
# from PyQt5.QtWidgets import (
#     QApplication, QWidget, QLabel, QPushButton,
#     QVBoxLayout, QHBoxLayout
# )
# from PyQt5.QtGui import QPixmap, QImage
# from PyQt5.QtCore import Qt, QTimer
# from ultralytics import YOLO

# MODEL = "yolov8n.pt"

# class ImageViewer(QWidget):
#     def __init__(self):
#         super().__init__()

#         self.setWindowTitle("Raspberry Pi Vision Dashboard")
#         self.setGeometry(100, 100, 1200, 700)

#         # YOLO
#         self.model = YOLO(MODEL)

#         # Camera
#         self.cap = None
#         self.timer = QTimer()
#         self.timer.timeout.connect(self.update_frame)

#         self.recording = False
#         self.video_writer = None
#         self.current_frame = None

#         # UI
#         self.image_label = QLabel()
#         self.image_label.setAlignment(Qt.AlignCenter)

#         self.status = QLabel("Idle")
#         self.status.setAlignment(Qt.AlignCenter)
#         self.status.setStyleSheet("font-size:16px;font-weight:bold")

#         # Buttons
#         self.btn_start = QPushButton("▶ Start Live")
#         self.btn_stop = QPushButton("⏹ Stop Live")
#         self.btn_record = QPushButton("⏺ Start Recording")
#         self.btn_capture = QPushButton("📸 Capture Image")

#         self.btn_start.clicked.connect(self.start_camera)
#         self.btn_stop.clicked.connect(self.stop_camera)
#         self.btn_record.clicked.connect(self.toggle_recording)
#         self.btn_capture.clicked.connect(self.capture_image)

#         left = QVBoxLayout()
#         left.addWidget(self.btn_start)
#         left.addWidget(self.btn_stop)
#         left.addWidget(self.btn_record)
#         left.addWidget(self.btn_capture)
#         left.addStretch()

#         main = QHBoxLayout()
#         main.addLayout(left)
#         main.addWidget(self.image_label)
#         main.addWidget(self.status)

#         self.setLayout(main)

#     # ---------------------------------
#     def start_camera(self):
#         self.cap = cv2.VideoCapture(0)
#         self.timer.start(30)
#         self.status.setText("Live camera started")

#     # ---------------------------------
#     def stop_camera(self):
#         self.timer.stop()
#         if self.cap:
#             self.cap.release()
#         if self.recording:
#             self.toggle_recording()
#         self.status.setText("Camera stopped")

#     # ---------------------------------
#     def update_frame(self):
#         ret, frame = self.cap.read()
#         if not ret:
#             return

#         self.current_frame = frame.copy()

#         # YOLO inference (optional)
#         results = self.model(frame, conf=0.4, verbose=False)[0]
#         for box in results.boxes:
#             cls = int(box.cls)
#             if results.names[cls] == "car":
#                 x1, y1, x2, y2 = map(int, box.xyxy[0])
#                 cv2.rectangle(frame, (x1,y1), (x2,y2), (0,255,0), 2)

#         if self.recording:
#             self.video_writer.write(frame)

#         self.display_image(frame)

#     # ---------------------------------
#     def toggle_recording(self):
#         if not self.recording:
#             fourcc = cv2.VideoWriter_fourcc(*'XVID')
#             name = f"record_{int(time.time())}.avi"
#             self.video_writer = cv2.VideoWriter(
#                 name, fourcc, 20.0, (640,480)
#             )
#             self.recording = True
#             self.btn_record.setText("⏹ Stop Recording")
#             self.status.setText("Recording...")
#         else:
#             self.recording = False
#             self.video_writer.release()
#             self.btn_record.setText("⏺ Start Recording")
#             self.status.setText("Recording saved")

#     # ---------------------------------
#     def capture_image(self):
#         if self.current_frame is not None:
#             name = f"capture_{int(time.time())}.jpg"
#             cv2.imwrite(name, self.current_frame)
#             self.status.setText("Image captured")

#     # ---------------------------------
#     def display_image(self, img):
#         img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
#         h, w, ch = img.shape
#         qt_img = QImage(img.data, w, h, ch*w, QImage.Format_RGB888)
#         pix = QPixmap.fromImage(qt_img).scaled(
#             800, 600, Qt.KeepAspectRatio
#         )
#         self.image_label.setPixmap(pix)


# app = QApplication(sys.argv)
# win = ImageViewer()
# win.show()
# sys.exit(app.exec_())





# CODE FOR REAL-TIME YOLO DASHBOARD WITH RECORDING AND IMAGE CAPTURE USING PYQT5 ON RASPBERRY PI


import sys
import cv2
import time
import numpy as np
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout
)
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtCore import Qt, QTimer
from ultralytics import YOLO

# ---------------- CONFIG ----------------
MODEL_PATH = "yolov8n.pt"     # COCO dataset (80 classes)
CONF_THRES = 0.25             # low for RPi
IMG_SIZE = 416
MOTION_AREA_THRES = 1200      # tune for flying objects
# ----------------------------------------


class VisionDashboard(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Generalized Object & Motion Detection (RPi)")
        self.setGeometry(100, 100, 1200, 700)

        # Load YOLO once
        self.model = YOLO(MODEL_PATH)

        # Camera
        self.cap = None
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)

        # Motion detection
        self.prev_gray = None

        # Recording
        self.recording = False
        self.video_writer = None
        self.current_frame = None

        # UI
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)

        self.status = QLabel("Idle")
        self.status.setAlignment(Qt.AlignCenter)
        self.status.setStyleSheet("font-size:16px;font-weight:bold")

        # Buttons
        self.btn_start = QPushButton("▶ Start Live")
        self.btn_stop = QPushButton("⏹ Stop Live")
        self.btn_record = QPushButton("⏺ Start Recording")
        self.btn_capture = QPushButton("📸 Capture Image")

        self.btn_start.clicked.connect(self.start_camera)
        self.btn_stop.clicked.connect(self.stop_camera)
        self.btn_record.clicked.connect(self.toggle_recording)
        self.btn_capture.clicked.connect(self.capture_image)

        # Layout
        left = QVBoxLayout()
        left.addWidget(self.btn_start)
        left.addWidget(self.btn_stop)
        left.addWidget(self.btn_record)
        left.addWidget(self.btn_capture)
        left.addStretch()

        main = QHBoxLayout()
        main.addLayout(left)
        main.addWidget(self.image_label)
        main.addWidget(self.status)

        self.setLayout(main)

    # ------------------------------------------------
    def start_camera(self):
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.timer.start(30)
        self.status.setText("Live camera started")

    # ------------------------------------------------
    def stop_camera(self):
        self.timer.stop()
        if self.cap:
            self.cap.release()
        if self.recording:
            self.toggle_recording()
        self.prev_gray = None
        self.status.setText("Camera stopped")

    # ------------------------------------------------
    def update_frame(self):
        ret, frame = self.cap.read()
        if not ret:
            return

        self.current_frame = frame.copy()

        # ---------------- YOLO DETECTION ----------------
        results = self.model(
            frame, imgsz=IMG_SIZE, conf=CONF_THRES, verbose=False
        )[0]

        for box in results.boxes:
            cls_id = int(box.cls[0])
            label = results.names[cls_id]
            conf = float(box.conf[0])

            x1, y1, x2, y2 = map(int, box.xyxy[0])

            cv2.rectangle(frame, (x1, y1), (x2, y2),
                          (0, 255, 0), 2)
            cv2.putText(frame,
                        f"{label} {conf:.2f}",
                        (x1, y1 - 8),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.5, (0, 255, 0), 2)

        # ---------------- MOTION DETECTION ----------------
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (21, 21), 0)

        if self.prev_gray is None:
            self.prev_gray = gray
            self.display_frame(frame)
            return

        diff = cv2.absdiff(self.prev_gray, gray)
        thresh = cv2.threshold(diff, 25, 255, cv2.THRESH_BINARY)[1]
        thresh = cv2.dilate(thresh, None, iterations=2)

        contours, _ = cv2.findContours(
            thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )

        for cnt in contours:
            if cv2.contourArea(cnt) < MOTION_AREA_THRES:
                continue

            x, y, w, h = cv2.boundingRect(cnt)
            cv2.rectangle(frame, (x, y), (x + w, y + h),
                          (0, 0, 255), 2)
            cv2.putText(frame,
                        "MOVING OBJECT",
                        (x, y - 5),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.5, (0, 0, 255), 2)

        self.prev_gray = gray

        # Recording
        if self.recording:
            self.video_writer.write(frame)

        self.display_frame(frame)

    # ------------------------------------------------
    def toggle_recording(self):
        if not self.recording:
            fourcc = cv2.VideoWriter_fourcc(*'XVID')
            filename = f"record_{int(time.time())}.avi"
            self.video_writer = cv2.VideoWriter(
                filename, fourcc, 20.0, (640, 480)
            )
            self.recording = True
            self.btn_record.setText("⏹ Stop Recording")
            self.status.setText("Recording...")
        else:
            self.recording = False
            self.video_writer.release()
            self.btn_record.setText("⏺ Start Recording")
            self.status.setText("Recording saved")

    # ------------------------------------------------
    def capture_image(self):
        if self.current_frame is not None:
            filename = f"capture_{int(time.time())}.jpg"
            cv2.imwrite(filename, self.current_frame)
            self.status.setText("Image captured")

    # ------------------------------------------------
    def display_frame(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        qt_img = QImage(rgb.data, w, h, ch * w,
                        QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qt_img).scaled(
            800, 600, Qt.KeepAspectRatio
        )
        self.image_label.setPixmap(pixmap)


# ---------------- RUN APP ----------------
app = QApplication(sys.argv)
win = VisionDashboard()
win.show()
sys.exit(app.exec_())
