from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_http_methods

from .forms import CustomerSurveyResponseForm, SurveyResponseForm
from .models import CustomerSurveyResponse, SurveyResponse


@require_http_methods(["GET", "POST"])
def home(request):
    if request.method == "POST":
        return _handle_submission(request)
    return render(request, "research/home.html")


def _handle_submission(request):
    form = SurveyResponseForm(request.POST)

    if not form.is_valid():
        return JsonResponse(
            {"success": False, "errors": form.errors},
            status=400,
        )

    SurveyResponse.objects.create(**form.to_model_kwargs())

    return JsonResponse(
        {
            "success": True,
            "message": "Thank you for sharing your experience.",
        },
        status=201,
    )


@require_http_methods(["GET", "POST"])
def customer_survey(request):
    if request.method == "POST":
        return _handle_customer_submission(request)
    return render(request, "research/customer_home.html")


def _handle_customer_submission(request):
    form = CustomerSurveyResponseForm(request.POST)

    if not form.is_valid():
        return JsonResponse(
            {"success": False, "errors": form.errors},
            status=400,
        )

    CustomerSurveyResponse.objects.create(**form.to_model_kwargs())

    return JsonResponse(
        {
            "success": True,
            "message": "Thank you for sharing your experience.",
        },
        status=201,
    )
