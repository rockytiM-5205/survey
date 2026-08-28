from django.contrib import admin

from .models import SurveyResponse


@admin.register(SurveyResponse)
class SurveyResponseAdmin(admin.ModelAdmin):
    date_hierarchy = "created_at"
    ordering = ("-created_at",)

    list_display = (
        "created_at",
        "skill_display",
        "experience",
        "online_discovery_usefulness",
        "testing_interest",
        "name_or_business",
    )
    list_filter = (
        "skill",
        "experience",
        "online_discovery_usefulness",
        "testing_interest",
        "difficulty_finding_customers",
    )
    search_fields = (
        "name_or_business",
        "contact",
        "skill_other",
        "customer_challenge",
        "trust_factors",
        "concerns",
        "desired_outcome",
    )

    readonly_fields = ("created_at",)

    fieldsets = (
        ("Submitted", {"fields": ("created_at",)}),
        ("About the skill", {"fields": ("skill", "skill_other", "experience")}),
        (
            "Finding customers",
            {
                "fields": (
                    "customer_sources",
                    "customer_sources_other",
                    "customer_challenge",
                    "difficulty_finding_customers",
                    "difficulty_finding_customers_note",
                )
            },
        ),
        (
            "Visibility & trust",
            {
                "fields": (
                    "online_discovery_usefulness",
                    "desired_profile_features",
                    "desired_profile_features_other",
                    "trust_factors",
                )
            },
        ),
        ("Concerns", {"fields": ("concerns", "desired_outcome")}),
        (
            "Future participation",
            {"fields": ("testing_interest", "name_or_business", "contact")},
        ),
    )

    @admin.display(description="Skill")
    def skill_display(self, obj):
        if obj.skill == "other" and obj.skill_other:
            return f"{obj.skill_other} (Other)"
        return obj.get_skill_display()

    def has_add_permission(self, request):
        # Research data comes from the public survey only.
        return False
