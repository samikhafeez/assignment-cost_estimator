from django.test import TestCase

# Create your tests here.
from decimal import Decimal

from django.test import SimpleTestCase

from estimator.services.swiss_social_security import (
    calculate_swiss_social_security,
)
from estimator.services.swiss_tax import (
    calculate_swiss_income_tax,
)
from estimator.services.uk_tax import (
    calculate_personal_allowance,
    calculate_uk_income_tax,
)


# Swiss Social Security Tests

class SwissSocialSecurityTests(SimpleTestCase):

    def test_employee_contributions(self):

        cases = [
            ("0", "0.00"),
            ("100000", "6400.00"),
            ("148200", "9484.80"),
            ("170000", "10640.20"),
            ("200000", "12230.20"),
        ]

        for income, expected in cases:

            with self.subTest(income=income):

                result = calculate_swiss_social_security(
                    Decimal(income)
                )

                self.assertEqual(
                    result["total_contributions_chf"],
                    Decimal(expected),
                )

    def test_unemployment_insurance_cap(self):

        result = calculate_swiss_social_security(
            Decimal("170000")
        )

        self.assertEqual(
            result["alv_base_chf"],
            Decimal("148200"),
        )

        self.assertEqual(
            result["alv_chf"],
            Decimal("1630.20"),
        )

    def test_individual_contributions(self):

        result = calculate_swiss_social_security(
            Decimal("170000")
        )

        expected = {
            "ahv_chf": Decimal("7395.00"),
            "iv_chf": Decimal("1190.00"),
            "eo_chf": Decimal("425.00"),
            "alv_chf": Decimal("1630.20"),
        }

        for key, value in expected.items():

            with self.subTest(component=key):

                self.assertEqual(result[key], value)

    def test_invalid_income(self):

        cases = [
            Decimal("-1"),
            Decimal("NaN"),
            Decimal("Infinity"),
            Decimal("-Infinity"),
        ]

        for income in cases:

            with self.subTest(income=income):

                with self.assertRaises(ValueError):

                    calculate_swiss_social_security(income)


# Swiss Income Tax Tests

class SwissIncomeTaxTests(SimpleTestCase):

    def test_total_income_tax(self):

        cases = [
            ("0", "0"),
            ("50000", "3229"),
            ("100000", "11824"),
            ("170000", "29554"),
            ("200000", "39018"),
        ]

        for income, expected in cases:

            with self.subTest(income=income):

                result = calculate_swiss_income_tax(
                    Decimal(income)
                )

                self.assertEqual(
                    result["total_income_tax_chf"],
                    Decimal(expected),
                )

    def test_default_income_tax_breakdown(self):

        result = calculate_swiss_income_tax(
            Decimal("170000")
        )

        expected = {
            "federal_tax_chf": Decimal("6735"),
            "zurich_basic_tax_chf": Decimal("10663"),
            "cantonal_tax_chf": Decimal("10130"),
            "communal_tax_chf": Decimal("12689"),
            "total_income_tax_chf": Decimal("29554"),
        }

        for key, value in expected.items():

            with self.subTest(component=key):

                self.assertEqual(result[key], value)

    def test_taxable_income_calculation(self):

        result = calculate_swiss_income_tax(
            Decimal("170000")
        )

        expected = {
            "social_security_chf": Decimal("10640.20"),
            "nbu_chf": Decimal("592.80"),
            "bvg_chf": Decimal("5987.80"),
            "net_salary_for_tax_chf": Decimal("152779.20"),
            "professional_expenses_chf": Decimal("4000"),
            "federal_insurance_deduction_chf": Decimal("1800"),
            "zurich_insurance_deduction_chf": Decimal("2900"),
            "federal_taxable_income_chf": Decimal("146900"),
            "zurich_taxable_income_chf": Decimal("145800"),
        }

        for key, value in expected.items():

            with self.subTest(component=key):

                self.assertEqual(result[key], value)

    def test_income_tax_components_sum(self):

        result = calculate_swiss_income_tax(
            Decimal("170000")
        )

        expected_total = (
            result["federal_tax_chf"]
            + result["cantonal_tax_chf"]
            + result["communal_tax_chf"]
        )

        self.assertEqual(
            result["total_income_tax_chf"],
            expected_total,
        )

    def test_invalid_income(self):

        cases = [
            Decimal("-1"),
            Decimal("NaN"),
            Decimal("Infinity"),
            Decimal("-Infinity"),
        ]

        for income in cases:

            with self.subTest(income=income):

                with self.assertRaises(ValueError):

                    calculate_swiss_income_tax(income)


# UK Income Tax Tests

class UKIncomeTaxTests(SimpleTestCase):

    def test_personal_allowance(self):

        cases = [
            ("0", "12570"),
            ("50000", "12570"),
            ("100000", "12570"),
            ("110000", "7570"),
            ("125140", "0"),
            ("150000", "0"),
        ]

        for income, expected in cases:

            with self.subTest(income=income):

                result = calculate_personal_allowance(
                    Decimal(income)
                )

                self.assertEqual(
                    result,
                    Decimal(expected),
                )

    def test_total_income_tax(self):

        cases = [
            ("0", "0.00"),
            ("10000", "0.00"),
            ("12570", "0.00"),
            ("50000", "7486.00"),
            ("50270", "7540.00"),
            ("100000", "27432.00"),
            ("110000", "33432.00"),
            ("125140", "42516.00"),
            ("150000", "53703.00"),
            ("200000", "76203.00"),
        ]

        for income, expected in cases:

            with self.subTest(income=income):

                result = calculate_uk_income_tax(
                    Decimal(income)
                )

                self.assertEqual(
                    result["total_income_tax_gbp"],
                    Decimal(expected),
                )

    def test_income_tax_breakdown(self):

        result = calculate_uk_income_tax(
            Decimal("150000")
        )

        expected = {
            "personal_allowance_gbp": Decimal("0"),
            "taxable_income_gbp": Decimal("150000"),
            "basic_rate_income_gbp": Decimal("37700"),
            "basic_rate_tax_gbp": Decimal("7540.00"),
            "higher_rate_income_gbp": Decimal("87440"),
            "higher_rate_tax_gbp": Decimal("34976.00"),
            "additional_rate_income_gbp": Decimal("24860"),
            "additional_rate_tax_gbp": Decimal("11187.00"),
            "total_income_tax_gbp": Decimal("53703.00"),
        }

        for key, value in expected.items():

            with self.subTest(component=key):

                self.assertEqual(result[key], value)

    def test_income_tax_components_sum(self):

        result = calculate_uk_income_tax(
            Decimal("150000")
        )

        expected_total = (
            result["basic_rate_tax_gbp"]
            + result["higher_rate_tax_gbp"]
            + result["additional_rate_tax_gbp"]
        )

        self.assertEqual(
            result["total_income_tax_gbp"],
            expected_total,
        )

    def test_invalid_income(self):

        cases = [
            Decimal("-1"),
            Decimal("NaN"),
            Decimal("Infinity"),
            Decimal("-Infinity"),
        ]

        for income in cases:

            with self.subTest(income=income):

                with self.assertRaises(ValueError):

                    calculate_uk_income_tax(income)