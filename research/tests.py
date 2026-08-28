from django.test import TestCase
from django.urls import reverse

from .models import SurveyResponse


def valid_payload(**overrides):
    payload = {
        "skill": "barbering",
        "skill_other": "",
        "experience": "1_2y",
        "discovery": ["whatsapp", "referrals"],
        "discovery_other": "",
        "acquisition_challenge": "Hard to reach new customers outside my area.",
        "discovery_difficulty": "yes",
        "discovery_difficulty_note": "A client couldn't find my shop last month.",
        "discovery_usefulness": "very_useful",
        "desired_info": ["portfolio", "location", "prices"],
        "desired_info_other": "",
        "trust_factors": "Seeing real reviews from other local customers.",
        "concerns": "Worried about fake reviews or hidden charges.",
        "desired_outcome": "More steady customers throughout the month.",
        "future_interest": "yes",
        "business_name": "Yemi's Barbing Studio",
        "contact_info": "08012345678",
    }
    payload.update(overrides)
    return payload


class SurveyViewTests(TestCase):
    def test_get_survey_page_works(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "research/home.html")

    def test_valid_submission_is_accepted(self):
        response = self.client.post(reverse("home"), data=valid_payload())
        self.assertEqual(response.status_code, 201)
        body = response.json()
        self.assertTrue(body["success"])
        self.assertEqual(body["message"], "Thank you for sharing your experience.")

    def test_survey_response_created_correctly(self):
        self.client.post(reverse("home"), data=valid_payload())
        self.assertEqual(SurveyResponse.objects.count(), 1)
        obj = SurveyResponse.objects.first()
        self.assertEqual(obj.skill, "barbering")
        self.assertEqual(obj.experience, "1_2y")
        self.assertEqual(obj.testing_interest, "yes")
        self.assertEqual(obj.name_or_business, "Yemi's Barbing Studio")

    def test_multi_select_stored_as_list(self):
        self.client.post(reverse("home"), data=valid_payload())
        obj = SurveyResponse.objects.first()
        self.assertEqual(sorted(obj.customer_sources), ["referrals", "whatsapp"])
        self.assertEqual(
            sorted(obj.desired_profile_features), ["location", "portfolio", "prices"]
        )

    def test_missing_required_field_is_rejected(self):
        payload = valid_payload()
        del payload["skill"]
        response = self.client.post(reverse("home"), data=payload)
        self.assertEqual(response.status_code, 400)
        body = response.json()
        self.assertFalse(body["success"])
        self.assertIn("skill", body["errors"])
        self.assertEqual(SurveyResponse.objects.count(), 0)

    def test_empty_checkbox_group_is_rejected(self):
        payload = valid_payload()
        del payload["discovery"]
        response = self.client.post(reverse("home"), data=payload)
        self.assertEqual(response.status_code, 400)
        self.assertIn("discovery", response.json()["errors"])

    def test_whitespace_only_text_is_rejected(self):
        payload = valid_payload(acquisition_challenge="   ")
        response = self.client.post(reverse("home"), data=payload)
        self.assertEqual(response.status_code, 400)
        self.assertIn("acquisition_challenge", response.json()["errors"])

    def test_invalid_choice_value_is_rejected(self):
        payload = valid_payload(skill="not_a_real_skill")
        response = self.client.post(reverse("home"), data=payload)
        self.assertEqual(response.status_code, 400)
        self.assertIn("skill", response.json()["errors"])
