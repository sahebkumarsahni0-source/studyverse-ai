"""Part C automated tests: Adaptive Daily Study Planner + SM-2 Spaced-Repetition Revision Engine."""
from __future__ import annotations

from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from apps.personalization.models import ChapterMastery, Recommendation, SubjectMastery
from apps.personalization.services import get_or_create_profile
from .models import PlannerAuditLog, RevisionSchedule, StudyPlan, StudyPlannerHistory
from .services import compute_exam_countdown_strategy

User = get_user_model()


class StudyPlannerPartCTests(TestCase):
    def setUp(self):
        self.student_a = User.objects.create_user(email="plan_a@test.com", password="Password@123")
        self.student_b = User.objects.create_user(email="plan_b@test.com", password="Password@123")
        self.admin = User.objects.create_superuser(email="plan_admin@test.com", password="Password@123")
        self.client_a = APIClient()
        self.client_a.force_authenticate(user=self.student_a)
        self.client_b = APIClient()
        self.client_b.force_authenticate(user=self.student_b)
        self.client_admin = APIClient()
        self.client_admin.force_authenticate(user=self.admin)

    def test_countdown_strategies(self):
        today = date(2026, 12, 23)
        self.assertEqual(compute_exam_countdown_strategy(None, today), ("general", None))
        self.assertEqual(compute_exam_countdown_strategy(today + timedelta(days=90), today)[0], "foundation")
        self.assertEqual(compute_exam_countdown_strategy(today + timedelta(days=30), today)[0], "practice")
        self.assertEqual(compute_exam_countdown_strategy(today + timedelta(days=10), today)[0], "final_revision")

    def test_daily_plan_weak_subject_weighting_and_no_duplicate(self):
        profile = get_or_create_profile(self.student_a)
        profile.selected_subjects_json = ["Mathematics", "History", "Science"]
        profile.daily_study_minutes = 90
        profile.exam_date = timezone.localdate() + timedelta(days=45)
        profile.save()

        SubjectMastery.objects.create(
            user=self.student_a, subject_name="Mathematics", accuracy_pct=35, classification="weak"
        )
        ChapterMastery.objects.create(
            user=self.student_a,
            subject_name="Mathematics",
            chapter_name="Trigonometry",
            accuracy_pct=30,
            classification="weak",
        )

        r1 = self.client_a.get("/api/v1/study-planner/today/")
        self.assertEqual(r1.status_code, 200)
        plan = r1.data["data"]["plan"]
        self.assertEqual(plan["strategy_phase"], "practice")
        self.assertLessEqual(plan["total_allocated_minutes"], 95)
        # All 3 subjects should remain balanced (weak subject gets more, others not starved)
        by_subj = {t["subject_name"]: t["estimated_minutes"] for t in plan["tasks"]}
        self.assertIn("Mathematics", by_subj)
        self.assertIn("History", by_subj)
        self.assertIn("Science", by_subj)
        self.assertGreater(by_subj["Mathematics"], by_subj["History"])

        # Second call returns same plan (no duplicate)
        r2 = self.client_a.get("/api/v1/study-planner/today/")
        self.assertEqual(r2.data["data"]["plan"]["id"], plan["id"])
        self.assertFalse(r2.data["data"]["created"])
        self.assertEqual(StudyPlan.objects.filter(user=self.student_a, is_active=True).count(), 1)

    def test_sm2_revision_lifecycle_and_repeated_failure_guard(self):
        today = timezone.localdate()
        # Schedule revision twice -> idempotent, no duplicate
        r_sched1 = self.client_a.post(
            "/api/v1/study-planner/revisions/schedule/",
            {
                "entity_type": "topic",
                "entity_id": "trig-01",
                "subject_name": "Mathematics",
                "chapter_name": "Trigonometry",
                "topic_name": "Sin/Cos Identities",
                "base_date": (today - timedelta(days=2)).isoformat(),
            },
            format="json",
        )
        self.assertEqual(r_sched1.status_code, 201)
        rev_id = r_sched1.data["data"]["revision"]["id"]

        r_sched2 = self.client_a.post(
            "/api/v1/study-planner/revisions/schedule/",
            {"entity_type": "topic", "entity_id": "trig-01", "subject_name": "Mathematics"},
            format="json",
        )
        self.assertEqual(r_sched2.status_code, 200)
        self.assertFalse(r_sched2.data["data"]["created"])
        self.assertEqual(RevisionSchedule.objects.filter(user=self.student_a).count(), 1)

        # Due revision appears in revisions/due and gets integrated into today's plan
        r_due = self.client_a.get("/api/v1/study-planner/revisions/due/")
        self.assertEqual(len(r_due.data["data"]["revisions"]), 1)

        r_plan = self.client_a.post("/api/v1/study-planner/generate/", {"force_regenerate": True}, format="json")
        self.assertEqual(r_plan.status_code, 201)
        task_types = [t["task_type"] for t in r_plan.data["data"]["plan"]["tasks"]]
        self.assertIn("revision", task_types)

        # Single wrong answer resets interval to 1d but does NOT flag needs_relearn
        r_w1 = self.client_a.post(
            f"/api/v1/study-planner/revisions/{rev_id}/complete/", {"quality": "wrong"}, format="json"
        )
        self.assertEqual(r_w1.status_code, 200)
        self.assertEqual(r_w1.data["data"]["new_interval_days"], 1)
        self.assertEqual(r_w1.data["data"]["status"], "scheduled")

        # Second consecutive wrong answer -> needs_relearn + Recommendation created
        r_w2 = self.client_a.post(
            f"/api/v1/study-planner/revisions/{rev_id}/complete/", {"quality": "wrong"}, format="json"
        )
        self.assertEqual(r_w2.data["data"]["status"], "needs_relearn")
        self.assertTrue(Recommendation.objects.filter(user=self.student_a).exists())

        # Good -> advances along [1, 3, 7, 15, 30]
        r_good = self.client_a.post(
            f"/api/v1/study-planner/revisions/{rev_id}/complete/", {"quality": "good"}, format="json"
        )
        self.assertEqual(r_good.data["data"]["new_interval_days"], 3)
        self.assertEqual(r_good.data["data"]["status"], "scheduled")
        self.assertGreaterEqual(StudyPlannerHistory.objects.filter(user=self.student_a).count(), 4)

    def test_task_lifecycle_and_legacy_endpoints(self):
        # Legacy endpoint works
        r_leg = self.client_a.post("/api/v1/study-planner/plans/", {"title": "Legacy Plan"}, format="json")
        self.assertEqual(r_leg.status_code, 201)
        plan_id = r_leg.data["data"]["id"]
        today_str = timezone.localdate().isoformat()
        r_add = self.client_a.post(
            f"/api/v1/study-planner/plans/{plan_id}/tasks/",
            {"title": "Legacy Task", "scheduled_date": today_str},
            format="json",
        )
        self.assertEqual(r_add.status_code, 201)
        task_id = r_add.data["data"]["id"]

        # New Part C transitions: start -> complete -> reschedule
        self.assertEqual(self.client_a.post(f"/api/v1/study-planner/tasks/{task_id}/start/").data["data"]["task"]["status"], "started")
        self.assertTrue(self.client_a.post(f"/api/v1/study-planner/tasks/{task_id}/complete/").data["data"]["task"]["is_completed"])
        next_day = (timezone.localdate() + timedelta(days=1)).isoformat()
        r_resched = self.client_a.post(
            f"/api/v1/study-planner/tasks/{task_id}/reschedule/", {"new_date": next_day}, format="json"
        )
        self.assertEqual(r_resched.data["data"]["task"]["scheduled_date"], next_day)

        # Legacy toggle works
        r_tog = self.client_a.post(f"/api/v1/study-planner/tasks/{task_id}/toggle/")
        self.assertTrue(r_tog.data["data"]["is_completed"])

    def test_security_isolation_and_admin_config(self):
        # Unauthenticated blocked
        anon = APIClient()
        self.assertIn(anon.get("/api/v1/study-planner/today/").status_code, (401, 403))

        # Student A creates plan & task
        r_today = self.client_a.get("/api/v1/study-planner/today/")
        task_id = r_today.data["data"]["plan"]["tasks"][0]["id"]

        # Student B cannot modify Student A's task
        self.assertEqual(self.client_b.post(f"/api/v1/study-planner/tasks/{task_id}/complete/").status_code, 404)

        # Student cannot access admin config
        self.assertEqual(self.client_a.get("/api/v1/study-planner/admin/config/").status_code, 403)

        # Admin can read & update config, creating audit log
        r_cfg = self.client_admin.post(
            "/api/v1/study-planner/admin/config/",
            {"max_daily_tasks": 8, "revision_intervals": [1, 2, 5, 10, 21]},
            format="json",
        )
        self.assertEqual(r_cfg.status_code, 200)
        self.assertEqual(r_cfg.data["data"]["config"]["max_daily_tasks"], 8)
        self.assertEqual(PlannerAuditLog.objects.filter(actor=self.admin).count(), 1)
