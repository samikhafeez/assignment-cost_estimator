from decimal import Decimal

from .swiss_social_security import calculate_swiss_social_security
from .currency import chf_to_gbp

FAMILY_ALLOWANCE_RATE = Decimal("0.01025")

def calculate_actual_social_security(
        contributory_earnings_chf: Decimal,
        exchange_rate: Decimal,
) -> dict:
    if  (
        not contributory_earnings_chf.is_finite()
    or contributory_earnings_chf < 0
    ):
        raise ValueError(
            "Contributory earnings must be finite and non-negative."
        )
    # Validate exchange rate 

    if (
        not exchange_rate.is_finite()
        or exchange_rate <=0
    ):
        raise ValueError(
            "Exchange rate must be finite and positive."
        )

    # Calculate Swiss social security contributions

    swiss_contributions = calculate_swiss_social_security(
        contributory_earnings_chf
    )
    employee_contributions = swiss_contributions[
        "total_contributions_chf"
        
        ]
    employer_family_allowance = (
        contributory_earnings_chf * FAMILY_ALLOWANCE_RATE
    )

    # Employer matches employee AHV/IV/EO and ALV

    employer_basic_contributions = employee_contributions

    
    # Calculate total quantified employer contributions 

    employer_total_contributions = (
        employer_basic_contributions
        + employer_family_allowance
    )

    # Convert contributions from CHF to GBP
    employee_contributions_gbp = chf_to_gbp(
        employee_contributions,
        exchange_rate,
    )

    employer_total_contributions_gbp = chf_to_gbp(
        employer_total_contributions,
        exchange_rate,

    )

    # UK National Insurance is not payable under 
    # the assumption of a valid A1 certificate.

    return {
        "contributory_earnings_chf": contributory_earnings_chf,
        "employee_contributions_chf": employee_contributions,
        "employer_basic_contributions_chf": ( 
            employer_basic_contributions
        ),
        "employer_family_allowance_chf": (
            employer_family_allowance
        ),
        "employer_total_contributions_chf": (
            employer_total_contributions
        ),

        "employee_contributions_gbp": (
            employee_contributions_gbp
        ),
       
        "employer_total_contributions_gbp": (
            employer_total_contributions_gbp

        ),

        "uk_employee_ni_gbp": Decimal("0"),
        "uk_employer_ni_gbp": Decimal("0"),
        "uk_class_1a_ni_gbp": Decimal("0"),
        "social_security_country": "Switzerland",
        "swiss_contribution_breakdown": swiss_contributions,

    }
