from django.test import TestCase
from django.urls import reverse

from .models import CustomerSurveyResponse, SurveyResponse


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

    def test_skilled_survey_still_works_alongside_customer_survey(self):
        # Sanity check that adding the customer survey didn't disturb this one.
        response = self.client.post(reverse("home"), data=valid_payload())
        self.assertEqual(response.status_code, 201)
        self.assertEqual(SurveyResponse.objects.count(), 1)


def valid_customer_payload(**overrides):
    payload = {
        "services_needed": ["hairdressing_barbing", "repairs_technical"],
        "services_needed_other": "",
        "discovery_method": ["friend_family", "already_knew"],
        "discovery_method_other": "",
        "discovery_ease": "easy",
        "decision_factors": ["price", "quality_of_work", "location"],
        "decision_factors_other": "",
        "struggled_to_find": "no",
        "struggle_reason": "",
        "trust_factors": ["reviews", "reputation"],
        "trust_factors_other": "",
        "hesitated": "no",
        "hesitation_reason": "",
        "info_needed": ["prices", "location", "contact_info"],
        "info_needed_other": "",
        "biggest_frustration": "It's hard to know who is reliable beforehand.",
        "desired_change": "A simple way to see reviews before contacting someone.",
        "future_interest": "yes_definitely",
        "follow_up_contact": "no",
        "follow_up_name": "",
        "follow_up_phone": "",
    }
    payload.update(overrides)
    return payload


class CustomerSurveyViewTests(TestCase):
    def test_get_customer_survey_page_works(self):
        response = self.client.get(reverse("customer_survey"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "research/customer_home.html")

    def test_valid_customer_submission_is_accepted(self):
        response = self.client.post(
            reverse("customer_survey"), data=valid_customer_payload()
        )
        self.assertEqual(response.status_code, 201)
        body = response.json()
        self.assertTrue(body["success"])
        self.assertEqual(body["message"], "Thank you for sharing your experience.")

    def test_customer_response_created_correctly(self):
        self.client.post(reverse("customer_survey"), data=valid_customer_payload())
        self.assertEqual(CustomerSurveyResponse.objects.count(), 1)
        obj = CustomerSurveyResponse.objects.first()
        self.assertEqual(obj.discovery_ease, "easy")
        self.assertEqual(obj.future_interest, "yes_definitely")

    def test_customer_multi_select_stored_as_list(self):
        self.client.post(reverse("customer_survey"), data=valid_customer_payload())
        obj = CustomerSurveyResponse.objects.first()
        self.assertEqual(
            sorted(obj.services_needed), ["hairdressing_barbing", "repairs_technical"]
        )
        self.assertEqual(
            sorted(obj.decision_factors), ["location", "price", "quality_of_work"]
        )

    def test_decision_factors_over_max_is_rejected(self):
        payload = valid_customer_payload(
            decision_factors=[
                "price",
                "quality_of_work",
                "location",
                "availability",
            ]
        )
        response = self.client.post(reverse("customer_survey"), data=payload)
        self.assertEqual(response.status_code, 400)
        self.assertIn("decision_factors", response.json()["errors"])
        self.assertEqual(CustomerSurveyResponse.objects.count(), 0)

    def test_required_field_missing_is_rejected(self):
        payload = valid_customer_payload()
        del payload["discovery_ease"]
        response = self.client.post(reverse("customer_survey"), data=payload)
        self.assertEqual(response.status_code, 400)
        self.assertIn("discovery_ease", response.json()["errors"])

    def test_struggle_reason_required_when_struggled_yes(self):
        payload = valid_customer_payload(struggled_to_find="yes", struggle_reason="")
        response = self.client.post(reverse("customer_survey"), data=payload)
        self.assertEqual(response.status_code, 400)
        self.assertIn("struggle_reason", response.json()["errors"])

    def test_struggle_reason_not_required_when_struggled_no(self):
        payload = valid_customer_payload(struggled_to_find="no", struggle_reason="")
        response = self.client.post(reverse("customer_survey"), data=payload)
        self.assertEqual(response.status_code, 201)

    def test_struggle_reason_not_required_when_struggled_not_sure(self):
        payload = valid_customer_payload(
            struggled_to_find="not_sure", struggle_reason=""
        )
        response = self.client.post(reverse("customer_survey"), data=payload)
        self.assertEqual(response.status_code, 201)

    def test_hesitation_reason_always_optional(self):
        # Q8's follow-up is optional even when hesitated == "yes".
        payload = valid_customer_payload(hesitated="yes", hesitation_reason="")
        response = self.client.post(reverse("customer_survey"), data=payload)
        self.assertEqual(response.status_code, 201)

    def test_follow_up_contact_yes_requires_name_or_phone(self):
        payload = valid_customer_payload(
            follow_up_contact="yes", follow_up_name="", follow_up_phone=""
        )
        response = self.client.post(reverse("customer_survey"), data=payload)
        self.assertEqual(response.status_code, 400)
        self.assertIn("follow_up_name", response.json()["errors"])

    def test_follow_up_contact_yes_accepted_with_phone_only(self):
        payload = valid_customer_payload(
            follow_up_contact="yes", follow_up_name="", follow_up_phone="08011112222"
        )
        response = self.client.post(reverse("customer_survey"), data=payload)
        self.assertEqual(response.status_code, 201)
        obj = CustomerSurveyResponse.objects.first()
        self.assertEqual(obj.follow_up_phone, "08011112222")

    def test_follow_up_contact_no_clears_contact_fields(self):
        payload = valid_customer_payload(
            follow_up_contact="no",
            follow_up_name="Should be ignored",
            follow_up_phone="0800000000",
        )
        response = self.client.post(reverse("customer_survey"), data=payload)
        self.assertEqual(response.status_code, 201)
        obj = CustomerSurveyResponse.objects.first()
        self.assertEqual(obj.follow_up_name, "")
        self.assertEqual(obj.follow_up_phone, "")

    def test_empty_checkbox_group_is_rejected(self):
        payload = valid_customer_payload()
        del payload["services_needed"]
        response = self.client.post(reverse("customer_survey"), data=payload)
        self.assertEqual(response.status_code, 400)
        self.assertIn("services_needed", response.json()["errors"])

    def test_invalid_choice_value_is_rejected(self):
        payload = valid_customer_payload(discovery_ease="not_a_real_value")
        response = self.client.post(reverse("customer_survey"), data=payload)
        self.assertEqual(response.status_code, 400)
        self.assertIn("discovery_ease", response.json()["errors"])
