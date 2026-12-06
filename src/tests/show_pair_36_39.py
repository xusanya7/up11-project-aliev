"""Open actual Qt screens on the synthetic local course database."""
import os
import sys
from decimal import Decimal

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QLabel, QMessageBox, QVBoxLayout, QWidget

from src.database import Database
from src.login_window import LoginWindow
from src.main_window import MainWindow, STYLE, create_card


def main(stage):
    db = Database()
    app = QApplication(sys.argv[:1])
    app.aboutToQuit.connect(db.close_all)
    QTimer.singleShot(900000, app.quit)
    title = f'Мир рыбалки · Пара {stage}' + os.getenv('UP11_REVIEW_SUFFIX', '')
    sessions = {'36-04':'test_user_04', '36-05':None, '36-06':'test_user_01', '36-manager':'test_user_02',
                '37-03':'test_user_03', '37-04':'test_user_04', '37-05':'test_user_04',
                '37-06':'test_user_04', '37-07':'test_user_01'}
    if stage in sessions:
        form = LoginWindow(db)
        form.show()

        def open_session():
            login = sessions[stage]
            if login is None:
                form.close()
            else:
                form.login_input.setText(login)
                form.check_login()
            window = form.main_window
            assert window is not None
            window.setWindowTitle(title)
            if stage == '37-05':
                QTimer.singleShot(300, window.logout)
            if stage == '37-06':
                def confirm():
                    for widget in app.topLevelWidgets():
                        if isinstance(widget, QMessageBox) and widget.isVisible():
                            widget.button(QMessageBox.StandardButton.Yes).click()
                            return
                QTimer.singleShot(500, confirm)
                window.logout()
                if window.login_window is not None:
                    window.login_window.setWindowTitle(title)

        QTimer.singleShot(180, open_session)
    elif stage=='38-133':
        window=QWidget()
        window.setWindowTitle(title)
        window.setStyleSheet('QWidget { background: white; }'+STYLE)
        body=QVBoxLayout(window)
        note=QLabel('Домашнее задание · демонстрационная скидка 35%')
        note.setObjectName('heading')
        body.addWidget(note)
        model=db.get_products()[2]
        body.addWidget(create_card(model, highlight_price=True, training_price=model.base_price*Decimal('0.65')))
        body.addStretch()
        window.resize(870, 260)
        window.show()
    else:
        picks={'38-106':(1,2), '39-97':(2,), '39-117':(1,), '39-128':(1,2,3), '39-144':(28,29,30,31)}
        window=MainWindow(db, product_ids=picks[stage], highlight_price=stage.startswith('38'))
        window.setWindowTitle(title)
        if stage=='39-144':
            window.sort.setCurrentIndex(2)
        window.show()
    return app.exec()


if __name__=='__main__':
    sys.exit(main(sys.argv[1]))
