import sys
import cv2
import time
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QInputDialog, QMessageBox
)
from PyQt5.QtGui import QPixmap, QImage
from PyQt5.QtCore import Qt, QTimer

BASE_DIR = "/home/drt-abhyuday/rpi_vision_dashboard"
CAPTURE_DIR = f"{BASE_DIR}/captures"
RECORD_DIR = f"{BASE_DIR}/recordings"

class CameraDashboard(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Raspberry Pi Camera Dashboard")
        self.setGeometry(100, 100, 1200, 700)

        # Camera
        self.cap = None
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)

        self.recording = False
        self.video_writer = None
        self.current_frame = None
        self.record_name = None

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
        controls = QVBoxLayout()
        controls.addWidget(self.btn_start)
        controls.addWidget(self.btn_stop)
        controls.addWidget(self.btn_record)
        controls.addWidget(self.btn_capture)
        controls.addStretch()

        main = QHBoxLayout()
        main.addLayout(controls)
        main.addWidget(self.image_label)
        main.addWidget(self.status)

        self.setLayout(main)

    # ------------------------------
    def start_camera(self):
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.timer.start(30)
        self.status.setText("Live camera started")

    # ------------------------------
    def stop_camera(self):
        self.timer.stop()
        if self.cap:
            self.cap.release()
        if self.recording:
            self.stop_recording()
        self.status.setText("Camera stopped")

    # ------------------------------
    def update_frame(self):
        ret, frame = self.cap.read()
        if not ret:
            return

        self.current_frame = frame.copy()

        if self.recording:
            self.video_writer.write(frame)

        self.display_image(frame)

    # ------------------------------
    def toggle_recording(self):
        if not self.recording:
            name, ok = QInputDialog.getText(
                self, "Recording Name", "Enter video name:"
            )
            if not ok or not name.strip():
                QMessageBox.warning(self, "Cancelled", "Recording cancelled")
                return

            filename = f"{RECORD_DIR}/{name}_{int(time.time())}.avi"
            fourcc = cv2.VideoWriter_fourcc(*'XVID')
            self.video_writer = cv2.VideoWriter(
                filename, fourcc, 20.0, (640, 480)
            )
            self.recording = True
            self.btn_record.setText("⏹ Stop Recording")
            self.status.setText(f"Recording: {name}")
        else:
            self.stop_recording()

    # ------------------------------
    def stop_recording(self):
        self.recording = False
        self.video_writer.release()
        self.btn_record.setText("⏺ Start Recording")
        self.status.setText("Recording saved")

    # ------------------------------
    def capture_image(self):
        if self.current_frame is None:
            return

        name, ok = QInputDialog.getText(
            self, "Capture Image", "Enter image name:"
        )
        if not ok or not name.strip():
            QMessageBox.warning(self, "Cancelled", "Capture cancelled")
            return

        filename = f"{CAPTURE_DIR}/{name}_{int(time.time())}.jpg"
        cv2.imwrite(filename, self.current_frame)
        self.status.setText(f"Image saved: {name}")

    # ------------------------------
    def display_image(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        qt_img = QImage(rgb.data, w, h, ch * w, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qt_img).scaled(
            800, 600, Qt.KeepAspectRatio
        )
        self.image_label.setPixmap(pixmap)


app = QApplication(sys.argv)
window = CameraDashboard()
window.show()
sys.exit(app.exec_())




