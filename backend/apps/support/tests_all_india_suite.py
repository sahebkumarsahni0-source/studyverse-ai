"""Automated test suite for All-India 12 Languages, English & Skills, Achievements, Current Affairs Hub, Community Hub, Multi-Scope Leaderboard, Important Questions & Auto-Reschedule."""
from __future__ import annotations

from datetime import date, timedelta
from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.study_planner.models import StudyPlan, StudyTask


class AllIndiaFeatureSuiteTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="india_student@studyverse.ai",
            password="StrongPassword@123",
            full_name="Priya Kumari",
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_all_india_12_languages(self):
        res = self.client.get("/api/v1/localization/languages/")
        self.assertEqual(res.status_code, 200)
        langs = res.json()["data"]["languages"]
        codes = {x["code"] for x in langs}
        for required in ("hi", "en", "bn", "ta", "te", "mr", "gu", "kn", "ml", "pa", "or", "ur"):
            self.assertIn(required, codes)

    def test_english_skills_hub_and_speaking_partner(self):
        hub = self.client.get("/api/v1/ai-teacher/skills/hub/")
        self.assertEqual(hub.status_code, 200)
        data = hub.json()["data"]
        self.assertGreaterEqual(len(data["hindi_to_english"]), 3)
        self.assertGreaterEqual(len(data["typing_passages"]), 2)
        self.assertGreaterEqual(len(data["computer_mcqs"]), 3)
        self.assertGreaterEqual(len(data["interview_qa"]), 2)

        speak = self.client.post(
            "/api/v1/ai-teacher/skills/speaking-partner/",
            {"sentence": "I am go to school yesterday", "topic": "Daily Routine"},
            format="json",
        )
        self.assertEqual(speak.status_code, 200)
        self.assertTrue(len(speak.json()["data"]["partner_reply"]) > 5)

    def test_achievements_current_affairs_community_leaderboard_important_q_and_reschedule(self):
        ach = self.client.get("/api/v1/rewards/achievements/")
        self.assertEqual(ach.status_code, 200)
        self.assertIn("badges", ach.json()["data"])
        self.assertIn("certificates", ach.json()["data"])
        self.assertIn("milestones", ach.json()["data"])

        ca = self.client.get("/api/v1/current-affairs/hub/")
        self.assertEqual(ca.status_code, 200)
        self.assertGreaterEqual(len(ca.json()["data"]["daily_gk_quiz"]), 5)
        self.assertGreaterEqual(len(ca.json()["data"]["exam_updates"]), 5)

        comm = self.client.get("/api/v1/community/hub/")
        self.assertEqual(comm.status_code, 200)
        self.assertGreaterEqual(len(comm.json()["data"]["study_groups"]), 3)
        self.assertGreaterEqual(len(comm.json()["data"]["topper_tips"]), 3)

        for scope in ("india", "state", "district", "exam", "daily", "weekly", "friends"):
            lb = self.client.get(f"/api/v1/analytics/leaderboard-scopes/?scope={scope}")
            self.assertEqual(lb.status_code, 200)
            self.assertEqual(lb.json()["data"]["scope"], scope)

        iq = self.client.get("/api/v1/questions/important-hub/?difficulty=easy&qtype=objective")
        self.assertEqual(iq.status_code, 200)
        self.assertEqual(iq.json()["data"]["difficulty"], "easy")

        # Missed study task auto-reschedule
        plan = StudyPlan.objects.create(user=self.user, title="BPSC Plan")
        task = StudyTask.objects.create(
            plan=plan,
            title="Revise Polity Article 32",
            scheduled_date=date.today() - timedelta(days=2),
            is_completed=False,
        )
        resched = self.client.post("/api/v1/study-planner/auto-reschedule/")
        self.assertEqual(resched.status_code, 200)
        self.assertEqual(resched.json()["data"]["rescheduled_count"], 1)
        task.refresh_from_db()
        self.assertEqual(task.scheduled_date, date.today() + timedelta(days=1))
