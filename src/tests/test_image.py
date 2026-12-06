from pathlib import Path

from PySide6.QtWidgets import QApplication

from src.main_window import RESOURCES, load_product_image


def main():
    app = QApplication([])
    cases = [('IMG_15_001.png', False), ('DEMO_MISSING.png', True), (None, True)]
    assert (RESOURCES / 'picture.png').is_file()
    print('resources/picture.png существует.')
    for name, expected in cases:
        exists = bool(name and (RESOURCES / 'Images' / name).is_file())
        pixmap, fallback = load_product_image(name)
        assert not pixmap.isNull() and expected == fallback
        print(f'{name or "NULL"}: файл {"есть" if exists else "отсутствует"}; '
              f'загружено {"picture.png" if fallback else name}.')


if __name__ == '__main__':
    main()
