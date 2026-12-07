"""Открыть реальные экраны на локальной учебной базе для проверки."""
import os
from pathlib import Path
import sys

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication

from src.database import Database
from src.login_window import LoginWindow
from src.main_window import MainWindow, configure_application


def main(stage):
    """Запустить один экран, сохранив штатные запросы и обработчики интерфейса."""
    app = QApplication(sys.argv[:1])
    configure_application(app)
    db = Database()
    app.aboutToQuit.connect(db.close_all)
    QTimer.singleShot(900000, app.quit)
    title = f'Мир рыбалки · Пара {stage}'

    def show(widget):
        """Показать окно и при необходимости снять его через экран Windows."""
        widget.show()
        folder = os.getenv('UP11_CAPTURE_DIR')
        if folder:
            target = Path(folder) / f'{stage}.png'
            def save_window():
                frame = widget.screen().grabWindow(widget.winId())
                if frame.isNull() or not frame.save(str(target)):
                    app.exit(1)
                    return
                widget.hide()
                QTimer.singleShot(100, app.quit)
            QTimer.singleShot(500, save_window)
    if stage == '41-110':
        form = LoginWindow(db)
        form.setWindowTitle(title)
        show(form)
        return app.exec()

    pick = {
        '40-89': (31,), '40-101': (2, 31), '40-114': (1, 2, 31), '40-130': (28, 29, 30, 31),
        '41-92': (1, 2), '41-126': (28, 29, 30, 31), '41-137': (1, 2),
    }
    role_id = 3 if stage.startswith(('40', '42')) or stage == '41-137' else None
    profile = db.find_profile('test_user_04') if role_id else None
    window = MainWindow(
        db, role_id=role_id, full_name=profile.full_name if profile else None,
        role_name=profile.role_name if profile else None, product_ids=pick.get(stage, ()),
        stock_lesson=stage.startswith('40'), highlight_price=stage.startswith('40'),
    )
    window.setWindowTitle(title)
    if stage in {'40-130', '41-126'}:
        window.resize(960, 860)
    if stage in {'42-104', '42-147', '42-159'}:
        window.sort.setCurrentIndex(2 if stage != '42-159' else 1)
    if stage in {'42-117', '42-147', '42-159', '42-174'}:
        window.categories.setCurrentIndex(window.categories.findData('Поплавки'))
    if stage == '42-129':
        window.search_input.setText('ОЗЕРО')
    if stage in {'42-147', '42-159'}:
        window.search_input.setText('ПОПЛАВОК')
    if stage == '42-174':
        window.manufacturers.setCurrentIndex(window.manufacturers.findData(window.products[0].manufacturer))
        window.sort.setCurrentIndex(3)
    show(window)
    return app.exec()


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
