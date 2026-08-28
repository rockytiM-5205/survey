from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_http_methods

from .forms import SurveyResponseForm
from .models import SurveyResponse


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
