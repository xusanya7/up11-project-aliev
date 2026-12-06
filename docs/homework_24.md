# Домашнее задание №24. Импорт данных

Три набора учебных записей загружены в отдельную базу PostgreSQL. Скрипты создают независимые схемы и выполняют DDL и INSERT в одной транзакции.

Каждая схема содержит 8 таблиц. `COUNT(*)` подтвердил 1 категорию, 2 варианта, 1 роль, 3 модели, 4 складские позиции, 1 учебного пользователя, 1 заказ и 2 строки заказа. Проверка отклонила отрицательный остаток (23514) и ссылку на отсутствующий заказ (23503).

| Тема | Запуск | Журнал PostgreSQL | Кадры |
| --- | --- | --- | --- |
| Мир часов | [CREATE и INSERT](../src/db/homework_24/mir_chasov.sql) · [COUNT](../src/db/homework_24/counts_mir_chasov.sql) | [Журнал](../checks/homework-24/mir_chasov.txt) | [COUNT](../screenshots/homework-24/mir_chasov-sql-counts.png) · [Ограничения](../screenshots/homework-24/mir_chasov-sql-structure.png) |
| Книжный мир | [CREATE и INSERT](../src/db/homework_24/book_world.sql) · [COUNT](../src/db/homework_24/counts_book_world.sql) | [Журнал](../checks/homework-24/book_world.txt) | [COUNT](../screenshots/homework-24/book_world-sql-counts.png) · [Ограничения](../screenshots/homework-24/book_world-sql-structure.png) |
| ТехноМир | [CREATE и INSERT](../src/db/homework_24/techno_world.sql) · [COUNT](../src/db/homework_24/counts_techno_world.sql) | [Журнал](../checks/homework-24/techno_world.txt) | [COUNT](../screenshots/homework-24/techno_world-sql-counts.png) · [Ограничения](../screenshots/homework-24/techno_world-sql-structure.png) |

## Повторный запуск в чистой базе

```powershell
createdb mir_rybalki_homework_22_24
psql -X -v ON_ERROR_STOP=1 -d mir_rybalki_homework_22_24 -f src/db/homework_24/mir_chasov.sql
psql -X -v ON_ERROR_STOP=1 -d mir_rybalki_homework_22_24 -f src/db/homework_24/book_world.sql
psql -X -v ON_ERROR_STOP=1 -d mir_rybalki_homework_22_24 -f src/db/homework_24/techno_world.sql
psql -X -v ON_ERROR_STOP=1 -d mir_rybalki_homework_22_24 -f src/db/homework_24/check_homework.sql
```
