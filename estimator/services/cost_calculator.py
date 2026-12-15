from decimal import Decimal
from .currency import chf_to_gbp, gbp_to_chf
from .actual_social_security import calculate_actual_social_security
from .swiss_social_security import calculate_swiss_social_security
from .swiss_tax import calculate_swiss_income_tax
from .benefit_tax import classify_assignment_benefits
from .gross_up import calculate_tax_gross_up

SOCIAL_SECURITY_TOLERANCE = Decimal("0.000001")
MAX_SOCIAL_SECURITY_ITERATIONS = 100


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

def calculate_contributory_earnings(
        net_home_pay_chf: Decimal,
        benefits: dict,
        grossed_up_tax_gbp: Decimal,
        exchange_rate: Decimal,
) -> Decimal:
    # Retrive contributory assignment benefits

    housing_gbp = benefits["housing_gbp"]

    relocation_gbp = benefits["relocation_allowance_gbp"]

    # Validate monetary inputs

    for amount in (
        net_home_pay_chf,
        housing_gbp,
        relocation_gbp,
        grossed_up_tax_gbp,
    ):
        if not amount.is_finite() or amount < 0:
            raise ValueError(
                "Amounts must be finite and non-negative"
            )
    # Validate exchange rate 

    if (
        not exchange_rate.is_finite()
        or exchange_rate <= 0
    ):
        raise ValueError(
            "Exchange rate must be finite and positive"
        )

    # Convert GBP amounts into CHF

    housing_chf = gbp_to_chf(
        housing_gbp,
        exchange_rate,
    )

    relocation_chf= gbp_to_chf(
        relocation_gbp,
        exchange_rate,
    )

    grossed_up_tax_chf = gbp_to_chf(
        grossed_up_tax_gbp,
        exchange_rate,

    )

    # Calculate initial contributory earnings

    contributory_earnings_chf = (
        net_home_pay_chf
        + housing_chf
        + relocation_chf
        + grossed_up_tax_chf
    )

    return contributory_earnings_chf

def calculate_social_security_gross_up(
        initial_contributory_earnings_chf: Decimal,
        exchange_rate: Decimal,
) -> dict:
    if (
        not initial_contributory_earnings_chf.is_finite()
        or initial_contributory_earnings_chf < 0
    ):
        raise ValueError(
            "Contributory earnings must be finite and non-negative."
    
        )
    # Validate exchange rate

    if (
        not exchange_rate.is_finite()
        or exchange_rate <= 0
    ): 
        raise ValueError(
            "Exchange rate must be finite and positive."
        )
    # Initialise estimated employee contributions 

    estimated_contributions = Decimal("0")

    # Iteratively calculate employee contributions 

    for iteration in range(
        1, MAX_SOCIAL_SECURITY_ITERATIONS + 1
    ):
        contributory_earnings = (
            initial_contributory_earnings_chf
            + estimated_contributions
        )

        social_security_result = (
            calculate_actual_social_security(
                contributory_earnings,
                exchange_rate,
            )
        )
        new_contributions = social_security_result[
            "employee_contributions_chf"
        ]

        difference = abs(
            new_contributions - estimated_contributions
        )

        # Check whether convergence has been achieved 

        if difference <= SOCIAL_SECURITY_TOLERANCE:

            final_contributory_earnings = (
                initial_contributory_earnings_chf
                + new_contributions
            )

            final_result = calculate_actual_social_security(
                final_contributory_earnings,
                exchange_rate,
            )

            return {
                "initial_contributory_earnings_chf": (
                    initial_contributory_earnings_chf
                ),
                "final_contributory_earnings_chf": (
                    final_contributory_earnings
                ),
                "iterations": iteration,
                "converged": True,
                "social_security_breakdown": final_result,

            }
        # Update estimated contributions 

        estimated_contributions = new_contributions

    # Handle failure to converge

    raise RuntimeError(
        "Social security gross-up failed to converge within "
        f" {MAX_SOCIAL_SECURITY_ITERATIONS} iterations."
    )

def calculate_annual_assignment_cost(
        annual_salary: Decimal,
        annual_bonus: Decimal,
        monthly_housing: Decimal,
        relocation_allowance: Decimal,
        flights_shipping: Decimal,
        temporary_accommodation: Decimal,
        exchange_rate: Decimal,
        year: int,
) -> dict:

    #Validate monetary inputs 

    for amount in (
        annual_salary,
        annual_bonus,
        monthly_housing,
        relocation_allowance,
        flights_shipping,
        temporary_accommodation,
    ):
        if not amount.is_finite() or amount < 0:
            raise ValueError(
                "Amounts msut be finite and non-negative."
            )

    # Validate exchange rate

    if (
        not exchange_rate.is_finite()
        or exchange_rate <= 0
    ):
        raise ValueError(
            "Exchange rate must be finite and positive."
        )
    # Validate assignment year

    if year not in (1,2):
        raise ValueError(
            "Assignment year must be 1 or 2."
        )

    # Calculate home remuneration

    home_remuneration = calculate_home_remuneration(
        annual_salary,
        annual_bonus,
        exchange_rate,
    )

    gross_pay_chf = home_remuneration["gross_pay_chf"]
    gross_pay_gbp = home_remuneration["gross_pay_gbp"]

    if gross_pay_chf <= 0:
        raise ValueError(
            "Gross home remuneraiton must be positive."
        )

    # Calculate hypothetical Swiss income tax

    hypothetical_swiss_tax = calculate_swiss_income_tax(
        gross_pay_chf
    )

    hypothetical_tax_chf = hypothetical_swiss_tax[
        "total_income_tax_chf"
    ]

    hypothetical_tax_gbp = chf_to_gbp(
        hypothetical_tax_chf,
        exchange_rate,
    )

    # Calculate hypothetical Swiss social security

    hypothetical_swiss_social_security = (
        calculate_swiss_social_security(
            gross_pay_chf          
        )
    )

    hypothetical_social_security_chf = (
        hypothetical_swiss_social_security[
            "total_contributions_chf"
        ]
    )

    hypothetical_social_security_gbp = chf_to_gbp(
        hypothetical_social_security_chf,
        exchange_rate,
    )

    # Calculate net home remuneration

    net_home_pay_chf = (
        gross_pay_chf
        - hypothetical_tax_chf
        - hypothetical_social_security_chf
    ) 

    net_home_pay_gbp = chf_to_gbp(
        net_home_pay_chf,
        exchange_rate,

    )

    # Calculate assignment benefits

    benefits = calculate_assignment_benefits(
        monthly_housing,
        relocation_allowance,
        flights_shipping,
        temporary_accommodation,
        exchange_rate,
        year,
    )

    # Classify assignment benefits for UK taxation

    benefit_classification = classify_assignment_benefits(
        benefits
    )

    # Calculate UK income before tax gross-up

    income_before_gross_up_gbp = (
        net_home_pay_gbp
        + benefit_classification[
            "total_taxable_benefits_gbp"
        ]
    )

    # Calculate iterative UK tax gross-up

    uk_tax_gross_up = calculate_tax_gross_up(
        income_before_gross_up_gbp
    )

    grossed_up_tax_gbp = uk_tax_gross_up[
        "grossed_up_tax_gbp"
    ]

    # Calculate initial Swiss contributory earnings

    initial_contributory_earnings_chf = (
        calculate_contributory_earnings(
            net_home_pay_chf,
            benefits,
            grossed_up_tax_gbp,
            exchange_rate,
        )
    )

    # Calculate iterative social security gross-up

    social_security_gross_up = (
        calculate_social_security_gross_up(
            initial_contributory_earnings_chf,
            exchange_rate,
        )
    )

    # Retrieve actual social security breakdown

    social_security_breakdown = social_security_gross_up[
        "social_security_breakdown"
    ]

    actual_employee_contributions_gbp = (
        social_security_breakdown[
            "employee_contributions_gbp"
        ]
    )

    actual_employer_contributions_gbp = (
        social_security_breakdown[
            "employer_total_contributions_gbp"
        ]
    )

    # Calculate total annual employer cost

    total_employer_cost_gbp = (
        gross_pay_gbp
        + benefits["total_benefits_gbp"]
        + grossed_up_tax_gbp
        + actual_employee_contributions_gbp
        + actual_employer_contributions_gbp
        - hypothetical_tax_gbp
        - hypothetical_social_security_gbp
    )

    # Calculate annual employer cost multiple 

    cost_multiple = (
        total_employer_cost_gbp / gross_pay_gbp
    )

    # Return detailed annual assignment cost breakdown 

    return {
        "year": year,

        "home_remuneration": home_remuneration,

        "hypothetical_swiss_tax": hypothetical_swiss_tax,

        "hypothetical_swiss_social_security": ( 
            hypothetical_swiss_social_security
        ),

        "hypothetical_tax_chf": hypothetical_tax_chf,

        "hypothetical_tax_gbp": hypothetical_tax_gbp,

        "hypothetical_social_security_chf": (
            hypothetical_social_security_chf
        ),

        "hypothetical_social_security_gbp": (
            hypothetical_social_security_gbp
        ),

        "net_home_pay_chf": net_home_pay_chf,

        "net_home_pay_gbp": net_home_pay_gbp,

        "assignment_benefits": benefits,

        "benefit_classification": benefit_classification,

        "uk_tax_gross_up": uk_tax_gross_up,

        "grossed_up_tax_gbp": grossed_up_tax_gbp,

        "social_security_gross_up": (
            social_security_gross_up
        ),

        "actual_employee_contributions_gbp": (
            actual_employee_contributions_gbp
        ),

        "actual_employer_contributions_gbp": (
            actual_employer_contributions_gbp
        ),
        "total_employer_cost_gbp": total_employer_cost_gbp,

        "cost_multiple": cost_multiple,
    }
def calculate_total_assignment_cost(
        annual_salary: Decimal,
        annual_bonus: Decimal,
        monthly_housing: Decimal,
        relocation_allowance: Decimal,
        flights_shipping: Decimal,
        temporary_accommodation: Decimal,
        exchange_rate: Decimal,
) -> dict:

    year_1 = calculate_annual_assignment_cost(
        annual_salary,
        annual_bonus,
        monthly_housing,
        relocation_allowance,
        flights_shipping,
        temporary_accommodation,
        exchange_rate,
        year=1,

    )

    year_2 = calculate_annual_assignment_cost(
        annual_salary,
        annual_bonus,
        monthly_housing,
        relocation_allowance,
        flights_shipping,
        temporary_accommodation,
        exchange_rate,
        year=2,
    )

    # Calculate combined home remuneration in CHF

    total_home_remuneration_chf = (
        year_1["home_remuneration"] ["gross_pay_chf"]
        +  year_2["home_remuneration"] [ "gross_pay_chf"]
    )

    # Calculate combined home remuneration in GBP

    total_home_remuneration_gbp = (
        year_1["home_remuneration"]["gross_pay_gbp"]
        + year_2["home_remuneration"]["gross_pay_gbp"]
    )

    # Calculate total assignment cost

    total_employer_cost_gbp = (
        year_1["total_employer_cost_gbp"] 
        + year_2["total_employer_cost_gbp"]

    )

    # Calculate additional assignment cost above gross home pay

    additional_assignment_cost_gbp = (
        total_employer_cost_gbp
        - total_home_remuneration_gbp
    )

    # Calculate overall assignment cost multiple

    cost_multiple = (
        total_employer_cost_gbp
        / total_home_remuneration_gbp
    )

    # Return complete assignment cost breakdown

    return {
        "year_1": year_1,
        "year_2": year_2,
        "assignment_duration_years": 2,
        "exchange_rate": exchange_rate,

        "total_home_remuneration_chf": (
            total_home_remuneration_chf
        ), 
        "total_home_remuneration_gbp":(
            total_home_remuneration_gbp
        ),
        "total_employer_cost_gbp": (
            total_employer_cost_gbp
        ),
        "additional_assignment_cost_gbp": (
            additional_assignment_cost_gbp
        ),
        "cost_multiple": cost_multiple,

    }