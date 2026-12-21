
"""
Patrakov AI Assistant 1.0
Финансовый модуль на основе VPd05.
"""

from decimal import Decimal, ROUND_HALF_UP


def money(value):
    """Округление денежных сумм до копеек."""

    return value.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )


def calculate_finance(
    initial_cny="5000",
    expense_cny="100",
    balance_rub="60921.70",
    growth_percent="5"
):

    initial = Decimal(str(initial_cny))
    expense = Decimal(str(expense_cny))
    rub_balance = Decimal(str(balance_rub))
    growth = Decimal(str(growth_percent))

    if initial <= 0:
        raise ValueError("Бюджет должен быть больше нуля")

    if expense < 0 or expense >= initial:
        raise ValueError("Некорректная сумма расхода")

    if rub_balance <= 0:
        raise ValueError("Остаток должен быть больше нуля")

    if growth < -100:
        raise ValueError("Некорректное изменение курса")

    balance_cny = initial - expense

    rate = rub_balance / balance_cny

    initial_rub = initial * rate

    expense_rub = expense * rate

    expense_percent = expense / initial * 100

    new_rate = rate * (
        1 + growth / 100
    )

    new_balance = balance_cny * new_rate

    increase = new_balance - rub_balance

    return {
        "initial_cny": str(initial),
        "expense_cny": str(expense),
        "balance_cny": str(balance_cny),
        "rate": str(rate),
        "initial_rub": str(money(initial_rub)),
        "expense_rub": str(money(expense_rub)),
        "balance_rub": str(money(rub_balance)),
        "expense_percent": str(expense_percent),
        "growth_percent": str(growth),
        "new_rate": str(new_rate),
        "new_balance_rub": str(money(new_balance)),
        "increase_rub": str(money(increase))
    }


def finance_report():

    result = calculate_finance()

    return (
        "Учебные финансовые данные VPd05\n"
        f"Начальный бюджет: {result['initial_cny']} CNY\n"
        f"Расход: {result['expense_cny']} CNY\n"
        f"Остаток: {result['balance_cny']} CNY\n"
        f"Курс: {result['rate']} RUB/CNY\n"
        f"Бюджет: {result['initial_rub']} RUB\n"
        f"Расход: {result['expense_rub']} RUB\n"
        f"Остаток: {result['balance_rub']} RUB\n"
        f"Доля расхода: {result['expense_percent']}%\n"
        f"Рост курса: {result['growth_percent']}%\n"
        f"Новый курс: {result['new_rate']}\n"
        f"Новый остаток: {result['new_balance_rub']} RUB\n"
        f"Изменение: {result['increase_rub']} RUB"
    )


if __name__ == "__main__":

    result = calculate_finance()

    assert result["rate"] == "12.433"
    assert result["initial_rub"] == "62165.00"
    assert result["expense_rub"] == "1243.30"
    assert result["balance_rub"] == "60921.70"
    assert result["new_balance_rub"] == "63967.79"
    assert result["increase_rub"] == "3046.09"

    print(finance_report())

    print("\nFINANCE TEST OK")
