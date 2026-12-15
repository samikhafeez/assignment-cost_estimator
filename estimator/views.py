from django.shortcuts import render

from .forms import AssignmentCostForm

# Create your views here.
def index(request):

    validated = False

    if request.method == "POST":
        form = AssignmentCostForm(request.POST)

        if form.is_valid():

            validated = True

    else:

        form = AssignmentCostForm()

    context = {
        "form": form,
        "validated": validated,

    }

    return render(
        request,
        "estimator/index.html",
        context,

       )


