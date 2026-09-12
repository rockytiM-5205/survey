from django import forms

from .models import (
    CUSTOMER_YES_NO_UNSURE_CHOICES,
    DESIRED_INFO_CHOICES,
    DISCOVERY_CHOICES,
    DISCOVERY_EASE_CHOICES,
    EXPERIENCE_CHOICES,
    FOLLOW_UP_CONTACT_CHOICES,
    FUTURE_INTEREST_CHOICES,
    SKILL_CHOICES,
    TESTING_INTEREST_CHOICES,
    USEFULNESS_CHOICES,
    YES_NO_UNSURE_CHOICES,
)

# Options a customer-survey checkbox group offers, keyed by the frontend
# field name — used to validate incoming values without trusting the client.
SERVICES_NEEDED_CHOICES = [
    ("hairdressing_barbing", "Hairdressing / Barbing"),
    ("tailoring_fashion", "Tailoring / Fashion"),
    ("food_catering", "Food / Catering"),
    ("photography_videography", "Photography / Videography"),
    ("graphics_design", "Graphics / Design"),
    ("beauty_makeup_skincare", "Beauty / Makeup / Skincare"),
    ("repairs_technical", "Repairs / Technical Services"),
    ("cleaning_laundry", "Cleaning / Laundry"),
    ("building_artisan", "Building / Artisan Services"),
    ("technology_computer", "Technology / Computer Services"),
    ("delivery_errand", "Delivery / Errand Services"),
    ("other", "Other"),
]

CUSTOMER_DISCOVERY_METHOD_CHOICES = [
    ("friend_family", "Friend/family"),
    ("recommended", "Someone recommended them"),
    ("whatsapp_status", "WhatsApp status"),
    ("whatsapp_group", "WhatsApp group"),
    ("instagram", "Instagram"),
    ("tiktok", "TikTok"),
    ("facebook", "Facebook"),
    ("google_maps", "Google / Google Maps"),
    ("saw_shop", "Saw shop/workplace"),
    ("asked_around", "Asked people around"),
    ("already_knew", "Already knew them"),
    ("they_contacted_me", "They contacted/reached me"),
    ("other", "Other"),
]

DECISION_FACTOR_CHOICES = [
    ("price", "Price"),
    ("quality_of_work", "Quality of work"),
    ("recommendation", "Recommendation from trusted person"),
    ("reviews_ratings", "Reviews/ratings"),
    ("portfolio", "Previous work/portfolio"),
    ("experience", "Experience"),
    ("location", "Location"),
    ("availability", "Availability"),
    ("response_speed", "Response speed"),
    ("communication", "Communication/customer service"),
    ("reputation", "Reputation"),
    ("trustworthiness", "Trustworthiness"),
    ("other", "Other"),
]

CUSTOMER_TRUST_FACTOR_CHOICES = [
    ("recommendation_known", "Recommendation from someone known"),
    ("reviews", "Reviews from previous customers"),
    ("seeing_previous_work", "Seeing previous work"),
    ("reputation", "Reputation"),
    ("clear_prices", "Clear prices"),
    ("meeting_in_person", "Meeting in person"),
    ("location_shop", "Location/physical shop"),
    ("communication", "Communication"),
    ("proof_genuine", "Proof they are genuine"),
    ("social_proof_numbers", "Number of people who have used the service"),
    ("social_media_presence", "Social media presence"),
    ("other", "Other"),
]

INFO_NEEDED_CHOICES = [
    ("services", "Services"),
    ("prices", "Prices"),
    ("photos_videos", "Photos/videos of previous work"),
    ("reviews", "Customer reviews"),
    ("ratings", "Ratings"),
    ("location", "Location"),
    ("availability", "Availability"),
    ("experience", "Experience"),
    ("contact_info", "Contact info"),
    ("response_time", "Response time"),
    ("business_hours", "Business hours"),
    ("other", "Other"),
]

MAX_DECISION_FACTORS = 3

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


class CustomerSurveyResponseForm(forms.Form):
    """
    Field names match the customer survey template's `name="..."` attributes.
    Kept as a separate Form (rather than bolting onto SurveyResponseForm)
    since the question set, choices, and conditional rules are unrelated.
    """

    # Section 1
    services_needed = forms.MultipleChoiceField(choices=SERVICES_NEEDED_CHOICES)
    services_needed_other = forms.CharField(max_length=80, required=False)
    discovery_method = forms.MultipleChoiceField(
        choices=CUSTOMER_DISCOVERY_METHOD_CHOICES
    )
    discovery_method_other = forms.CharField(max_length=80, required=False)

    # Section 2
    discovery_ease = forms.ChoiceField(choices=DISCOVERY_EASE_CHOICES)
    decision_factors = forms.MultipleChoiceField(choices=DECISION_FACTOR_CHOICES)
    decision_factors_other = forms.CharField(max_length=80, required=False)

    # Section 3
    struggled_to_find = forms.ChoiceField(choices=CUSTOMER_YES_NO_UNSURE_CHOICES)
    struggle_reason = forms.CharField(
        widget=forms.Textarea, max_length=600, required=False
    )
    trust_factors = forms.MultipleChoiceField(choices=CUSTOMER_TRUST_FACTOR_CHOICES)
    trust_factors_other = forms.CharField(max_length=80, required=False)

    # Section 4
    hesitated = forms.ChoiceField(choices=CUSTOMER_YES_NO_UNSURE_CHOICES)
    hesitation_reason = forms.CharField(
        widget=forms.Textarea, max_length=600, required=False
    )
    info_needed = forms.MultipleChoiceField(choices=INFO_NEEDED_CHOICES)
    info_needed_other = forms.CharField(max_length=80, required=False)

    # Section 5
    biggest_frustration = forms.CharField(widget=forms.Textarea, max_length=600)
    desired_change = forms.CharField(widget=forms.Textarea, max_length=600)

    # Section 6
    future_interest = forms.ChoiceField(choices=FUTURE_INTEREST_CHOICES)
    follow_up_contact = forms.ChoiceField(choices=FOLLOW_UP_CONTACT_CHOICES)
    follow_up_name = forms.CharField(max_length=120, required=False)
    follow_up_phone = forms.CharField(max_length=120, required=False)

    def clean_decision_factors(self):
        values = self.cleaned_data["decision_factors"]
        if len(values) > MAX_DECISION_FACTORS:
            raise forms.ValidationError(
                f"Please select up to {MAX_DECISION_FACTORS} options."
            )
        return values

    def clean(self):
        cleaned_data = super().clean()

        # Required long-text answers: reject whitespace-only "answers".
        for field_name in ("biggest_frustration", "desired_change"):
            value = cleaned_data.get(field_name, "")
            stripped = value.strip() if isinstance(value, str) else ""
            if not stripped:
                self.add_error(field_name, "Please share a short answer.")
            else:
                cleaned_data[field_name] = stripped

        # Q6: struggle_reason is required only when Q5 ("struggled_to_find") is Yes.
        if cleaned_data.get("struggled_to_find") == "yes":
            reason = cleaned_data.get("struggle_reason", "").strip()
            if not reason:
                self.add_error(
                    "struggle_reason",
                    "Please briefly tell us what made it difficult.",
                )
            cleaned_data["struggle_reason"] = reason

        # Q13: when the user opts in to follow-up contact, at least one of
        # name / phone is needed for that opt-in to be useful — otherwise
        # both stay fully optional and are cleared if provided anyway.
        if cleaned_data.get("follow_up_contact") == "yes":
            name = cleaned_data.get("follow_up_name", "").strip()
            phone = cleaned_data.get("follow_up_phone", "").strip()
            if not name and not phone:
                self.add_error(
                    "follow_up_name",
                    "Please provide a name or a phone number so we can reach you.",
                )
            cleaned_data["follow_up_name"] = name
            cleaned_data["follow_up_phone"] = phone
        else:
            cleaned_data["follow_up_name"] = ""
            cleaned_data["follow_up_phone"] = ""

        # Trim remaining optional free-text fields.
        for field_name in (
            "services_needed_other",
            "discovery_method_other",
            "decision_factors_other",
            "trust_factors_other",
            "info_needed_other",
            "hesitation_reason",
        ):
            value = cleaned_data.get(field_name, "")
            if isinstance(value, str):
                cleaned_data[field_name] = value.strip()

        return cleaned_data

    def to_model_kwargs(self):
        data = self.cleaned_data
        return {
            "services_needed": data["services_needed"],
            "services_needed_other": data.get("services_needed_other", ""),
            "discovery_method": data["discovery_method"],
            "discovery_method_other": data.get("discovery_method_other", ""),
            "discovery_ease": data["discovery_ease"],
            "decision_factors": data["decision_factors"],
            "decision_factors_other": data.get("decision_factors_other", ""),
            "struggled_to_find": data["struggled_to_find"],
            "struggle_reason": data.get("struggle_reason", ""),
            "trust_factors": data["trust_factors"],
            "trust_factors_other": data.get("trust_factors_other", ""),
            "hesitated": data["hesitated"],
            "hesitation_reason": data.get("hesitation_reason", ""),
            "info_needed": data["info_needed"],
            "info_needed_other": data.get("info_needed_other", ""),
            "biggest_frustration": data["biggest_frustration"],
            "desired_change": data["desired_change"],
            "future_interest": data["future_interest"],
            "follow_up_contact": data["follow_up_contact"],
            "follow_up_name": data.get("follow_up_name", ""),
            "follow_up_phone": data.get("follow_up_phone", ""),
        }
