from django.shortcuts import render

from .forms import AssignmentCostForm

from .services.cost_calculator import calculate_total_assignment_cost

# Create your views here.
def index(request):

    validated = False

    result = None 

    if request.method == "POST":
        form = AssignmentCostForm(request.POST)

        if form.is_valid():


            cleaned_data = form.cleaned_data
            annual_salary = cleaned_data["annual_salary"]
            annual_bonus = cleaned_data["annual_bonus"]
            monthly_housing = cleaned_data["monthly_housing"]
            relocation_allowance = cleaned_data["relocation_allowance"]
            flights_shipping = cleaned_data["flights_shipping"]
            temporary_accommodation = cleaned_data["temporary_accommodation"]
            exchange_rate = cleaned_data["exchange_rate"]

            # Execute the financial calculations engine 

            try:

                result = calculate_total_assignment_cost(
                    annual_salary=annual_salary,
                    annual_bonus=annual_bonus,
                    monthly_housing=monthly_housing,
                    relocation_allowance=relocation_allowance,
                    flights_shipping=flights_shipping,
                    temporary_accommodation=temporary_accommodation,
                    exchange_rate=exchange_rate,
                )

                validated = True
                print(result["total_employer_cost_gbp"])
            except (ValueError, RuntimeError) as error:
                form.add_error(None, str(error))

    else:

        form = AssignmentCostForm()

    context = {
        "form": form,
        "validated": validated,
        "result": result,

    }

    return render(
        request,
        "estimator/index.html",
        context,

       )


