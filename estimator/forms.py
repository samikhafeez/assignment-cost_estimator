from decimal import Decimal

from django import forms

class AssignmentCostForm(forms.Form):
    # Supported countries

    HOME_COUNTRIES = [
        ("CH", "Switzerland"),
    ]

    HOST_COUNTRIES = [
        ("GB", "United Kingdom"),
    ]

    home_country = forms.ChoiceField(
        label="Home country",
        choices=HOME_COUNTRIES,
        initial="CH",
    )

    host_country = forms.ChoiceField(
        label="Host country",
        choices= HOST_COUNTRIES,
        initial="GB",
    )
    # Home remuneration

    annual_salary = forms.DecimalField(
        label="Annual salary (CHF)",
        min_value=Decimal("0.01"),
        max_digits=12,
        decimal_places=2,
        initial=Decimal("150000"),
        help_text="Gross annual salary before deductions."

    )

    annual_bonus = forms.DecimalField(
        label="Annual bonus (CHF)",
        min_value=Decimal("0"),
        max_digits=12,
        decimal_places=2,
        initial=Decimal("20000"),
        help_text="Annual gross bonus before deductions.",
    )

    # Assignment benefits

    monthly_housing = forms.DecimalField(
        label= "Monthly housing cost (GBP)",
        min_value=Decimal("0"),
        max_digits=12,
        decimal_places=2,
        initial=Decimal("3000"),
        help_text="Monthly accommodation paid by the employer",
    )

    relocation_allowance = forms.DecimalField(
        label="Relocation allowance (CHF)",
        min_value=Decimal("0"),
        max_digits=12,
        decimal_places=2,
        initial=Decimal("5000"),
        help_text="One-off cash allowance in the first year",

    )

    flights_shipping = forms.DecimalField(
        label="Flights and shipping (GBP)",
        min_value=Decimal("0"),
        max_digits=12,
        decimal_places=2,
        initial=Decimal("6000"),
        help_text="One-off relocation expenses in the first year",
    )

    temporary_accommodation = forms.DecimalField(
        label="Temporary accommodation (GBP)",
        min_value=Decimal("0"),
        max_digits=12,
        decimal_places=2,
        initial=Decimal("4000"),
        help_text="Temporary accommodation in the first year.",
    )

    # Currency conversion

    exchange_rate = forms.DecimalField(
        label="Exchange rate (CHF per GBP)",
        min_value=Decimal("0.0001"),
        max_digits=10,
        decimal_places=4,
        initial=Decimal("1.10"),
        help_text="Number of Swiss francs equivalent to one British pound.",
    )
