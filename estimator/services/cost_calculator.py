from decimal import Decimal
from .currency import chf_to_gbp

def calculate_home_remuneration(
        annual_salary: Decimal,
        annual_bonus: Decimal,
        exchange_rate: Decimal,

) -> dict:

    gross_pay_chf = annual_salary + annual_bonus

    return {
        "annual_salary_chf": annual_salary,
        "annual_bonus_chf":annual_bonus,
        "gross_pay_chf": gross_pay_chf,
        "annual_salary_gbp": chf_to_gbp(
            annual_salary, exchange_rate
            ),
        "annual_bonus_gbp": chf_to_gbp(
            annual_bonus, exchange_rate
        ),
        "gross_pay_gbp": chf_to_gbp(
            gross_pay_chf, exchange_rate
        ),

    }
def calculate_assignment_benefits(
        monthly_housing: Decimal,
        relocation_allowance: Decimal,
        flights_shipping: Decimal,
        temporary_accommodation: Decimal,
        exchange_rate: Decimal,
        year: int,

) -> dict:

    if year not in (1,2):
        raise ValueError("Assignment year must be 1 or 2.")

    annual_housing = monthly_housing * Decimal("12")

    if year ==1:
        relocation_gbp = chf_to_gbp(
            relocation_allowance,
            exchange_rate)

        flights_gbp = flights_shipping
        accommodation_gbp = temporary_accommodation

    else:
        relocation_gbp = Decimal("0")
        flights_gbp = Decimal("0")
        accommodation_gbp = Decimal("0")

    total_benefits = (
        annual_housing 
        + relocation_gbp
        + flights_gbp 
        + accommodation_gbp
    )

    return {
        "housing_gbp": annual_housing,
        "relocation_allowance_gbp": relocation_gbp,
        "flights_shipping_gbp": flights_gbp,
        "temporary_accommodation_gbp": accommodation_gbp,
        "total_benefits_gbp": total_benefits,
    }