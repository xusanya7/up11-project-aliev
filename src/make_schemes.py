from pathlib import Path
from xml.etree import ElementTree as ET


OUT = Path(__file__).parents[1] / "docs"
OUT.mkdir(exist_ok=True)
FILE = ET.Element("mxfile", {"host": "Electron", "agent": "draw.io"})
STYLES = {
    "start": "ellipse;fillColor=#d5e8d4;strokeColor=#5d8e60;",
    "input": "shape=parallelogram;perimeter=parallelogramPerimeter;fillColor=#dae8fc;strokeColor=#6c8ebf;",
    "task": "rounded=1;fillColor=#e8eff6;strokeColor=#5c7c97;",
    "question": "rhombus;fillColor=#fff2cc;strokeColor=#99742e;",
    "error": "rounded=1;fillColor=#f8cecc;strokeColor=#b85450;",
}


def new_scheme(number, name, cells, links):
    diagram = ET.SubElement(FILE, "diagram", id=f"p28-{number}", name=name)
    graph = ET.SubElement(diagram, "mxGraphModel", grid="0", page="0", pageWidth="1169", pageHeight="827", background="#ffffff")
    root = ET.SubElement(graph, "root")
    ET.SubElement(root, "mxCell", id="0")
    ET.SubElement(root, "mxCell", id="1", parent="0")
    ET.SubElement(
        ET.SubElement(root, "mxCell", id="title", parent="1", vertex="1",
                      value=f"Мир рыбалки · {name}", style="text;fontSize=23;fontStyle=1;align=left;fontColor=#17324d;"),
        "mxGeometry", {"x": "24", "y": "12", "width": "730", "height": "37", "as": "geometry"},
    )
    for key, label, kind, x, y, width, height in cells:
        cell = ET.SubElement(root, "mxCell", id=key, parent="1", vertex="1", value=label,
                             style=STYLES[kind] + "whiteSpace=wrap;html=0;fontSize=15;fontColor=#17324d;")
        ET.SubElement(cell, "mxGeometry", {"x": str(x), "y": str(y), "width": str(width),
                                         "height": str(height), "as": "geometry"})
    for index, (source, target, label, side) in enumerate(links):
        direction = {
            "down": "exitX=0.5;exitY=1;entryX=0.5;entryY=0;",
            "right": "exitX=1;exitY=0.5;entryX=0;entryY=0.5;",
            "left": "exitX=0;exitY=0.5;entryX=1;entryY=0.5;",
            "around_right": "exitX=1;exitY=0.5;entryX=1;entryY=0.5;",
            "join_left": "exitX=0.5;exitY=1;entryX=0;entryY=0.5;",
            "join_right": "exitX=0.5;exitY=1;entryX=1;entryY=0.5;",
        }[side]
        link = ET.SubElement(
            root, "mxCell", id=f"edge{index}", parent="1", edge="1", value=label, source=source, target=target,
            style="edgeStyle=orthogonalEdgeStyle;endArrow=block;endFill=1;strokeColor=#425d70;fontSize=14;"
                  "fontColor=#17324d;labelBackgroundColor=#ffffff;" + direction,
        )
        ET.SubElement(link, "mxGeometry", {"relative": "1", "as": "geometry"})


def vertical(number, name, first, action, question, yes, no, output, yes_kind="task", no_kind="error"):
    new_scheme(number, name, [
        ("start", "Начало", "start", 295, 59, 160, 34),
        ("input", first, "input", 220, 111, 310, 44),
        ("task", action, "task", 220, 174, 310, 45),
        ("check", question, "question", 266, 241, 218, 69),
        ("yes", yes, yes_kind, 32, 328, 250, 45),
        ("no", no, no_kind, 468, 328, 250, 45),
        ("output", output, "input", 220, 401, 310, 44),
        ("end", "Конец", "start", 295, 464, 160, 34),
    ], [
        ("start", "input", "", "down"), ("input", "task", "", "down"), ("task", "check", "", "down"),
        ("check", "yes", "Да", "left"), ("check", "no", "Нет", "right"),
        ("yes", "output", "", "down"), ("no", "output", "", "down"), ("output", "end", "", "down"),
    ])


new_scheme(1, "Авторизация", [
    ("start", "Начало", "start", 230, 57, 160, 34),
    ("input", "Введите логин", "input", 170, 105, 280, 40),
    ("find", "Найти пользователя и его роль", "task", 170, 161, 280, 40),
    ("found", "Логин найден?", "question", 190, 218, 240, 56),
    ("role", "Роль разрешена?", "question", 190, 292, 240, 56),
    ("unknown", "Логин не найден", "error", 520, 226, 205, 40),
    ("denied", "Роль не даёт доступа", "error", 520, 300, 205, 40),
    ("access", "Открыть доступ по роли", "task", 170, 366, 280, 40),
    ("end_ok", "Конец", "start", 230, 423, 160, 34),
    ("end_error", "Конец", "start", 557, 366, 132, 34),
], [
    ("start", "input", "", "down"), ("input", "find", "", "down"), ("find", "found", "", "down"),
    ("found", "role", "Да", "down"), ("found", "unknown", "Нет", "right"),
    ("role", "access", "Да", "down"), ("role", "denied", "Нет", "right"),
    ("access", "end_ok", "", "down"),
    ("unknown", "end_error", "", "around_right"), ("denied", "end_error", "", "down"),
])
vertical(2, "Скидка 25%", "Введите ID и базовую цену", "Посчитать заказы за месяц",
         "Есть заказы?", "Сохранить базовую цену", "Умножить цену на 0,75", "Показать итоговую цену", no_kind="task")
new_scheme(3, "Оформление заказа", [
    ("start", "Начало", "start", 240, 55, 170, 32),
    ("input", "Товар, исполнение, количество", "input", 155, 101, 340, 39),
    ("variant", "Исполнение выбрано?", "question", 197, 154, 256, 55),
    ("quantity", "Количество — целое > 0?", "question", 197, 223, 256, 55),
    ("available", "Остаток > 0?", "question", 197, 292, 256, 55),
    ("stock", "Количество ≤ остаток?", "question", 197, 361, 256, 55),
    ("invalid_variant", "Выберите исполнение", "error", 520, 162, 222, 38),
    ("invalid_quantity", "Укажите количество", "error", 520, 231, 222, 38),
    ("empty_stock", "Товара нет на складе", "error", 520, 300, 222, 38),
    ("invalid_stock", "Товара недостаточно", "error", 520, 369, 222, 38),
    ("add", "Добавить позицию в заказ", "task", 181, 430, 288, 38),
    ("end_ok", "Конец", "start", 240, 482, 170, 32),
    ("end_error", "Конец", "start", 575, 431, 111, 32),
], [
    ("start", "input", "", "down"), ("input", "variant", "", "down"),
    ("variant", "quantity", "Да", "down"), ("quantity", "available", "Да", "down"),
    ("available", "stock", "Да", "down"), ("stock", "add", "Да", "down"),
    ("add", "end_ok", "", "down"), ("variant", "invalid_variant", "Нет", "right"),
    ("quantity", "invalid_quantity", "Нет", "right"), ("available", "empty_stock", "Нет", "right"),
    ("stock", "invalid_stock", "Нет", "right"),
    ("invalid_variant", "end_error", "", "around_right"), ("invalid_quantity", "end_error", "", "around_right"),
    ("empty_stock", "end_error", "", "around_right"),
    ("invalid_stock", "end_error", "", "down"),
])
vertical(4, "Поиск в каталоге", "Категория и текст поиска",
         "Соединить products и categories", "Товары найдены?",
         "Показать список", "Показать пустую выдачу", "Обновить каталог", no_kind="task")
new_scheme(5, "Метка остатка", [
    ("start", "Начало", "start", 318, 61, 152, 35),
    ("input", "Остаток выбранного исполнения", "input", 236, 114, 316, 44),
    ("zero", "Остаток = 0?", "question", 277, 180, 234, 63),
    ("low", "Остаток ≤ 3?", "question", 277, 266, 234, 63),
    ("no_stock", "Нет в наличии", "error", 36, 267, 197, 50),
    ("low_stock", "Мало на складе", "task", 547, 267, 197, 50),
    ("in_stock", "В наличии", "task", 283, 351, 222, 42),
    ("output", "Показать метку в каталоге", "input", 238, 417, 312, 44),
    ("end", "Конец", "start", 318, 481, 152, 35),
], [
    ("start", "input", "", "down"), ("input", "zero", "", "down"),
    ("zero", "low", "Нет", "down"), ("zero", "no_stock", "Да", "left"),
    ("low", "low_stock", "Да", "right"), ("low", "in_stock", "Нет", "down"),
    ("no_stock", "output", "", "join_left"), ("low_stock", "output", "", "join_right"),
    ("in_stock", "output", "", "down"), ("output", "end", "", "down"),
])

ET.ElementTree(FILE).write(OUT / "schemes.drawio", encoding="utf-8", xml_declaration=True)
for number, page in enumerate(FILE, 1):
    single = ET.Element("mxfile", FILE.attrib)
    single.append(page)
    ET.ElementTree(single).write(OUT / f"28-{number:02}.drawio", encoding="utf-8", xml_declaration=True)
