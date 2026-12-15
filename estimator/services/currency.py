from decimal import Decimal

def chf_to_gbp(
        amount: Decimal,
        exchange_rate: Decimal,
) -> Decimal:

    if exchange_rate <= 0:
        raise ValueError("Exchange rate must be greater than zero.")

    return amount / exchange_rate

def gbp_to_chf(
        amount: Decimal,
        exchange_rate: Decimal,

) -> Decimal:

    if exchange_rate <= 0:
        raise ValueError("Exchange rate must be greater than zero.")

    return amount * exchange_rate