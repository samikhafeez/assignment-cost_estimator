from decimal import Decimal

RELOCATION_EXEMPTION = Decimal("8000")

def classify_assignment_benefits(
 benefits: dict,       
) -> dict:

    # Retrieve the financial benefit amounts

    housing = benefits["housing_gbp"]

    relocation_allowance = benefits[
        "relocation_allowance_gbp"
    ]

    flights_shipping = benefits[
        "flights_shipping_gbp"
    ]

    temporary_accommodation = benefits[
        "temporary_accommodation_gbp"
    ]

    # Validate benefit amounts

    for amount in (
        housing,
        relocation_allowance,
        flights_shipping,
        temporary_accommodation,
    ):
        if not amount.is_finite() or amount < 0:
            raise ValueError(
                "Benefit amounts must be non-negative."
            )
    #Apply the shared relocation exemption
    # Flights and shipping receive the exemption

    exempt_flights = min(
        flights_shipping,
        RELOCATION_EXEMPTION,
    )

    remaining_exemption = (
        RELOCATION_EXEMPTION - exempt_flights
    )

    exempt_accommodation = min(
        temporary_accommodation,
        remaining_exemption,
    )

    # Calculate expenses exceeding the exemption

    taxable_flights = (
        flights_shipping - exempt_flights
    )

    taxable_accommodation = (
        temporary_accommodation - exempt_accommodation
    )

    # Taxable cash

    taxable_cash = relocation_allowance

    taxable_bik = (
        housing 
        + taxable_flights
        + taxable_accommodation
    )

    # Tax-exempt expenses

    exempt_benefits = (
        exempt_flights
        + exempt_accommodation
    )

    total_taxable_benefits = (
        taxable_cash + taxable_bik
    )

    total_benefits = (
        total_taxable_benefits + exempt_benefits
    )

    return {
        "taxable_housing_gbp": housing,

        "taxable_relocation_allowance_gbp":(
            relocation_allowance
        ),

        "exempt_flights_shipping_gbp": exempt_flights,
        "taxable_flights_shipping_gbp": taxable_flights,

        "exempt_temporary_accommodation_gbp": (
            exempt_accommodation
        ),

        "taxable_temporary_accommodation_gbp":(
            taxable_accommodation
        ),

        "taxable_cash_gbp": taxable_cash,
        "taxable_bik_gbp": taxable_bik,
        "exempt_benefits_gbp": exempt_benefits,

        "total_taxable_benefits_gbp":(
            total_taxable_benefits
        ),

        "total_benefits_gbp": total_benefits,

    }
