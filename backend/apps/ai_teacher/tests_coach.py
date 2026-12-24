"""Tests for Autonomous AI Topper Coach (overview, lessons, practice security & mastery)."""
from __future__ import annotations

import json
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from apps.notes.models import Note
from apps.personalization.models import StudentLearningProfile, SubjectMastery

User = get_user_model()


class AITopperCoachTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="class10@example.com", password="TestPassword@123", full_name="Class 10 Student")
        self.other = User.objects.create_user(email="other@example.com", password="TestPassword@123", full_name="Other Student")
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)
        StudentLearningProfile.objects.update_or_create(
            user=self.user,
            defaults={
                "class_or_board": "Class 10 - Bihar Board",
                "selected_exam": "Board Exam",
                "selected_subjects_json": ["Maths", "Science"],
                "daily_study_minutes": 120,
            },
        )

    def test_coach_overview_returns_student_profile_and_honest_provider_status(self):
        r = self.client.get("/api/v1/ai-teacher/coach/overview/")
        self.assertEqual(r.status_code, 200)
        data = r.json()["data"]
        self.assertEqual(data["profile"]["class_or_board"], "Class 10 - Bihar Board")
        self.assertEqual(data["recommended_subject"], "Maths")
        self.assertFalse(data["ai_provider_ready"])

    def test_coach_lesson_saves_note_when_requested(self):
        r = self.client.post(
            "/api/v1/ai-teacher/coach/lesson/",
            {"subject": "Science", "topic": "Light Reflection", "language": "hi", "save_to_notes": True},
            format="json",
        )
        self.assertEqual(r.status_code, 200)
        data = r.json()["data"]
        self.assertEqual(data["subject"], "Science")
        self.assertIsNotNone(data["saved_note_id"])
        self.assertTrue(Note.objects.filter(id=data["saved_note_id"], owner=self.user).exists())

    def test_practice_without_live_key_returns_honest_empty_no_dummy_questions(self):
        r = self.client.post(
            "/api/v1/ai-teacher/coach/practice/generate/",
            {"subject": "Maths", "topic": "Quadratic Equations", "count": 3},
            format="json",
        )
        self.assertEqual(r.status_code, 200)
        data = r.json()["data"]
        self.assertFalse(data["provider_configured"])
        self.assertTrue(data["is_simulated"])
        self.assertEqual(data["questions"], [])

    @patch("apps.ai_teacher.coach.route_ai_request")
    def test_practice_live_quiz_hides_answers_and_updates_mastery_with_owner_isolation(self, mock_route):
        sample_mcqs = [
            {
                "prompt": "What is the value of sin(90°)?",
                "options": [
                    {"key": "A", "text": "0"},
                    {"key": "B", "text": "1"},
                    {"key": "C", "text": "1/2"},
                    {"key": "D", "text": "-1"},
                ],
                "correct_key": "B",
                "hint": "Recall the standard trigonometric table.",
                "explanation": "sin(90°) = 1.",
            }
        ]
        mock_route.return_value = {
            "is_simulated": False,
            "provider_status": "OK",
            "model_name": "gemini-live-mock",
            "text": json.dumps(sample_mcqs),
        }

        gen = self.client.post(
            "/api/v1/ai-teacher/coach/practice/generate/",
            {"subject": "Maths", "topic": "Trigonometry", "count": 1},
            format="json",
        )
        self.assertEqual(gen.status_code, 200)
        gdata = gen.json()["data"]
        self.assertTrue(gdata["provider_configured"])
        self.assertIn("AI-Generated Practice", gdata["source_type_label"])
        self.assertEqual(len(gdata["questions"]), 1)
        # Correct answer security: must NOT expose correct_key or explanation before answering
        self.assertNotIn("correct_key", gdata["questions"][0])
        self.assertNotIn("explanation", gdata["questions"][0])

        quiz_id = gdata["quiz_id"]

        # Owner isolation: another user cannot submit to this quiz
        other_client = APIClient()
        other_client.force_authenticate(user=self.other)
        forbidden = other_client.post(
            f"/api/v1/ai-teacher/coach/practice/{quiz_id}/answer/",
            {"question_index": 0, "answer": "B"},
            format="json",
        )
        self.assertEqual(forbidden.status_code, 404)

        # Student submits correct answer -> explanation revealed + SubjectMastery updated
        ans = self.client.post(
            f"/api/v1/ai-teacher/coach/practice/{quiz_id}/answer/",
            {"question_index": 0, "answer": "B"},
            format="json",
        )
        self.assertEqual(ans.status_code, 200)
        adata = ans.json()["data"]
        self.assertTrue(adata["is_correct"])
        self.assertEqual(adata["correct_key"], "B")
        self.assertEqual(adata["explanation"], "sin(90°) = 1.")
        self.assertTrue(adata["is_complete"])

        mastery = SubjectMastery.objects.get(user=self.user, subject_name="Maths")
        self.assertEqual(mastery.attempts, 1)
        self.assertEqual(mastery.correct, 1)
        self.assertEqual(mastery.classification, "strong")
