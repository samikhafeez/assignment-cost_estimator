from decimal import Decimal, ROUND_DOWN, ROUND_HALF_UP
from .swiss_social_security import (
    calculate_swiss_social_security,
)

#Zurich tax multipliersr for 2026

CANTONAL_MULTIPLIER = Decimal("0.95")
COMMUNAL_MULTIPLIER = Decimal("1.19")

# Federal tariff:
# (Income threshold, base tax, additional tax per CHF 100)

FEDERAL_TARIFF = [
    (18500, "25.41", "0.77"),
    (33200, "138.60", "0.88"),
    (43500, "229.20", "2.64"),
    (58000, "612.00", "2.97"),
    (76200, "1152.50", "5.94"),
    (82100, "1502.95", "6.60"),
    (108900, "3271.75", "8.80"),
    (141500, "6140.55", "11.00"),
    (185100, "10936.55", "13.20"),
]

# Zurich tariff:
# (Width of income band, marginal tax rate)

ZURICH_TARIFF = [
    (7000, "0.00"),
    (5000, "0.02"),
    (4800, "0.03"),
    (8000, "0.04"),
    (9700, "0.05"),
    (11200, "0.06"),
    (13100, "0.07"),
    (17600, "0.08"),
    (34000, "0.09"),
    (33700, "0.10"),
    (53300, "0.11"),
    (69300, "0.12"),
]

def calculate_swiss_taxable_income(
        gross_pay_chf: Decimal,

) -> dict:
    social_security = calculate_swiss_social_security(
        gross_pay_chf
    )
    social_deduction = social_security[
        "total_contributions_chf"
    ]
    # Estimated non-occupational accident insurance

    nbu = (
        min(gross_pay_chf, Decimal("148200"))
        * Decimal("0.004")

    )

    #Estimated occupational pension contribution
    # Assumed employee age: 35

    if gross_pay_chf > Decimal("22680"):

        coordinated_pay = min(
            max(
                gross_pay_chf - Decimal("26460"),
                Decimal("3780")
            ),
            Decimal("64260")
        )

        excess_pay = max(
            gross_pay_chf - Decimal("90720"),
            Decimal("0"),
        )

        bvg = (
            coordinated_pay * Decimal("0.10")
            + excess_pay * Decimal("0.07")
        )/ Decimal("2")

    else:

        bvg = Decimal("0")

    net_salary = (
        gross_pay_chf
        - social_deduction
        - nbu
        - bvg
    )

    #Flat professional expenses

    professional_expenses = min(
        max(
            net_salary * Decimal("0.03"),
            Decimal("2000")

        ),
        Decimal("4000"),
    )

    # Insurance premium deductions
    # Assumes no separate pillar 3a contribution

    if bvg > 0:
        federal_insurance = Decimal("1800")
        zurich_insurance = Decimal("2900")
    else:
        federal_insurance = Decimal("2700")
        zurich_insurance = Decimal("4350")

    federal_taxable_income = max(
        net_salary
        - professional_expenses
        - federal_insurance,
        Decimal("0")
    )

    zurich_taxable_income = max(
        net_salary
        - professional_expenses
        - zurich_insurance,
        Decimal("0")
    )

    # Discard amounts below CHF 100

    federal_taxable_income = (
        federal_taxable_income // Decimal("100")
    ) * Decimal("100")

    zurich_taxable_income = (
        zurich_taxable_income // Decimal ("100")
    ) * Decimal("100")

    return {
        "social_security_chf": social_deduction,
        "nbu_chf": nbu,
        "bvg_chf": bvg,
        "net_salary_for_tax_chf": net_salary,
        "professional_expenses_chf": professional_expenses,
        "federal_insurance_deduction_chf": federal_insurance,
        "zurich_insurance_deduction_chf": zurich_insurance,
        "federal_taxable_income_chf": federal_taxable_income,
        "zurich_taxable_income_chf":zurich_taxable_income,
    }

def calculate_federal_tax(
        taxable_income: Decimal,
) -> Decimal:
    taxable_income = max(
        taxable_income,
        Decimal("0"),
    )

    taxable_income = (
        taxable_income // Decimal("100")
    ) * Decimal("100")

    if taxable_income < Decimal("18500"):
        return Decimal("0")

    if taxable_income > Decimal("793900"):

        tax = taxable_income * Decimal("0.115")
    else:

        for threshold, base_tax, additional_tax in reversed(
            FEDERAL_TARIFF
        ):
            if taxable_income >= Decimal(threshold):

                additional_income = (
                    taxable_income - Decimal(threshold)
                )
                tax = (
                    Decimal(base_tax) 
                    + (
                        additional_income / Decimal ("100")

                    ) * Decimal(additional_tax)
                )
                break

    return (
        tax / Decimal ("0.05")
    ).to_integral_value(
        rounding= ROUND_DOWN
    ) * Decimal ("0.05")

def calculate_zurich_basic_tax(
        taxable_income: Decimal,

) -> Decimal:

    remaining_income = max(
        taxable_income,
        Decimal("0"),
    )

    remaining_income = (
        remaining_income // Decimal ("100")
    ) * Decimal("100")

    tax = Decimal("0")

    for band_width, rate in ZURICH_TARIFF:

        taxable_income = min(
            remaining_income,
            Decimal(band_width),
        )

        tax +=taxable_income * Decimal(rate)

        remaining_income -= taxable_income

        if remaining_income <= 0:
            break
    # Income above the final threshold

    if remaining_income > 0:

        tax += remaining_income * Decimal("0.13")

    return tax

def calculate_swiss_income_tax(
        gross_pay_chf: Decimal,
) -> dict:

    taxable_income = calculate_swiss_taxable_income(
        gross_pay_chf
    )

    federal_tax = calculate_federal_tax(
        taxable_income["federal_taxable_income_chf"]
    )
    zurich_basic_tax = calculate_zurich_basic_tax(
        taxable_income["zurich_taxable_income_chf"]
    )

    cantonal_tax = (
        zurich_basic_tax * CANTONAL_MULTIPLIER
    )

    communal_tax = (
        zurich_basic_tax * COMMUNAL_MULTIPLIER
    )

    # Match the whole-franc ESTV display convention

    federal_tax = federal_tax.quantize(
        Decimal("1"),
        rounding=ROUND_HALF_UP,
    )

    cantonal_tax = cantonal_tax.quantize(
        Decimal("1"),
        rounding=ROUND_HALF_UP,
    )

    communal_tax = communal_tax.quantize(
        Decimal("1"),
        rounding=ROUND_HALF_UP,
    )

    total_income_tax= (
        federal_tax
        + cantonal_tax
        + communal_tax
    )

    return {
        **taxable_income,
        "federal_tax_chf": federal_tax,
        "zurich_basic_tax_chf": zurich_basic_tax,
        "cantonal_tax_chf": cantonal_tax,
        "communal_tax_chf": communal_tax,
        "total_income_tax_chf": total_income_tax,
    }
