from django.db import models


# ---------------------------------------------------------------------------
# Choice sets — values here match the frontend's input `value="..."` attrs
# exactly. Do not rename these without updating the survey template's JS/HTML.
# ---------------------------------------------------------------------------

SKILL_CHOICES = [
    ("hairdressing", "Hairdressing"),
    ("barbering", "Barbering"),
    ("tailoring", "Tailoring / Fashion"),
    ("shoe_making", "Shoe making / Repair"),
    ("phone_computer_repair", "Phone / Computer repair"),
    ("photography_videography", "Photography / Videography"),
    ("graphics_creative", "Graphics / Creative work"),
    ("catering_food", "Catering / Food"),
    ("makeup_beauty", "Makeup / Beauty"),
    ("other", "Other"),
]

EXPERIENCE_CHOICES = [
    ("lt_6m", "Less than 6 months"),
    ("6m_1y", "6 months – 1 year"),
    ("1_2y", "1–2 years"),
    ("2_5y", "2–5 years"),
    ("gt_5y", "More than 5 years"),
]

DISCOVERY_CHOICES = [
    ("friends_family", "Friends / Family"),
    ("referrals", "Referrals from existing customers"),
    ("whatsapp", "WhatsApp"),
    ("instagram", "Instagram"),
    ("tiktok", "TikTok"),
    ("passersby", "People passing by"),
    ("workplace_shop", "My workplace / shop"),
    ("other", "Other"),
]

YES_NO_UNSURE_CHOICES = [
    ("yes", "Yes"),
    ("no", "No"),
    ("not_sure", "Not sure"),
]

USEFULNESS_CHOICES = [
    ("very_useful", "Very useful"),
    ("somewhat_useful", "Somewhat useful"),
    ("not_useful", "Not useful"),
    ("not_sure", "I'm not sure"),
]

DESIRED_INFO_CHOICES = [
    ("portfolio", "Previous work / portfolio"),
    ("services", "Services offered"),
    ("prices", "Prices"),
    ("reviews", "Reviews"),
    ("location", "Location"),
    ("availability", "Availability"),
    ("experience", "Experience"),
    ("ratings", "Customer ratings"),
    ("booking", "Booking option"),
    ("other", "Other"),
]

TESTING_INTEREST_CHOICES = [
    ("yes", "Yes"),
    ("maybe", "Maybe"),
    ("no", "No"),
]


class SurveyResponse(models.Model):
    # --- Section 1: about the skill -------------------------------------
    skill = models.CharField(max_length=32, choices=SKILL_CHOICES)
    skill_other = models.CharField(max_length=80, blank=True)
    experience = models.CharField(max_length=16, choices=EXPERIENCE_CHOICES)

    # --- Section 2: finding customers ------------------------------------
    customer_sources = models.JSONField(default=list)
    customer_sources_other = models.CharField(max_length=80, blank=True)
    customer_challenge = models.TextField(max_length=600)
    difficulty_finding_customers = models.CharField(
        max_length=16, choices=YES_NO_UNSURE_CHOICES
    )
    difficulty_finding_customers_note = models.TextField(max_length=300, blank=True)

    # --- Section 3: visibility & trust -----------------------------------
    online_discovery_usefulness = models.CharField(
        max_length=20, choices=USEFULNESS_CHOICES
    )
    desired_profile_features = models.JSONField(default=list)
    desired_profile_features_other = models.CharField(max_length=80, blank=True)
    trust_factors = models.TextField(max_length=600)

    # --- Section 4: concerns ----------------------------------------------
    concerns = models.TextField(max_length=600)
    desired_outcome = models.TextField(max_length=600)

    # --- Section 5: future participation -----------------------------------
    testing_interest = models.CharField(max_length=8, choices=TESTING_INTEREST_CHOICES)
    name_or_business = models.CharField(max_length=120, blank=True)
    contact = models.CharField(max_length=120, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Survey response"
        verbose_name_plural = "Survey responses"

    def __str__(self):
        label = self.get_skill_display()
        if self.skill == "other" and self.skill_other:
            label = self.skill_other
        return f"{label} — {self.created_at:%Y-%m-%d %H:%M}"


# ---------------------------------------------------------------------------
# Customer / demand-side survey — separate model on purpose.
# The skilled-provider survey (above) and this one share almost no fields,
# so one shared model would mean a pile of always-null columns on either
# side. Keeping them separate keeps each table clean and easy to analyze.
# ---------------------------------------------------------------------------

DISCOVERY_EASE_CHOICES = [
    ("very_easy", "Very easy"),
    ("easy", "Easy"),
    ("neutral", "Neither easy nor difficult"),
    ("difficult", "Difficult"),
    ("very_difficult", "Very difficult"),
]

CUSTOMER_YES_NO_UNSURE_CHOICES = [
    ("yes", "Yes"),
    ("no", "No"),
    ("not_sure", "Not sure"),
]

FUTURE_INTEREST_CHOICES = [
    ("yes_definitely", "Yes, definitely"),
    ("maybe", "Maybe"),
    ("no", "No"),
]

FOLLOW_UP_CONTACT_CHOICES = [
    ("yes", "Yes"),
    ("no", "No"),
]


class CustomerSurveyResponse(models.Model):
    # --- Section 1: recent experience ------------------------------------
    services_needed = models.JSONField(default=list)
    services_needed_other = models.CharField(max_length=80, blank=True)
    discovery_method = models.JSONField(default=list)
    discovery_method_other = models.CharField(max_length=80, blank=True)

    # --- Section 2: finding and choosing ----------------------------------
    discovery_ease = models.CharField(max_length=16, choices=DISCOVERY_EASE_CHOICES)
    decision_factors = models.JSONField(default=list)
    decision_factors_other = models.CharField(max_length=80, blank=True)

    # --- Section 3: unmet need & trust -------------------------------------
    struggled_to_find = models.CharField(
        max_length=16, choices=CUSTOMER_YES_NO_UNSURE_CHOICES
    )
    struggle_reason = models.TextField(max_length=600, blank=True)
    trust_factors = models.JSONField(default=list)
    trust_factors_other = models.CharField(max_length=80, blank=True)

    # --- Section 4: hesitation & information --------------------------------
    hesitated = models.CharField(
        max_length=16, choices=CUSTOMER_YES_NO_UNSURE_CHOICES
    )
    hesitation_reason = models.TextField(max_length=600, blank=True)
    info_needed = models.JSONField(default=list)
    info_needed_other = models.CharField(max_length=80, blank=True)

    # --- Section 5: biggest problems ----------------------------------------
    biggest_frustration = models.TextField(max_length=600)
    desired_change = models.TextField(max_length=600)

    # --- Section 6: future research -----------------------------------------
    future_interest = models.CharField(max_length=16, choices=FUTURE_INTEREST_CHOICES)
    follow_up_contact = models.CharField(
        max_length=8, choices=FOLLOW_UP_CONTACT_CHOICES
    )
    follow_up_name = models.CharField(max_length=120, blank=True)
    follow_up_phone = models.CharField(max_length=120, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Customer survey response"
        verbose_name_plural = "Customer survey responses"

    def __str__(self):
        return f"Customer response — {self.created_at:%Y-%m-%d %H:%M}"
