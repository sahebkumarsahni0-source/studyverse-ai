"""Integration API tests for all 11 domain apps (Phase 1 Completion)."""
from datetime import date
from decimal import Decimal

from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.core.models import StoredFile
from apps.current_affairs.models import CurrentAffairsArticle
from apps.exams.models import BoardAuthority, Exam, ExamCategory
from apps.notifications.models import Notification
from apps.portals.models import ParentStudentLink
from apps.rewards.models import BalanceType, RewardLedger
from apps.video_learning.models import VideoCourse, VideoLesson


class ElevenDomainAppsAPITests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(email="dom_stu@example.com", password="Password123!")
        self.other = User.objects.create_user(email="dom_other@example.com", password="Password123!")
        self.client = APIClient()
        self.client.force_authenticate(user=self.student)

        cat = ExamCategory.objects.create(slug="dom-cat", name="Boards")
        board = BoardAuthority.objects.create(code="DOM_B", name="CBSE")
        self.exam = Exam.objects.create(category=cat, authority=board, slug="dom-c10", name="Class 10")

    def test_unauthenticated_blocked(self):
        anon = APIClient()
        for url in [
            "/api/v1/analytics/mastery/",
            "/api/v1/notes/",
            "/api/v1/rewards/wallet/",
            "/api/v1/study-planner/plans/",
            "/api/v1/notifications/",
        ]:
            self.assertIn(anon.get(url).status_code, (401, 403))

    def test_analytics_and_exam_intelligence(self):
        self.assertEqual(self.client.get("/api/v1/analytics/mastery/").status_code, 200)
        self.assertEqual(self.client.get("/api/v1/analytics/reports/").status_code, 200)
        self.assertEqual(self.client.get("/api/v1/exam-intelligence/priorities/").status_code, 200)

    def test_answer_checker_private_file_and_owner_isolation(self):
        sf = StoredFile.objects.create(
            owner_module="answer_checker",
            object_key="private/ans/1.jpg",
            original_name="1.jpg",
            content_type="image/jpeg",
            is_private=True,
        )
        res = self.client.post("/api/v1/answer-checker/submissions/", {"file_id": str(sf.id), "prompt_text": "Q1"}, format="json")
        self.assertEqual(res.status_code, 201)
        sub_id = res.data["data"]["id"]

        other_client = APIClient()
        other_client.force_authenticate(user=self.other)
        self.assertEqual(other_client.get(f"/api/v1/answer-checker/submissions/{sub_id}/").status_code, 404)

    def test_community_threads_replies_and_resolve(self):
        t = self.client.post("/api/v1/community/threads/", {"title": "Ohm Law", "body": "Explain V=IR"}, format="json")
        self.assertEqual(t.status_code, 201)
        tid = t.data["data"]["id"]
        r = self.client.post(f"/api/v1/community/threads/{tid}/replies/", {"body": "Voltage = Current * Resistance"}, format="json")
        self.assertEqual(r.status_code, 201)
        res = self.client.post(f"/api/v1/community/threads/{tid}/resolve/")
        self.assertTrue(res.data["data"]["is_resolved"])

    def test_current_affairs_hides_drafts(self):
        CurrentAffairsArticle.objects.create(
            title="Draft News", summary="s", primary_source_name="PIB", primary_source_url="https://pib.gov.in",
            published_date=date.today(), is_published=False,
        )
        CurrentAffairsArticle.objects.create(
            title="Live News", summary="s", primary_source_name="PIB", primary_source_url="https://pib.gov.in",
            published_date=date.today(), is_published=True,
        )
        items = self.client.get("/api/v1/current-affairs/articles/").data["data"]["articles"]
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["title"], "Live News")

    def test_notes_formulas_flashcards_and_sync_version(self):
        n = self.client.post("/api/v1/notes/", {"title": "Light Notes", "body": "Mirror formula"}, format="json")
        self.assertEqual(n.status_code, 201)
        nid = n.data["data"]["id"]
        upd = self.client.patch(f"/api/v1/notes/{nid}/", {"body": "1/f = 1/v + 1/u"}, format="json")
        self.assertEqual(upd.data["data"]["sync_version"], 2)
        fc = self.client.post("/api/v1/notes/flashcards/", {"front_text": "SI unit of force?", "back_text": "Newton"}, format="json")
        self.assertEqual(fc.status_code, 201)

    def test_notifications_and_preferences(self):
        notif = Notification.objects.create(user=self.student, category="study", title="Revise", body="Due today")
        self.assertEqual(self.client.post(f"/api/v1/notifications/{notif.id}/read/").data["data"]["is_read"], True)
        pref = self.client.patch("/api/v1/notifications/preferences/", {"sms_enabled": True}, format="json")
        self.assertTrue(pref.data["data"]["sms_enabled"])

    def test_portals_parent_consent_only_student_can_approve(self):
        parent_client = APIClient()
        parent_client.force_authenticate(user=self.other)
        req = parent_client.post("/api/v1/portals/parent-links/", {"student_email": self.student.email}, format="json")
        self.assertEqual(req.status_code, 201)
        link_id = req.data["data"]["id"]
        self.assertEqual(req.data["data"]["status"], "pending")

        # Parent cannot self-approve!
        self.assertEqual(parent_client.post(f"/api/v1/portals/parent-links/{link_id}/respond/", {"action": "approved"}, format="json").status_code, 404)
        # Student approves
        ok = self.client.post(f"/api/v1/portals/parent-links/{link_id}/respond/", {"action": "approved"}, format="json")
        self.assertEqual(ok.data["data"]["status"], "approved")

    def test_rewards_wallet_separated_balances(self):
        RewardLedger.objects.create(
            user=self.student, balance_type=BalanceType.LEARNING_POINTS, amount=Decimal("100.00"), reference_key="r1", reason="Quiz"
        )
        wallet = self.client.get("/api/v1/rewards/wallet/").data["data"]
        self.assertEqual(wallet["balances"]["learning_points"], "100.00")
        self.assertEqual(wallet["balances"]["affiliate_commission"], "0.00")

    def test_study_planner_and_video_learning(self):
        p = self.client.post("/api/v1/study-planner/plans/", {"title": "Board 30-day"}, format="json")
        pid = p.data["data"]["id"]
        t = self.client.post(f"/api/v1/study-planner/plans/{pid}/tasks/", {"title": "Rest", "scheduled_date": str(date.today()), "is_rest_day": True}, format="json")
        tid = t.data["data"]["id"]
        tog = self.client.post(f"/api/v1/study-planner/tasks/{tid}/toggle/")
        self.assertTrue(tog.data["data"]["is_completed"])

        vc = VideoCourse.objects.create(exam=self.exam, title="Physics", is_published=True)
        VideoLesson.objects.create(course=vc, title="Optics", offline_allowed=False, order=1)
        courses = self.client.get("/api/v1/video-learning/courses/?exam=dom-c10").data["data"]["courses"]
        self.assertEqual(len(courses), 1)
        self.assertFalse(courses[0]["lessons"][0]["offline_allowed"])
