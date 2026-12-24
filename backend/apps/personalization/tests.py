from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.exams.models import BoardAuthority, Chapter, Exam, ExamCategory, ExamConfigVersion, ExamStage, Subject, Topic
from apps.question_bank.models import Question, SourceType, VerificationStatus
from apps.personalization.models import (
    ChapterMastery, IntelligenceAuditLog, Recommendation,
    StudentProgressHistory, SubjectMastery,
)


class PartBStudentIntelligenceTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.alice = User.objects.create_user(email="alice_p@test.local", password="Password@123", full_name="Alice")
        self.bob = User.objects.create_user(email="bob_p@test.local", password="Password@123", full_name="Bob")
        self.admin = User.objects.create_superuser(email="admin_p@test.local", password="Password@123", full_name="Admin")

    def create_exam_bank(self, slug):
        category, _ = ExamCategory.objects.get_or_create(slug="test-category", defaults={"name": "Test Exams"})
        authority, _ = BoardAuthority.objects.get_or_create(code="TEST", defaults={"name": "Test Authority"})
        exam = Exam.objects.create(category=category, authority=authority, slug=slug, name=slug.upper())
        version = ExamConfigVersion.objects.create(exam=exam, version_number=1, label="Current", is_current=True, config_json={})
        stage = ExamStage.objects.create(version=version, name="Prelims")
        created = []
        for subject_name, chapter_name, prefix in (("Maths", "Trigonometry", "m"), ("Polity", "Articles", "p")):
            subject = Subject.objects.create(stage=stage, name=subject_name)
            chapter = Chapter.objects.create(subject=subject, name=chapter_name)
            topic = Topic.objects.create(chapter=chapter, name=f"{chapter_name} basics")
            for index in range(1, 4):
                q = Question.objects.create(
                    topic=topic,
                    source_type=SourceType.TEACHER_VERIFIED,
                    verification_status=VerificationStatus.PUBLISHED,
                    difficulty="medium",
                    prompt_text=f"{prefix}{index}: choose the correct option",
                    options_json=[{"key": "A", "text": "Correct"}, {"key": "B", "text": "Incorrect"}],
                    correct_option_key="A",
                )
                created.append(q)
        return created

    def test_unauthorized_access_blocked(self):
        res = self.client.get("/api/v1/personalization/profile/")
        self.assertIn(res.status_code, (401, 403))

    def test_new_student_profile_and_history_preserved(self):
        self.client.force_authenticate(user=self.alice)
        r1 = self.client.get("/api/v1/personalization/profile/")
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r1.json()["data"]["estimated_learning_speed"], "calibrating")
        r2 = self.client.patch(
            "/api/v1/personalization/profile/",
            {"selected_exam": "bpsc", "class_or_board": "Bihar Board", "daily_study_minutes": 120, "selected_subjects": ["Maths", "Polity"]},
            format="json",
        )
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(r2.json()["data"]["selected_exam"], "bpsc")
        self.assertEqual(StudentProgressHistory.objects.filter(user=self.alice).count(), 1)

    def test_diagnostic_uses_published_questions_and_server_side_scoring(self):
        self.create_exam_bank("ssc")
        self.client.force_authenticate(user=self.alice)
        start = self.client.post("/api/v1/personalization/diagnostic/start/", {"exam_slug": "ssc"}, format="json")
        self.assertEqual(start.status_code, 201)
        data = start.json()["data"]
        aid = data["assessment_id"]
        q = data["current_question"]
        self.assertNotIn("correct_option_key", q)

        # Client-supplied is_correct=True must be ignored; option B is incorrect.
        ans = self.client.post(
            f"/api/v1/personalization/diagnostic/{aid}/answer/",
            {"question_key": q["question_key"], "answer": "B", "is_correct": True, "time_taken_seconds": 30},
            format="json",
        )
        self.assertEqual(ans.status_code, 200)
        self.assertFalse(ans.json()["data"]["is_correct"])
        self.assertEqual(ans.json()["data"]["next_difficulty"], "easy")

        dup = self.client.post(
            f"/api/v1/personalization/diagnostic/{aid}/answer/",
            {"question_key": q["question_key"], "answer": "A", "time_taken_seconds": 10},
            format="json",
        )
        self.assertEqual(dup.status_code, 400)
        self.assertEqual(dup.json()["error"]["code"], "DUPLICATE_ATTEMPT")

        comp = self.client.post(f"/api/v1/personalization/diagnostic/{aid}/complete/", {}, format="json")
        self.assertEqual(comp.status_code, 200)
        self.assertEqual(comp.json()["data"]["weak_topics"], [])
        self.assertEqual(ChapterMastery.objects.get(user=self.alice, chapter_name="Trigonometry").classification, "insufficient_data")

    def test_repeated_wrong_answers_mastery_speed_recommendations_and_isolation(self):
        self.create_exam_bank("upsc")
        self.client.force_authenticate(user=self.alice)
        start = self.client.post("/api/v1/personalization/diagnostic/start/", {"exam_slug": "upsc"}, format="json")
        self.assertEqual(start.status_code, 201)
        aid = start.json()["data"]["assessment_id"]
        question = start.json()["data"]["current_question"]
        results = []
        for i in range(6):
            answer = "B" if i < 3 else "A"
            payload = {"question_key": question["question_key"], "answer": answer, "time_taken_seconds": 2 if i == 0 else (40 if i < 3 else 20)}
            if i == 1: payload["error_category"] = "conceptual"
            if i == 2: payload["error_category"] = "calculation"
            result = self.client.post(f"/api/v1/personalization/diagnostic/{aid}/answer/", payload, format="json")
            self.assertEqual(result.status_code, 200)
            results.append(result.json()["data"])
            question = result.json()["data"].get("next_question")
            if i < 5: self.assertIsNotNone(question)
        self.assertTrue(results[-1]["is_complete"])

        comp = self.client.post(f"/api/v1/personalization/diagnostic/{aid}/complete/", {}, format="json")
        self.assertEqual(comp.status_code, 200)
        report = comp.json()["data"]
        self.assertIn("Maths: Trigonometry", report["weak_topics"])
        self.assertIn("Polity: Articles", report["strong_topics"])
        self.assertEqual(report["guessed_count"], 1)
        self.assertEqual(report["error_breakdown"]["conceptual"], 1)
        self.assertEqual(report["error_breakdown"]["calculation"], 1)
        self.assertEqual(report["error_breakdown"]["guessing"], 1)
        self.assertEqual(SubjectMastery.objects.get(user=self.alice, subject_name="Maths").classification, "weak")
        self.assertEqual(SubjectMastery.objects.get(user=self.alice, subject_name="Polity").classification, "strong")
        self.assertGreaterEqual(Recommendation.objects.filter(user=self.alice).count(), 2)

        self.client.force_authenticate(user=self.bob)
        self.assertEqual(self.client.get(f"/api/v1/personalization/diagnostic/{aid}/result/").status_code, 404)

    def test_admin_rules_require_admin_and_write_audit_log(self):
        self.client.force_authenticate(user=self.alice)
        self.assertEqual(self.client.get("/api/v1/personalization/admin/rules/").status_code, 403)
        self.client.force_authenticate(user=self.admin)
        res = self.client.post(
            "/api/v1/personalization/admin/rules/",
            {"min_attempts_for_weakness": 4, "weakness_accuracy_threshold": "55.00"},
            format="json",
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["data"]["min_attempts_for_weakness"], 4)
        self.assertEqual(IntelligenceAuditLog.objects.filter(actor=self.admin).count(), 1)
