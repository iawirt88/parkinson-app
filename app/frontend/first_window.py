from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton
)
from PyQt6.QtCore import Qt
from app.backend.main import Main
from app.frontend.interface import MainWindow
from app.frontend.patient_interface import PatientWindow


class FirstWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Parkinson App")
        self.resize(400, 200)
        self.window = None
        self.backend = None
        layout = QVBoxLayout(self)

        title = QLabel("Выберите режим работы")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        doctor_button = QPushButton("Медицинский работник")
        patient_button = QPushButton("Пользователь")

        layout.addWidget(title)
        layout.addWidget(doctor_button)
        layout.addWidget(patient_button)

        doctor_button.clicked.connect(self.open_doctor)
        patient_button.clicked.connect(self.open_patient)

        self.setStyleSheet("""
            QWidget {
                background-color: white;
                color: black;
                font-size: 14px;
            }

            QPushButton {
                background-color: lightblue;
                border: 1px solid gray;
                border-radius: 5px;
                padding: 10px;
            }

            QPushButton:hover {
                background-color: lightgray;
            }
        """)

    def open_doctor(self):
        self.window = MainWindow()
        self.backend = Main(self.window)
        self.window.show()
        self.hide()

    def open_patient(self):
        self.window = PatientWindow()
        self.window.show()
        self.hide()
    