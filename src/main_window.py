from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import QLabel, QMainWindow, QVBoxLayout, QWidget

RESOURCES = Path(__file__).with_name('resources')
ALIGN_CENTER = Qt.AlignmentFlag.AlignCenter
STYLE = """
QMainWindow, QWidget#overview { background: white; color: #141c1f; }
QLabel { color: #141c1f; font: 14px Calibri; }
QLabel#heading { font-size: 24px; font-weight: bold; }
"""


class ConnectionWindow(QMainWindow):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.setWindowTitle('Мир рыбалки — PostgreSQL')
        self.setWindowIcon(QIcon(str(RESOURCES / 'icon.ico')))
        self.resize(680, 430)
        panel = QWidget()
        panel.setObjectName('overview')
        self.setStyleSheet(STYLE)
        body = QVBoxLayout(panel)
        body.addStretch()
        logo = QLabel(alignment=ALIGN_CENTER)
        logo.setPixmap(QPixmap(str(RESOURCES / 'logo.png')).scaledToWidth(350))
        body.addWidget(logo)
        heading = QLabel('Проверка соединения PostgreSQL', alignment=ALIGN_CENTER)
        heading.setObjectName('heading')
        body.addWidget(heading)
        count = db.execute_query('SELECT count(*) FROM public.products')[0][0]
        body.addWidget(QLabel(f'Пул 1–5 соединений · Получено моделей: {count}', alignment=ALIGN_CENTER))
        body.addStretch()
        self.setCentralWidget(panel)

    def closeEvent(self, event):
        self.db.close_all()
        event.accept()
