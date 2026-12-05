# Мир рыбалки

Учебный проект Алыев Гусейн Саххат Оглы, 3-ИП-1-24. Вариант 15.

## Запуск в Windows

1. Создайте пустую базу `mir_rybalki` на PostgreSQL 18.6 через pgAdmin либо запустите `src/db/01_create_database.sql` из базы `postgres`. Для уже заполненной базы используйте отдельное имя.
2. Откройте Query Tool для новой базы, выполните `src/db/mir_rybalki.sql` и проверьте результат скриптами `04_check_structure.sql` и `05_check_constraints.sql`.
3. Создайте окружение командами `py -3.13 -m venv .venv` и `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`.
4. Запустите `run_app.bat`. Для отдельной базы укажите её имя в переменной `PGDATABASE`. Параметры подключения читаются из `PGHOST`, `PGPORT`, `PGDATABASE` и `PGUSER`. Пароль PostgreSQL можно ввести в приложении.
5. Для демонстрации по очереди выберите гостевой режим, учебный логин `client01`, `manager1` и `admin`. На экране каталога сверяйте доступные операции для каждой роли.

## Сборка

Установите `PyInstaller==6.21.0` в то же окружение и выполните `.\build_app.ps1`. Запускайте `dist/variant15/FishingWorld/FishingWorld.exe` рядом с папкой `_internal`.

## Материалы

- [Тетрадь 22](<RT/workbooks/РТ УП11 пара 22 Алыев Гусейн 3-ИП-1-24.docx>) · [Экспорт ER-диаграммы PNG](docs/ERD_mir_rybalki.png)
- [Тетрадь 23](<RT/workbooks/РТ УП11 пара 23 Алыев Гусейн 3-ИП-1-24.docx>) · [Исходник Draw.io](docs/ERD_mir_rybalki.drawio) · [PDF](docs/ERD_mir_rybalki_para23.pdf)
- [Тетрадь 24](<RT/workbooks/РТ УП11 пара 24 Алыев Гусейн 3-ИП-1-24.docx>) · [Скрипт развёртывания](src/db/mir_rybalki.sql)
- [Результаты тестов](TEST_REPORT.md) · [Текущий прогресс](PROGRESS.md)
- [Подготовка к защите и замеры](Defense/README.md)
