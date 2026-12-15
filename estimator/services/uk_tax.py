from decimal import Decimal

#UK income tax rates for 2026/27

PERSONAL_ALLOWANCE = Decimal("12570")
ALLOWANCE_TAPER_THRESHOLD = Decimal("100000")

BASIC_RATE_LIMIT = Decimal("37700")
ADDITIONAL_RATE_THRESHOLD = Decimal("125140")

BASIC_RATE = Decimal("0.20")
HIGHER_RATE = Decimal("0.40")
ADDITIONAL_RATE = Decimal("0.45")

def calculate_personal_allowance(
        adjusted_net_income: Decimal,
) -> Decimal:

    if adjusted_net_income <= ALLOWANCE_TAPER_THRESHOLD:
        return PERSONAL_ALLOWANCE

    excess_income = (
        adjusted_net_income - ALLOWANCE_TAPER_THRESHOLD
    )

    allowance_reduction = excess_income / Decimal("2")

    return max(
        PERSONAL_ALLOWANCE - allowance_reduction,
        Decimal("0"),
    )

def calculate_uk_income_tax(
        gross_income_gbp: Decimal,
) -> dict:

    if (
        not gross_income_gbp.is_finite() 
        or gross_income_gbp < 0
    ):
        raise ValueError(
            "Gross income must be a valid non-negative amount."
        )
    personal_allowance = calculate_personal_allowance(
        gross_income_gbp
    )
    taxable_income = max(
        gross_income_gbp - personal_allowance,
        Decimal("0"),
    )

    #Basic rate band

    basic_rate_income = min(
        taxable_income,
        BASIC_RATE_LIMIT,
    )

    basic_rate_tax = basic_rate_income * BASIC_RATE

    # Higher rate band

    higher_rate_income = max(
        min(
            taxable_income,
            ADDITIONAL_RATE_THRESHOLD,
        ) - BASIC_RATE_LIMIT,
        Decimal("0")
    )

    higher_rate_tax = higher_rate_income * HIGHER_RATE

    # Additional rate band

    additional_rate_income = max(
        taxable_income - ADDITIONAL_RATE_THRESHOLD,
        Decimal("0"),
    )
    additional_rate_tax = (
        additional_rate_income * ADDITIONAL_RATE
    )

    # Total income tax

    total_income_tax = (
        basic_rate_tax
        + higher_rate_tax
        + additional_rate_tax
    )

    return {
        "gross_income_gbp": gross_income_gbp,
        "personal_allowance_gbp": personal_allowance,
        "taxable_income_gbp": taxable_income,

        "basic_rate_income_gbp": basic_rate_income,
        "basic_rate_tax_gbp": basic_rate_tax,

        "higher_rate_income_gbp": higher_rate_income,
        "higher_rate_tax_gbp": higher_rate_tax,

        "additional_rate_income_gbp": additional_rate_income,
        "additional_rate_tax_gbp": additional_rate_tax,

        "total_income_tax_gbp": total_income_tax,
    }