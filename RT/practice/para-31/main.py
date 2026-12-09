from pathlib import Path
import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import QApplication, QLabel, QMainWindow, QVBoxLayout, QWidget


RESOURCES = Path(__file__).resolve().with_name("resources")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Мир рыбалки — Каталог")
        self.resize(800, 600)
        self.setWindowIcon(QIcon(str(RESOURCES / "icon.ico")))
        self.setStyleSheet("""
            QMainWindow { background-color: #FFFFFF; }
            QLabel { color: #000000; font-family: Calibri; }
            QLabel#heading { font-size: 22px; font-weight: bold; }
        """)

        central = QWidget(self)
        layout = QVBoxLayout(central)
        layout.addStretch()

        logo = QLabel(alignment=Qt.AlignmentFlag.AlignCenter)
        logo.setPixmap(QPixmap(str(RESOURCES / "logo.png")).scaledToWidth(
            390, Qt.TransformationMode.SmoothTransformation
        ))
        layout.addWidget(logo)

        heading = QLabel(
            "Автоматизация продаж магазина «Мир рыбалки»",
            alignment=Qt.AlignmentFlag.AlignCenter,
        )
        heading.setObjectName("heading")
        layout.addWidget(heading)
<<<<<<< HEAD
=======
        version = QLabel('v1.0', alignment=Qt.AlignmentFlag.AlignCenter)
        version.setObjectName('version')
        layout.addWidget(version)
>>>>>>> e5ccdb08abaa72a5df896bd94f67c2eb26c3dd91
        layout.addStretch()
        self.setCentralWidget(central)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
