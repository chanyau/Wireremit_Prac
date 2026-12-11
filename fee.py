from decimal import Decimal, ROUND_HALF_UP

MIN_AMOUNT = Decimal("10.00")
MAX_AMOUNT = Decimal("1000.00")
FEE_RATE = Decimal("0.03")
MIN_FEE = Decimal("2.00")
CENT = Decimal("0.01")


def calculate_fee(amount):
    """Return the transfer fee in USD as a Decimal.

    Fee is 3% of the amount, with a minimum of 2.00, rounded half-up to
    2 decimal places. Raises ValueError if the amount is not a finite
    number between 10 and 1,000 (inclusive).
    """
    try:
        amount = Decimal(str(amount))
    except (ValueError, TypeError, ArithmeticError):
        raise ValueError("Amount must be a valid number.")

    if not amount.is_finite():
        raise ValueError("Amount must be a finite number.")

    if not (MIN_AMOUNT <= amount <= MAX_AMOUNT):
        raise ValueError("Transfer amount must be between USD 10 and USD 1,000.")

    fee = max(amount * FEE_RATE, MIN_FEE)
    return fee.quantize(CENT, rounding=ROUND_HALF_UP)