import sys

import psycopg2
from PySide6.QtWidgets import QApplication, QMessageBox

from .database import Database, DatabaseUnavailable
from .main_window import ConnectionWindow


def main():
    app = QApplication(sys.argv[:1])
    db = Database()
    app.aboutToQuit.connect(db.close_all)
    try:
        window = ConnectionWindow(db)
    except (DatabaseUnavailable, psycopg2.Error):
        QMessageBox.critical(None, 'Ошибка базы данных', 'Подключение к PostgreSQL недоступно.')
        db.close_all()
        return 2
    window.show()
    return app.exec()


if __name__ == '__main__':
    sys.exit(main())
