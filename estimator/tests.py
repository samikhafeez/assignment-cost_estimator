from decimal import Decimal

from estimator.forms import AssignmentCostForm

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
from estimator.services.currency import (
    chf_to_gbp,
    gbp_to_chf,
)
from estimator.services.benefit_tax import (
    classify_assignment_benefits,
)
from estimator.services.gross_up import (
    calculate_tax_gross_up,
)
from estimator.services.actual_social_security import (
    calculate_actual_social_security,
)
from estimator.services.cost_calculator import (
    calculate_assignment_benefits,
    calculate_total_assignment_cost,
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

# Currency Conversion Tests

class CurrencyConversionTests(SimpleTestCase):

    def test_chf_to_gbp(self):
        result = chf_to_gbp(
            Decimal("1100"),
            Decimal("1.10"),
        )

        self.assertEqual(result, Decimal("1000"))

    def test_gbp_to_chf(self):
        result = gbp_to_chf(
            Decimal("1000"),
            Decimal("1.10"),
        )

        self.assertEqual(result, Decimal("1100"))

    def test_currency_round_trip(self):
        original = Decimal("150000")
        rate = Decimal("1.10")

        converted = chf_to_gbp(original, rate)
        restored = gbp_to_chf(converted, rate)

        self.assertAlmostEqual(
            original,
            restored,
            places=8,
        )

# Assignment Benefit Tests

class BenefitClassificationTests(SimpleTestCase):

    def setUp(self):
        self.inputs = {
            "monthly_housing": Decimal("3000"),
            "relocation_allowance": Decimal("5000"),
            "flights_shipping": Decimal("6000"),
            "temporary_accommodation": Decimal("4000"),
            "exchange_rate": Decimal("1.10"),
        }

    def test_year_one_benefit_classification(self):
        benefits = calculate_assignment_benefits(
            **self.inputs,
            year=1,
        )

        result = classify_assignment_benefits(benefits)

        expected = {
            "taxable_housing_gbp": Decimal("36000"),
            "taxable_relocation_allowance_gbp": Decimal("4545.45"),
            "exempt_flights_shipping_gbp": Decimal("6000"),
            "taxable_flights_shipping_gbp": Decimal("0"),
            "exempt_temporary_accommodation_gbp": Decimal("2000"),
            "taxable_temporary_accommodation_gbp": Decimal("2000"),
            "exempt_benefits_gbp": Decimal("8000"),
            "total_taxable_benefits_gbp": Decimal("42545.45"),
        }

        for key, value in expected.items():
            with self.subTest(component=key):
                self.assertAlmostEqual(
                    result[key],
                    value,
                    places=2,
                )

    def test_year_two_benefits(self):
        benefits = calculate_assignment_benefits(
            **self.inputs,
            year=2,
        )

        result = classify_assignment_benefits(benefits)

        self.assertEqual(
            benefits["relocation_allowance_gbp"],
            Decimal("0"),
        )

        self.assertEqual(
            benefits["flights_shipping_gbp"],
            Decimal("0"),
        )

        self.assertEqual(
            benefits["temporary_accommodation_gbp"],
            Decimal("0"),
        )

        self.assertEqual(
            result["total_taxable_benefits_gbp"],
            Decimal("36000"),
        )

        self.assertEqual(
            result["exempt_benefits_gbp"],
            Decimal("0"),
        )

    def test_relocation_exemption_below_limit(self):
        inputs = self.inputs.copy()

        inputs["flights_shipping"] = Decimal("3000")
        inputs["temporary_accommodation"] = Decimal("2000")

        benefits = calculate_assignment_benefits(
            **inputs,
            year=1,
        )

        result = classify_assignment_benefits(benefits)

        self.assertEqual(
            result["exempt_benefits_gbp"],
            Decimal("5000"),
        )

        self.assertEqual(
            result["taxable_flights_shipping_gbp"],
            Decimal("0"),
        )

        self.assertEqual(
            result["taxable_temporary_accommodation_gbp"],
            Decimal("0"),
        )

    def test_relocation_exemption_above_limit(self):
        inputs = self.inputs.copy()

        inputs["flights_shipping"] = Decimal("10000")
        inputs["temporary_accommodation"] = Decimal("4000")

        benefits = calculate_assignment_benefits(
            **inputs,
            year=1,
        )

        result = classify_assignment_benefits(benefits)

        self.assertEqual(
            result["exempt_benefits_gbp"],
            Decimal("8000"),
        )

        self.assertEqual(
            result["taxable_flights_shipping_gbp"],
            Decimal("2000"),
        )

        self.assertEqual(
            result["taxable_temporary_accommodation_gbp"],
            Decimal("4000"),
        )

# UK Tax Gross-up Tests

class UKTaxGrossUpTests(SimpleTestCase):

    def test_gross_up_below_personal_allowance(self):
        result = calculate_tax_gross_up(
            Decimal("10000")
        )

        self.assertEqual(
            result["grossed_up_tax_gbp"],
            Decimal("0"),
        )

        self.assertTrue(result["converged"])

    def test_gross_up_benchmarks(self):
        cases = [
            ("50000", "12386.67"),
            ("150000", "97641.82"),
        ]

        for income, expected in cases:

            with self.subTest(income=income):
                result = calculate_tax_gross_up(
                    Decimal(income)
                )

                self.assertAlmostEqual(
                    result["grossed_up_tax_gbp"],
                    Decimal(expected),
                    places=2,
                )

                self.assertTrue(result["converged"])

    def test_gross_up_fixed_point(self):
        income = Decimal("150000")

        result = calculate_tax_gross_up(income)

        grossed_up_tax = result["grossed_up_tax_gbp"]

        recalculated_tax = calculate_uk_income_tax(
            income + grossed_up_tax
        )["total_income_tax_gbp"]

        self.assertAlmostEqual(
            grossed_up_tax,
            recalculated_tax,
            delta=Decimal("0.000001"),
        )

        self.assertTrue(result["converged"])

        self.assertLessEqual(
            result["iterations"],
            100,
        )

# Actual Swiss Social Security Tests

class ActualSocialSecurityTests(SimpleTestCase):

    def test_actual_contributions(self):

        result = calculate_actual_social_security(
            Decimal("170000"),
            Decimal("1.10"),
        )

        expected = {
            "employee_contributions_chf": Decimal("10640.20"),
            "employer_basic_contributions_chf": Decimal("10640.20"),
            "employer_family_allowance_chf": Decimal("1742.50"),
            "employer_total_contributions_chf": Decimal("12382.70"),
        }

        for key, value in expected.items():
            with self.subTest(component=key):
                self.assertEqual(result[key], value)

    def test_high_earnings_contributions(self):

        result = calculate_actual_social_security(
            Decimal("300000"),
            Decimal("1.10"),
        )

        self.assertEqual(
            result["employee_contributions_chf"],
            Decimal("17530.20"),
        )

        self.assertEqual(
            result["employer_family_allowance_chf"],
            Decimal("3075.00"),
        )

        self.assertEqual(
            result["employer_total_contributions_chf"],
            Decimal("20605.20"),
        )

    def test_uk_national_insurance_exclusion(self):

        result = calculate_actual_social_security(
            Decimal("170000"),
            Decimal("1.10"),
        )

        for key in (
            "uk_employee_ni_gbp",
            "uk_employer_ni_gbp",
            "uk_class_1a_ni_gbp",
        ):
            with self.subTest(component=key):
                self.assertEqual(
                    result[key],
                    Decimal("0"),
                )

        self.assertEqual(
            result["social_security_country"],
            "Switzerland",
        )

# Complete Assignment Cost Tests

class AssignmentCostTests(SimpleTestCase):

    def setUp(self):

        self.inputs = {
            "annual_salary": Decimal("150000"),
            "annual_bonus": Decimal("20000"),
            "monthly_housing": Decimal("3000"),
            "relocation_allowance": Decimal("5000"),
            "flights_shipping": Decimal("6000"),
            "temporary_accommodation": Decimal("4000"),
            "exchange_rate": Decimal("1.10"),
        }

    def test_default_assignment_cost(self):

        result = calculate_total_assignment_cost(
            **self.inputs
        )

        self.assertAlmostEqual(
            result["total_employer_cost_gbp"],
            Decimal("599843.30"),
            places=2,
        )

        self.assertAlmostEqual(
            result["year_1"]["total_employer_cost_gbp"],
            Decimal("310479.75"),
            places=2,
        )

        self.assertAlmostEqual(
            result["year_2"]["total_employer_cost_gbp"],
            Decimal("289363.54"),
            places=2,
        )

        self.assertAlmostEqual(
            result["additional_assignment_cost_gbp"],
            Decimal("290752.39"),
            places=2,
        )

        self.assertAlmostEqual(
            result["cost_multiple"],
            Decimal("1.9407"),
            places=4,
        )

    def test_combined_cost_reconciliation(self):

        result = calculate_total_assignment_cost(
            **self.inputs
        )

        annual_total = (
            result["year_1"]["total_employer_cost_gbp"]
            + result["year_2"]["total_employer_cost_gbp"]
        )

        self.assertEqual(
            result["total_employer_cost_gbp"],
            annual_total,
        )

        self.assertEqual(
            result["total_home_remuneration_chf"],
            Decimal("340000"),
        )

    def test_gross_up_convergence(self):

        result = calculate_total_assignment_cost(
            **self.inputs
        )

        for year in ("year_1", "year_2"):

            with self.subTest(year=year):

                annual_result = result[year]

                self.assertTrue(
                    annual_result["uk_tax_gross_up"]["converged"]
                )

                social_result = annual_result[
                    "social_security_gross_up"
                ]

                self.assertTrue(
                    social_result["converged"]
                )

                employee_contributions = social_result[
                    "social_security_breakdown"
                ]["employee_contributions_chf"]

                expected_earnings = (
                    social_result["initial_contributory_earnings_chf"]
                    + employee_contributions
                )

                self.assertAlmostEqual(
                    social_result["final_contributory_earnings_chf"],
                    expected_earnings,
                    delta=Decimal("0.000001"),
                )

    def test_higher_salary_increases_cost(self):

        original = calculate_total_assignment_cost(
            **self.inputs
        )

        modified_inputs = self.inputs.copy()
        modified_inputs["annual_salary"] = Decimal("160000")

        modified = calculate_total_assignment_cost(
            **modified_inputs
        )

        self.assertGreater(
            modified["total_employer_cost_gbp"],
            original["total_employer_cost_gbp"],
        )

    def test_invalid_exchange_rate(self):

        cases = [
            Decimal("0"),
            Decimal("-1"),
            Decimal("NaN"),
            Decimal("Infinity"),
        ]

        for rate in cases:

            with self.subTest(rate=rate):

                inputs = self.inputs.copy()
                inputs["exchange_rate"] = rate

                with self.assertRaises(ValueError):
                    calculate_total_assignment_cost(
                        **inputs
                    )

# Default assignment form data

def valid_assignment_data():
    return {
        "home_country": "CH",
        "host_country": "GB",
        "annual_salary": "150000",
        "annual_bonus": "20000",
        "monthly_housing": "3000",
        "relocation_allowance": "5000",
        "flights_shipping": "6000",
        "temporary_accommodation": "4000",
        "exchange_rate": "1.10",
    }

# Assignment Form Validation Tests

class AssignmentFormTests(SimpleTestCase):

    def setUp(self):
        self.data = valid_assignment_data()

    def test_valid_default_inputs(self):

        form = AssignmentCostForm(data=self.data)

        self.assertTrue(
            form.is_valid(),
            form.errors.as_json(),
        )

        self.assertEqual(
            form.cleaned_data["annual_salary"],
            Decimal("150000"),
        )

        self.assertEqual(
            form.cleaned_data["exchange_rate"],
            Decimal("1.10"),
        )

    def test_negative_salary(self):

        self.data["annual_salary"] = "-150000"

        form = AssignmentCostForm(data=self.data)

        self.assertFalse(form.is_valid())
        self.assertIn("annual_salary", form.errors)

    def test_zero_salary(self):

        self.data["annual_salary"] = "0"

        form = AssignmentCostForm(data=self.data)

        self.assertFalse(form.is_valid())
        self.assertIn("annual_salary", form.errors)

    def test_negative_assignment_benefits(self):

        fields = [
            "annual_bonus",
            "monthly_housing",
            "relocation_allowance",
            "flights_shipping",
            "temporary_accommodation",
        ]

        for field in fields:

            with self.subTest(field=field):

                data = self.data.copy()
                data[field] = "-100"

                form = AssignmentCostForm(data=data)

                self.assertFalse(form.is_valid())
                self.assertIn(field, form.errors)

    def test_zero_optional_costs(self):

        fields = [
            "annual_bonus",
            "monthly_housing",
            "relocation_allowance",
            "flights_shipping",
            "temporary_accommodation",
        ]

        for field in fields:
            self.data[field] = "0"

        form = AssignmentCostForm(data=self.data)

        self.assertTrue(
            form.is_valid(),
            form.errors.as_json(),
        )

    def test_invalid_exchange_rate(self):

        cases = [
            "0",
            "-1",
            "abc",
            "NaN",
            "Infinity",
            "0.00001",
        ]

        for rate in cases:

            with self.subTest(rate=rate):

                data = self.data.copy()
                data["exchange_rate"] = rate

                form = AssignmentCostForm(data=data)

                self.assertFalse(form.is_valid())
                self.assertIn("exchange_rate", form.errors)

    def test_missing_required_fields(self):

        for field in self.data:

            with self.subTest(field=field):

                data = self.data.copy()
                del data[field]

                form = AssignmentCostForm(data=data)

                self.assertFalse(form.is_valid())
                self.assertIn(field, form.errors)

    def test_unsupported_countries(self):

        cases = [
            ("home_country", "US"),
            ("host_country", "FR"),
        ]

        for field, country in cases:

            with self.subTest(field=field):

                data = self.data.copy()
                data[field] = country

                form = AssignmentCostForm(data=data)

                self.assertFalse(form.is_valid())
                self.assertIn(field, form.errors)

    def test_non_numeric_salary(self):

        self.data["annual_salary"] = "invalid"

        form = AssignmentCostForm(data=self.data)

        self.assertFalse(form.is_valid())
        self.assertIn("annual_salary", form.errors)

    def test_excessive_decimal_precision(self):

        self.data["annual_salary"] = "150000.123"

        form = AssignmentCostForm(data=self.data)

        self.assertFalse(form.is_valid())
        self.assertIn("annual_salary", form.errors)

# Django View Integration Tests

class AssignmentViewTests(SimpleTestCase):

    def setUp(self):
        self.data = valid_assignment_data()
        self.url = "/"

    def test_homepage_get_request(self):

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

        self.assertTemplateUsed(
            response,
            "estimator/index.html",
        )

        self.assertContains(
            response,
            "International Assignment Cost Estimator",
        )

        self.assertContains(
            response,
            "Calculate Assignment Cost",
        )

    def test_homepage_contains_immigration_content(self):

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

        expected_content = [
            "Immigration Requirements",
            "Work Permit Requirements",
            "Business Visitor Requirements",
            "Passport Requirements",
            "Employer Obligations",
            "Estimated Immigration Costs",
        ]

        for content in expected_content:

            with self.subTest(content=content):

                self.assertContains(response, content)

    def test_valid_assignment_submission(self):

        response = self.client.post(
            self.url,
            data=self.data,
        )

        self.assertEqual(response.status_code, 200)

        self.assertTrue(
            response.context["form"].is_valid()
        )

        result = response.context["result"]

        self.assertIsNotNone(result)

        self.assertAlmostEqual(
            result["total_employer_cost_gbp"],
            Decimal("599843.30"),
            places=2,
        )

        self.assertContains(
            response,
            "599,843.30",
        )

    def test_invalid_assignment_submission(self):

        self.data["exchange_rate"] = "0"

        response = self.client.post(
            self.url,
            data=self.data,
        )

        self.assertEqual(response.status_code, 200)

        self.assertFalse(
            response.context["form"].is_valid()
        )

        self.assertIn(
            "exchange_rate",
            response.context["form"].errors,
        )

        self.assertContains(
            response,
            "Please correct the highlighted errors below.",
        )

        self.assertNotContains(
            response,
            "Total Estimated Employer Cost",
        )

    def test_modified_salary_updates_result(self):

        original_response = self.client.post(
            self.url,
            data=self.data,
        )

        original_cost = original_response.context[
            "result"
        ]["total_employer_cost_gbp"]

        self.data["annual_salary"] = "160000"

        modified_response = self.client.post(
            self.url,
            data=self.data,
        )

        self.assertEqual(
            modified_response.status_code,
            200,
        )

        modified_cost = modified_response.context[
            "result"
        ]["total_employer_cost_gbp"]

        self.assertGreater(
            modified_cost,
            original_cost,
        )

    def test_financial_workings_are_rendered(self):

        response = self.client.post(
            self.url,
            data=self.data,
        )

        self.assertEqual(response.status_code, 200)
        
        expected_content = [
                "Hypothetical Swiss Income Tax Calculation",
                "UK Income Tax Gross-up Calculation",
                "Actual Swiss Social Security Calculation",
                "UK National Insurance Contributions",
                "29,554.00",
                "106,274.23",
                "100,918.86",
                "309,332.26",
                "297,831.83",
                "13,455.95",
                "12,955.68",
                "2,165.33",
                "2,084.82",
                "773.33",
                "744.58",
                "148,200.00",
                "1,630.20",
                "18,024.81",
                "17,415.29",
                "3,170.66",
                "3,052.78",
                "21,195.47",
                "20,468.06",
        ]

        for content in expected_content:

            with self.subTest(content=content):

                self.assertContains(response, content)

        self.assertNotContains(response, "{{")
        self.assertNotContains(response, "}}")