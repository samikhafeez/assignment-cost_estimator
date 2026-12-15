from decimal import Decimal

from .uk_tax import calculate_uk_income_tax

GROSS_UP_TOLERANCE = Decimal("0.000001")
MAX_ITERATIONS = 100

def calculate_tax_gross_up(
        income_before_gross_up_gbp: Decimal,
) -> dict:

    # Validate the input

    if (
        not income_before_gross_up_gbp.is_finite()
        or income_before_gross_up_gbp < 0
    ):
        raise ValueError(
            "Income must be finite and non-negative"
        )
    # Initialise the estimated tax

    estimated_tax = Decimal("0")

    # Iteratively calculate the grossed-up

    for iteration in range(1, MAX_ITERATIONS + 1):

        taxable_income = (
            income_before_gross_up_gbp + estimated_tax
        )

        tax_result = calculate_uk_income_tax(
            taxable_income
         )

        new_tax = tax_result["total_income_tax_gbp"]

        difference = abs(new_tax - estimated_tax)

        # Check whether convergence has been achieved

        if difference <= GROSS_UP_TOLERANCE:

            final_taxable_income = (
                income_before_gross_up_gbp + new_tax
            )
            final_tax_result = calculate_uk_income_tax(
                final_taxable_income
            )

            return {
                "income_before_gross_up_gbp": (
                    income_before_gross_up_gbp
                ),
                "grossed_up_tax_gbp": new_tax,
                "grossed_up_taxable_income_gbp": (
                    final_taxable_income
                ),
                "iterations": iteration,
                "converged": True,
                "uk_tax_breakdown": final_tax_result,
            }
        # Update the estimated tax for the next iteration
        estimated_tax = new_tax

    #Handle failure to converge 

    raise RuntimeError(
        "Tax gross_up failed to converge within "
        f"{MAX_ITERATIONS} iterations."
    )

