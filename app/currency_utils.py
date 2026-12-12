import re
from decimal import Decimal, ROUND_HALF_UP

_RUPEES = re.compile(r"\d+\.\d{2}")


def require_amount(value):
    if not isinstance(value, str) or _RUPEES.fullmatch(value) is None:
        raise ValueError("amount")
    if Decimal(value) <= 0:
        raise ValueError("amount")
    return value


def to_float(value):
    if isinstance(value, str):
        value = value.strip().replace("Rs", "").replace("₹", "")
    return float(value)


def round_rupees(value):
    amount = Decimal(str(to_float(value))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return float(amount)


def as_money(value):
    if isinstance(value, str):
        amount = Decimal(value.strip().replace("Rs", "").replace("₹", "").strip())
    else:
        amount = Decimal(str(value))
    quantized = amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"{quantized:.2f}"
