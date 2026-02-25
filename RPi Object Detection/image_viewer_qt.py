# import sys
# import os
# from PyQt5.QtWidgets import (
#     QApplication, QWidget, QLabel, QPushButton,
#     QVBoxLayout, QHBoxLayout, QFileDialog
# )
# from PyQt5.QtGui import QPixmap, QImage
# from PyQt5.QtCore import Qt
# from ultralytics import YOLO
# import cv2
# import numpy as np

# MODEL = "yolov8n.pt"   # pretrained model

# class ImageViewer(QWidget):
#     def __init__(self):
#         super().__init__()

#         self.setWindowTitle("Object Detection GUI")
#         self.setGeometry(200, 100, 900, 600)

#         # Load YOLO
#         self.model = YOLO(MODEL)

#         self.image_path = None

#         # UI Components
#         self.image_label = QLabel(self)
#         self.image_label.setAlignment(Qt.AlignCenter)


#         self.status_label = QLabel("Select an image", self)
#         self.status_label.setAlignment(Qt.AlignCenter)

        
#         self.status_label.setStyleSheet("font-size: 16px; font-weight: bold;")

#         # Buttons
#         self.btn_open = QPushButton("Open Image")
#         self.btn_detect = QPushButton("Detect Cars")

#         self.btn_open.clicked.connect(self.open_image)
#         self.btn_detect.clicked.connect(self.detect_objects)

#         # Left Panel Layout
#         left_panel = QVBoxLayout()
#         left_panel.addWidget(self.btn_open)
#         left_panel.addWidget(self.btn_detect)
#         left_panel.addStretch()

#         # Main Layout
#         main_layout = QHBoxLayout()
#         main_layout.addLayout(left_panel)
#         main_layout.addWidget(self.image_label)
#         main_layout.addWidget(self.status_label)

#         self.setLayout(main_layout)

#     def open_image(self):
#         file_path, _ = QFileDialog.getOpenFileName(
#             self, "Select Image", "", "Images (*.png *.jpg *.jpeg)"
#         )
#         if file_path:
#             self.image_path = file_path
#             pixmap = QPixmap(file_path).scaled(700, 500, Qt.KeepAspectRatio)
#             self.image_label.setPixmap(pixmap)
#             self.status_label.setText("Image Loaded. Click Detect.")

#     def detect_objects(self):
#         if not self.image_path:
#             self.status_label.setText("Please select an image first!")
#             return

#         results = self.model(self.image_path)[0]

#         img = cv2.imread(self.image_path)
#         car_count = 0

#         for box in results.boxes:
#             cls = int(box.cls)
#             if results.names[cls] == "car":
#                 car_count += 1
#                 x1, y1, x2, y2 = map(int, box.xyxy[0])
#                 cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)

#         # Convert for display
#         img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
#         h, w, ch = img_rgb.shape
#         bytes_per_line = ch * w
#         qt_img = QImage(img_rgb.data, w, h, bytes_per_line, QImage.Format_RGB888)
#         pixmap = QPixmap.fromImage(qt_img).scaled(700, 500, Qt.KeepAspectRatio)

#         self.image_label.setPixmap(pixmap)

#         if car_count == 0:
#             self.status_label.setText("No object detected.")
#         else:
#             self.status_label.setText(f"Cars detected: {car_count}")


# # Run App
# app = QApplication(sys.argv)
# window = ImageViewer()
# window.show()
# sys.exit(app.exec_())

import sys
import cv2
import numpy as np
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QFileDialog
)
from PyQt5.QtGui import QPixmap, QImage
from PyQt5.QtCore import Qt
from ultralytics import YOLO

MODEL = "yolov8n.pt"

class ImageViewer(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Car Displacement Estimation")
        self.setGeometry(200, 100, 1100, 650)

        self.model = YOLO(MODEL)

        self.img1 = None
        self.img2 = None
        self.centroid1 = None
        self.centroid2 = None

        # UI
        self.image_label = QLabel(self)
        self.image_label.setAlignment(Qt.AlignCenter)

        self.status_label = QLabel("Load two images", self)
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("font-size:16px; font-weight:bold;")

        # Buttons
        self.btn_img1 = QPushButton("Open Image 1")
        self.btn_img2 = QPushButton("Open Image 2")
        self.btn_calc = QPushButton("Calculate Displacement")

        self.btn_img1.clicked.connect(self.load_image1)
        self.btn_img2.clicked.connect(self.load_image2)
        self.btn_calc.clicked.connect(self.calculate_displacement)

        # Left panel
        left_panel = QVBoxLayout()
        left_panel.addWidget(self.btn_img1)
        left_panel.addWidget(self.btn_img2)
        left_panel.addWidget(self.btn_calc)
        left_panel.addStretch()

        main_layout = QHBoxLayout()
        main_layout.addLayout(left_panel)
        main_layout.addWidget(self.image_label)
        main_layout.addWidget(self.status_label)

        self.setLayout(main_layout)

    # ------------------------------------
    def load_image1(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Image 1", "", "Images (*.png *.jpg *.jpeg)"
        )
        if path:
            self.img1 = cv2.imread(path)
            self.centroid1, img_draw = self.detect_car_and_centroid(self.img1)
            self.display_image(img_draw)
            self.status_label.setText("Image 1 loaded")

    # ------------------------------------
    def load_image2(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Image 2", "", "Images (*.png *.jpg *.jpeg)"
        )
        if path:
            self.img2 = cv2.imread(path)
            self.centroid2, img_draw = self.detect_car_and_centroid(self.img2)
            self.display_image(img_draw)
            self.status_label.setText("Image 2 loaded")

    # ------------------------------------
    def detect_car_and_centroid(self, img):
        results = self.model(img)[0]

        for box in results.boxes:
            cls = int(box.cls)
            if results.names[cls] == "car":
                x1, y1, x2, y2 = map(int, box.xyxy[0])

                cx = int((x1 + x2) / 2)
                cy = int((y1 + y2) / 2)

                cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.circle(img, (cx, cy), 6, (0, 0, 255), -1)

                return (cx, cy), img

        return None, img

    # ------------------------------------
    def calculate_displacement(self):
        if self.centroid1 is None or self.centroid2 is None:
            self.status_label.setText("Car not detected in both images")
            return

        dx = self.centroid2[0] - self.centroid1[0]
        dy = self.centroid2[1] - self.centroid1[1]
        distance = np.sqrt(dx**2 + dy**2)

        self.status_label.setText(
            f"ΔX: {dx}px | ΔY: {dy}px | Distance: {distance:.2f}px"
        )

    # ------------------------------------
    def display_image(self, img):
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        h, w, ch = img_rgb.shape
        qt_img = QImage(
            img_rgb.data, w, h, ch * w, QImage.Format_RGB888
        )
        pixmap = QPixmap.fromImage(qt_img).scaled(
            750, 550, Qt.KeepAspectRatio
        )
        self.image_label.setPixmap(pixmap)


# Run App
app = QApplication(sys.argv)
window = ImageViewer()
window.show()
sys.exit(app.exec_())
