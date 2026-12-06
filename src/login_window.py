import psycopg2
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QMessageBox, QPushButton, QVBoxLayout, QWidget

from .database import DatabaseUnavailable
from .main_window import MainWindow, RESOURCES


class LoginWindow(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.user_id = None
        self.role_id = None
        self.main_window = None
        self.setWindowTitle('Мир рыбалки — Авторизация')
        self.resize(380, 230)
        self.setWindowIcon(QIcon(str(RESOURCES / 'icon.ico')))
        self.setStyleSheet('QWidget { font: 15px Calibri; } QLineEdit, QPushButton { padding: 6px; }')
        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 18, 22, 15)
        layout.addWidget(QLabel('Учебный вход по логину'))
        label = QLabel('Логин')
        self.login_input = QLineEdit()
        label.setBuddy(self.login_input)
        self.login_input.setPlaceholderText('Введите логин')
        layout.addWidget(label)
        layout.addWidget(self.login_input)
        self.login_input.returnPressed.connect(self.check_login)
        actions = QHBoxLayout()
        submit = QPushButton('Войти')
        submit.clicked.connect(self.check_login)
        cancel = QPushButton('Отмена')
        cancel.clicked.connect(self.close)
        actions.addWidget(submit)
        actions.addWidget(cancel)
        layout.addLayout(actions)

    def check_login(self):
        login = self.login_input.text().strip()
        if not login:
            QMessageBox.warning(self, 'Проверка логина', 'Введите логин.')
            self.login_input.setFocus()
            return
        try:
            result = self.db.find_user(login)
            if result is None:
                QMessageBox.warning(self, 'Проверка логина', 'Логин не найден.')
                return
            user_id, role_id = result
            window = MainWindow(self.db, role_id=role_id, login=login)
        except (DatabaseUnavailable, psycopg2.Error):
            QMessageBox.critical(self, 'Ошибка базы данных', 'Подключение к PostgreSQL недоступно.')
            return
        self.user_id = user_id
        self.role_id = role_id
        self.main_window = window
        window.show()
        self.close()
