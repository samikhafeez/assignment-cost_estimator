
# International Assignment Cost Estimator

A Django-based web application developed for The Cozm technical assessment
to estimate the financial costs and immigration requirements associated
with a two-year employee assignment from Zurich, Switzerland, to London,
United Kingdom.

## Features

### Cost Estimate

- Configurable salary, bonus, assignment benefits and exchange rate.
- Hypothetical Swiss income tax and social security calculations.
- UK income tax and assignment benefit classification.
- Iterative UK income tax and Swiss social security gross-up.
- Actual Swiss employee and employer contributions.
- Conditional UK National Insurance exclusion.
- Annual and combined employer cost breakdowns.
- Expandable calculation formulas and methodology.
- Official regulatory references and documented assumptions.
- Server-side input validation.

### Immigration

- Recommended work visa and eligibility requirements.
- Business visitor and passport requirements.
- Employer sponsorship obligations.
- Immigration fees and expenditure scenarios.
- Estimated processing times.
- Expandable immigration cost formulas.
- Official regulatory references.

## Technology Stack

- Python 3.14.5 (development environment)
- Python 3.13.18 (independently verified clean installation)
- Django 5.2.20
- HTML5, CSS3 and vanilla JavaScript
- Django Template Language
- Python Decimal for financial calculations
- SQLite
- Django automated testing framework
- Git and GitHub

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/samikhafeez/assignment-cost_estimator.git
cd assignment-cost_estimator
```

### 2. Create a virtual environment

macOS and Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Configure the Django secret key

macOS and Linux:

```bash
export DJANGO_SECRET_KEY="$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')"
```

Windows PowerShell:

```powershell
$env:DJANGO_SECRET_KEY = python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Run the applicable command as a single line.

The secret key is generated locally and is not stored in the repository.
The environment variable must be configured when starting a new
terminal session if it is not already set.

### 5. Initialise the database

```bash
python manage.py migrate
```

### 6. Check the application configuration

```bash
python manage.py check
```

### 7. Start the application

```bash
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser.

No external API credentials or application code modifications are required.

The Django development server is intended for local development
and assessment purposes.

## Default Assignment Scenario

| Parameter | Value |
|---|---|
| Home location | Zurich, Switzerland |
| Host location | London, United Kingdom |
| Start date | 6 April 2026 |
| End date | 5 April 2028 |
| Annual salary | CHF 150,000 |
| Annual bonus | CHF 20,000 |
| Monthly housing | GBP 3,000 |
| Relocation allowance | CHF 5,000 |
| Flights and shipping | GBP 6,000 |
| Temporary accommodation | GBP 4,000 |
| Exchange rate | 1 GBP = 1.10 CHF |

## Expected Results

Select Calculate Assignment Cost using the default inputs.

| Financial component | Amount |
|---|---:|
| Year 1 employer cost | £310,479.75 |
| Year 2 employer cost | £289,363.54 |
| Combined employer cost | £599,843.30 |
| Combined gross home remuneration | £309,090.91 |
| Additional assignment cost | £290,752.39 |
| Combined cost multiple | 1.9407 |

### Detailed Benchmark

| Component | Year 1 | Year 2 |
|---|---:|---:|
| Hypothetical Swiss income tax (CHF) | 29,554.00 | 29,554.00 |
| Hypothetical Swiss social security (CHF) | 10,640.20 | 10,640.20 |
| Protected net home remuneration (GBP) | 118,005.27 | 118,005.27 |
| Grossed-up UK income tax (GBP) | 106,274.23 | 100,918.86 |
| Actual Swiss employee contributions (CHF) | 18,024.81 | 17,415.29 |
| Actual Swiss employer contributions (CHF) | 21,195.47 | 20,468.06 |
| UK National Insurance (GBP) | 0.00 | 0.00 |

Calculations retain Decimal precision except where statutory or
documented modelling rounding rules apply. Final displayed monetary
amounts are rounded to two decimal places. Individually rounded annual
costs may therefore differ from the combined displayed cost by £0.01.

## Application Architecture

The application uses Django's server-rendered architecture.
Financial calculations are separated into dedicated Python services.

```text
Browser
    |
Django URL Routing
    |
Django View
    |
Assignment Form Validation
    |
Financial Calculation Services
    |
Structured Calculation Results
    |
Django Template
    |
User Interface
```

### Project Structure

```text
assignment-cost_estimator/
├── cost_estimator/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── estimator/
│   ├── services/
│   │   ├── actual_social_security.py
│   │   ├── benefit_tax.py
│   │   ├── cost_calculator.py
│   │   ├── currency.py
│   │   ├── gross_up.py
│   │   ├── swiss_social_security.py
│   │   ├── swiss_tax.py
│   │   └── uk_tax.py
│   ├── static/
│   │   └── estimator/
│   │       ├── css/style.css
│   │       └── js/main.js
│   ├── templates/
│   │   └── estimator/index.html
│   ├── migrations/
│   ├── forms.py
│   ├── views.py
│   ├── urls.py
│   └── tests.py
├── docs/
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```

### Financial Services

| Module | Responsibility |
|---|---|
| currency.py | CHF and GBP conversion |
| swiss_social_security.py | Swiss employee contribution calculations |
| swiss_tax.py | Hypothetical Swiss income tax |
| benefit_tax.py | Taxable and exempt assignment benefits |
| uk_tax.py | UK progressive income tax |
| gross_up.py | Iterative UK income tax gross-up |
| actual_social_security.py | Actual Swiss employee and employer contributions |
| cost_calculator.py | Calculation orchestration and cost aggregation |

### Design Decisions

- Modular services separate financial logic from presentation.
- Decimal arithmetic improves financial numerical precision.
- Django forms validate inputs before calculation.
- Server-side rendering avoids unnecessary frontend dependencies.
- Native HTML disclosure elements provide expandable formulas
  and supporting references.
- Vanilla JavaScript handles tab navigation.

## Calculation Methodology

### Protected Net Home Remuneration

```text
Gross Home Remuneration = Annual Salary + Annual Bonus

Protected Net Home Remuneration =
    Gross Home Remuneration
    - Hypothetical Swiss Income Tax
    - Hypothetical Swiss Social Security
```

### UK Income Tax Gross-up

Employer-funded UK income tax creates additional taxable income.

```text
I = Protected Net Home Remuneration + Taxable Assignment Benefits

T = UKTax(I + T)
```

The calculation uses fixed-point iteration until the implemented
convergence tolerance is satisfied.

### Swiss Social Security Gross-up

```text
Final Contributory Earnings =
    Initial Contributory Earnings
    + Employer-funded Employee Contributions
```

The resulting contributory earnings are used to calculate actual
employee and employer contributions.

### Annual Employer Cost

```text
Annual Employer Cost =
    Gross Home Remuneration
    + Total Assignment Benefits
    + Grossed-up UK Income Tax
    + Actual Employee Social Security
    + Actual Employer Social Security
    - Hypothetical Swiss Income Tax
    - Hypothetical Swiss Social Security
```

All components are converted into GBP before aggregation.

### Combined Assignment Cost

```text
Combined Cost = Year 1 Cost + Year 2 Cost

Additional Assignment Cost =
    Combined Cost - Combined Gross Home Remuneration

Cost Multiple =
    Combined Cost / Combined Gross Home Remuneration
```

Further formulas, thresholds, contribution rates and deduction
methodologies are available in the application's expandable
calculation sections.

## Automated Testing

The application contains 48 automated test methods.

All 48 automated tests passed following the application corrections
(committed as `9e4cbbc`) on 16 December 2026.

The independent pre-submission audit of commit `94d1de4` also
completed 25 additional exploratory boundary and malformed-input
checks without a server error. These checks are separate from the
automated repository test suite.

Clean installation was verified in that audit on Linux using
Python 3.13.18. The developer also reported a successful clean
installation on macOS using Python 3.14.5.

Activate the virtual environment and configure DJANGO_SECRET_KEY
before running the tests.

```bash
python manage.py test
```

For detailed output:

```bash
python manage.py test estimator -v 2
```

### Test Coverage

- Currency conversion.
- Swiss income tax and social security.
- UK progressive income taxation.
- Personal allowance tapering.
- Assignment benefit classification.
- UK income tax gross-up.
- Swiss social security gross-up.
- Gross-up convergence and reconciliation.
- Actual employee and employer contributions.
- Annual and combined assignment cost regression.
- Invalid and missing input handling.
- Unsupported country validation.
- Django view integration.
- Financial template rendering.

Expected result:

```text
Ran 48 tests

OK
```

## Official Regulatory Sources

The application contains official references alongside its
financial calculations and immigration requirements.

The Cost Estimate tab includes 41 financial references.
The Immigration tab includes 32 reference links, representing
26 unique references.

The application contains 65 unique official regulatory references
across both tabs.

Principal sources include:

- [Swiss Federal Tax Administration](https://www.estv.admin.ch/)
- [Swiss Income Tax Calculator](https://swisstaxcalculator.estv.admin.ch/#/calculator/income-wealth-tax)
- [Swiss Federal Social Insurance Office](https://www.bsv.admin.ch/)
- [Swiss Contributory Wage Guidance](https://sozialversicherungen.admin.ch/de/d/6944)
- [SVA Zurich Employer Contributions](https://svazurich.ch/unsere-produkte/ahv/beitraege/beitragspflicht/arbeitgebende.html)
- [HMRC Relocation Expenses](https://www.gov.uk/expenses-and-benefits-relocation/whats-exempt)
- [HMRC Accommodation Valuation](https://www.gov.uk/expenses-and-benefits-accommodation/work-out-the-value)
- [UK and Swiss Social Security Guidance](https://www.gov.uk/guidance/social-security-contributions-for-workers-coming-to-the-uk-from-the-eea-or-switzerland)
- [Senior or Specialist Worker Visa](https://www.gov.uk/senior-specialist-worker-visa)
- [Business Visitor Requirements](https://www.gov.uk/standard-visitor/visit-on-business)
- [Electronic Travel Authorisation](https://www.gov.uk/eta)
- [Employer Sponsorship Responsibilities](https://www.gov.uk/uk-visa-sponsorship-employers/your-responsibilities)
- [Immigration Skills Charge](https://www.gov.uk/uk-visa-sponsorship-employers/immigration-skills-charge)

More specific references and regulatory qualifications are
available within the application.

The principal financial regulatory source review was completed
on 16 December 2026.

## Assumptions and Limitations

- The assignment dates and duration are fixed.
- Salary, bonus, housing and exchange rate remain constant
  throughout both assignment years.
- One-off relocation costs apply only to Year 1.
- The hypothetical Swiss calculation uses 2026 Zurich City
  tax parameters for both assignment years.
- The employee is assumed to be UK tax resident in both
  assignment years and to cease Swiss tax residence,
  as specified in the candidate pack.
- UK 2026/27 income tax rates and allowances are applied
  to both assignment years.
- No alternative UK National Insurance calculation is
  implemented if Swiss social security coverage does not apply.
- The assumed Swiss tax profile is single, aged 35, with no
  children, religious affiliation or taxable wealth.
- Swiss pension and accident insurance deductions are estimated
  for hypothetical income tax purposes.
- The UK relocation exemption depends on qualifying expenditure
  and satisfaction of applicable eligibility conditions.
- Continued Swiss social security coverage is assumed,
  subject to posting eligibility and appropriate A1 evidence.
- Swiss unemployment insurance ceilings are approximated
  using annual assignment periods.
- The Swiss family allowance contribution assumes membership
  of the specified SVA Zurich compensation fund.
- The model includes employer-provided housing in the recursive
  Swiss social security gross-up. Swiss wage guidance (WML
  paragraphs 2094–2095) distinguishes benefits in kind from
  net-to-gross conversion.

  For the default scenario, treating housing separately under
  the alternative contribution assumptions produces an indicative
  combined employer cost of £599,374.86, approximately £468.44
  below the baseline estimate, subject to the applicable contribution
  arrangements.
- Additional UK tax arising from absorbed Swiss employee
  social security contributions is excluded.
- Employer-specific pension, insurance and administrative
  costs are excluded.
- Immigration fees use the historical rates applicable
  before the assignment start date.
- Occupation code and sponsor licence status require confirmation.
- Immigration expenditure is presented separately from
  the financial assignment cost.
- Future regulatory changes are not automatically incorporated.

This application provides an indicative estimate rather than
professional tax, payroll or immigration advice.

## Security

- The Django secret key is supplied through an environment variable.
- Local environments, generated databases and cache files
  are excluded from version control.
- Django forms provide server-side input validation.
- Django CSRF protection is used for form submissions.
- The application is configured for local development.

## Project Documentation

Additional documentation is available in the docs/ directory:

- Requirements Analysis
- Planning and Feasibility
- System Design
- Testing and Validation
- Evaluation and Future Improvements

## Future Improvements

- Additional country combinations.
- Configurable assignment dates and duration.
- Year-specific tax and contribution parameters.
- Configurable employee tax profiles.
- Calendar-year Swiss social security calculations.
- Alternative UK National Insurance calculations.
- Employer-specific pension and insurance arrangements.
- Dynamic immigration fee calculations.
- Exportable financial reports.
- Production deployment.

## AI Tool Usage

## AI Tool Usage

ChatGPT was used to research Swiss and UK taxation, international social security, immigration requirements, regulatory sources and financial calculation methodology.

The application was primarily developed by me, with ChatGPT providing assistance with code suggestions, refinement, debugging and automated testing. The implementation was manually performed, reviewed, adapted and tested throughout development by me.

The technical project documentation was created with assistance from ChatGPT.

Claude was used for regulatory research, research verification, independent technical and regulatory audits, and refinement of the supporting project documentation.

## Demonstration Video

Loom recording: To be added before submission.

## Author

Samik Hafeez

BSc (Hons) Applied Artificial Intelligence — First Class

University of Bradford

- GitHub: https://github.com/samikhafeez
- Portfolio: https://samikhafeez.com

Developed for The Cozm Associate AI Engineer technical assessment.
