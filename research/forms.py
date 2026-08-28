from django import forms

from .models import (
    DESIRED_INFO_CHOICES,
    DISCOVERY_CHOICES,
    EXPERIENCE_CHOICES,
    SKILL_CHOICES,
    TESTING_INTEREST_CHOICES,
    USEFULNESS_CHOICES,
    YES_NO_UNSURE_CHOICES,
)

# Long-text answers that must contain real content, not just whitespace.
REQUIRED_TEXT_FIELDS = [
    "acquisition_challenge",
    "trust_factors",
    "concerns",
    "desired_outcome",
]


class SurveyResponseForm(forms.Form):
    """
    Field names here match the frontend's `name="..."` attributes exactly,
    so `request.POST` can be passed straight in. Mapping onto the model's
    (differently-named) fields happens in the view.
    """

    # Section 1
    skill = forms.ChoiceField(choices=SKILL_CHOICES)
    skill_other = forms.CharField(max_length=80, required=False)
    experience = forms.ChoiceField(choices=EXPERIENCE_CHOICES)

    # Section 2
    discovery = forms.MultipleChoiceField(choices=DISCOVERY_CHOICES)
    discovery_other = forms.CharField(max_length=80, required=False)
    acquisition_challenge = forms.CharField(
        widget=forms.Textarea, max_length=600
    )
    discovery_difficulty = forms.ChoiceField(choices=YES_NO_UNSURE_CHOICES)
    discovery_difficulty_note = forms.CharField(
        widget=forms.Textarea, max_length=300, required=False
    )

    # Section 3
    discovery_usefulness = forms.ChoiceField(choices=USEFULNESS_CHOICES)
    desired_info = forms.MultipleChoiceField(choices=DESIRED_INFO_CHOICES)
    desired_info_other = forms.CharField(max_length=80, required=False)
    trust_factors = forms.CharField(widget=forms.Textarea, max_length=600)

    # Section 4
    concerns = forms.CharField(widget=forms.Textarea, max_length=600)
    desired_outcome = forms.CharField(widget=forms.Textarea, max_length=600)

    # Section 5
    future_interest = forms.ChoiceField(choices=TESTING_INTEREST_CHOICES)
    business_name = forms.CharField(max_length=120, required=False)
    contact_info = forms.CharField(max_length=120, required=False)

    def clean(self):
        cleaned_data = super().clean()

        # Required textareas: reject whitespace-only "answers".
        for field_name in REQUIRED_TEXT_FIELDS:
            value = cleaned_data.get(field_name, "")
            stripped = value.strip() if isinstance(value, str) else ""
            if not stripped:
                self.add_error(field_name, "Please share a short answer.")
            else:
                cleaned_data[field_name] = stripped

        # Trim optional free-text fields too.
        for field_name in (
            "skill_other",
            "discovery_other",
            "discovery_difficulty_note",
            "desired_info_other",
            "business_name",
            "contact_info",
        ):
            value = cleaned_data.get(field_name, "")
            if isinstance(value, str):
                cleaned_data[field_name] = value.strip()

        return cleaned_data

    def to_model_kwargs(self):
        """Map validated frontend field names onto SurveyResponse field names."""
        data = self.cleaned_data
        return {
            "skill": data["skill"],
            "skill_other": data.get("skill_other", ""),
            "experience": data["experience"],
            "customer_sources": data["discovery"],
            "customer_sources_other": data.get("discovery_other", ""),
            "customer_challenge": data["acquisition_challenge"],
            "difficulty_finding_customers": data["discovery_difficulty"],
            "difficulty_finding_customers_note": data.get(
                "discovery_difficulty_note", ""
            ),
            "online_discovery_usefulness": data["discovery_usefulness"],
            "desired_profile_features": data["desired_info"],
            "desired_profile_features_other": data.get("desired_info_other", ""),
            "trust_factors": data["trust_factors"],
            "concerns": data["concerns"],
            "desired_outcome": data["desired_outcome"],
            "testing_interest": data["future_interest"],
            "name_or_business": data.get("business_name", ""),
            "contact": data.get("contact_info", ""),
        }
