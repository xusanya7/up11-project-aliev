import PyInstaller
import PySide6
import psycopg2
from PySide6.QtWidgets import QApplication


if __name__ == "__main__":
    print(f"PySide6: {PySide6.__version__}")
    print(f"psycopg2: {psycopg2.__version__.split()[0]}")
    print(f"PyInstaller: {PyInstaller.__version__}")
    print(f"Компонент Qt: {QApplication.__name__}")
    print("Все библиотеки работают!")
