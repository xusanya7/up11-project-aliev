from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


def check_login(connection, login):
    with connection.cursor() as cursor:
        cursor.execute(
            """SELECT role_name FROM public.users JOIN public.roles USING (role_id)
               WHERE login = %s""",
            (login.strip(),),
        )
        return cursor.fetchone()


def authorize_login(connection, login, allowed_roles):
    user_role = check_login(connection, login)
    if user_role is None:
        return None, "Логин не найден"
    role, = user_role
    if role not in allowed_roles:
        return None, "Роль не даёт доступа"
    return role, None


def apply_discount(price, order_count):
    factor = Decimal("0.75") if order_count == 0 else Decimal("1.00")
    return (price * factor).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def check_order(variant, quantity, stock):
    if variant is None:
        return "Выберите исполнение"
    if type(quantity) is not int or quantity < 1:
        return "Количество должно быть положительным целым числом"
    if stock <= 0:
        return "Товара нет на складе"
    if quantity > stock:
        return "Недостаточно товара на складе"
    return "Можно добавить в заказ"


def stock_label(quantity):
    if quantity == 0:
        return "Нет в наличии"
    if quantity <= 3:
        return "Мало на складе"
    return "В наличии"


def validated_price(value):
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        raise ValueError("Цена должна быть числом.")
    try:
        price = Decimal(str(value)).quantize(Decimal("0.01"))
    except InvalidOperation as error:
        raise ValueError("Цена должна быть конечным числом.") from error
    if not price.is_finite() or not 0 < price <= Decimal("9999999999.99"):
        raise ValueError("Цена должна быть положительной и помещаться в numeric(12,2).")
    return price
