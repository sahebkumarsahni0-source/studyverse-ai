"""Automated tests for Centralized AI Knowledge & Learning Database (RAG + Hybrid Search).

Covers:
1. Retrieval accuracy (hybrid exact keyword + vector cosine similarity + RRF).
2. Wrong-answer conflict detection against verified official sources.
3. Anti-hallucination guard (ungrounded query never returns official_verified).
4. Hard guard preventing AI-generated content from being promoted to official_verified.
5. Backend-enforced Exam/Class/Subject access isolation (forged client overrides ignored).
6. Student learning memory vs Knowledge Database separation (no PII FKs & zero cross-user leakage).
7. Immutable content versioning & source history on updates.
8. Private object storage enforcement (`is_private=True`).
9. Safe Addendum A provider switching (preserves all Knowledge records & documents).
10. Zero-downtime dual-index embedding migration, cutover & rollback.
11. Admin overview real metrics & missing-topics reporting.
"""
from django.core.exceptions import ValidationError
from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.content_ingestion.models import StudentExamProfile
from apps.core.models import StoredFile
from apps.exams.models import BoardAuthority, Chapter, Exam, ExamCategory, ExamConfigVersion, ExamStage, Subject, Topic
from apps.integrations.models import IntegrationCategory, IntegrationConfiguration, IntegrationEnvironment, IntegrationProvider
from .models import (
    ContentOrigin,
    EmbeddingModelRegistry,
    KBVerificationStatus,
    KnowledgeEmbedding,
    KnowledgeItem,
    KnowledgeVersion,
)
from .pgvector_sql import get_hybrid_search_sql_reference, get_pgvector_setup_sql
from .services import (
    create_knowledge_item,
    cutover_embedding_model,
    detect_answer_conflict,
    get_admin_knowledge_overview,
    hybrid_search,
    rag_answer,
    resolve_active_provider,
    retrieve_for_student,
    rollback_embedding_model,
    run_reembedding_batch,
    start_reembedding_job,
    update_knowledge_item,
)


class KnowledgeBaseRAGTests(TestCase):
    def setUp(self):
        self.cat_school = ExamCategory.objects.create(slug="school-boards", name="School Boards")
        self.cat_police = ExamCategory.objects.create(slug="police-defence", name="Police & Defence")
        self.board_cbse = BoardAuthority.objects.create(code="CBSE_T", name="CBSE Test")
        self.board_bseb = BoardAuthority.objects.create(code="BSEB_T", name="BSEB Test")
        self.exam_c10 = Exam.objects.create(category=self.cat_school, authority=self.board_cbse, slug="class-10-t", name="Class 10")
        self.exam_c12 = Exam.objects.create(category=self.cat_school, authority=self.board_cbse, slug="class-12-sci-t", name="Class 12 Science")
        self.exam_bp = Exam.objects.create(category=self.cat_police, authority=self.board_bseb, slug="bihar-police-t", name="Bihar Police")

        # Syllabus topic with NO knowledge item (should appear in missing_topics)
        ver = ExamConfigVersion.objects.create(exam=self.exam_c10, version_number=1, label="2026")
        stage = ExamStage.objects.create(version=ver, name="Board", order=1)
        subj = Subject.objects.create(stage=stage, name="Science", order=1)
        chap = Chapter.objects.create(subject=subj, name="Light", order=1)
        self.missing_topic = Topic.objects.create(chapter=chap, name="Refraction Index", order=1)

        # Users & active profiles
        self.student_c10 = User.objects.create_user(email="c10@example.com", password="Password123!")
        StudentExamProfile.objects.create(
            user=self.student_c10,
            exam=self.exam_c10,
            label="Class 10 Science",
            class_or_level="Class 10",
            selected_subjects=["Science"],
            is_active=True,
        )
        self.student_no_profile = User.objects.create_user(email="noprof@example.com", password="Password123!")

        # Verified Class 10 item
        self.c10_item = create_knowledge_item(
            title="प्रकाश संश्लेषण (Photosynthesis) क्या है?",
            content_origin=ContentOrigin.VERIFIED_OFFICIAL,
            verification_status=KBVerificationStatus.OFFICIAL_VERIFIED,
            board=self.board_cbse,
            exam=self.exam_c10,
            class_or_level="Class 10",
            subject_name="Science",
            chapter_name="Life Processes",
            topic_name="Photosynthesis",
            language="hi",
            question_text="पौधे अपना भोजन किस प्रक्रिया द्वारा बनाते हैं?",
            options_json=[{"key": "A", "text": "Respiration"}, {"key": "B", "text": "Photosynthesis"}],
            correct_answer="B",
            explanation="सूर्य के प्रकाश, क्लोरोफिल, जल और CO2 की सहायता से पौधे भोजन बनाते हैं जिसे प्रकाश संश्लेषण कहते हैं।",
            source_name="NCERT Class 10 Science",
            source_url="https://ncert.nic.in/textbook.php",
        )

        # Verified Class 12 Physics item (must NOT leak to Class 10 student!)
        self.c12_item = create_knowledge_item(
            title="Gauss Law in Electrostatics",
            content_origin=ContentOrigin.VERIFIED_PYQ,
            verification_status=KBVerificationStatus.OFFICIAL_VERIFIED,
            board=self.board_cbse,
            exam=self.exam_c12,
            class_or_level="Class 12 Science",
            subject_name="Physics",
            chapter_name="Electrostatics",
            topic_name="Gauss Law",
            language="en",
            year=2025,
            question_text="Total electric flux through a closed surface equals enclosed charge divided by epsilon zero.",
            correct_answer="q/eps0",
            explanation="Gauss law relates electric flux to enclosed charge.",
            source_name="CBSE Official PYQ",
        )

        # Verified Bihar Police item (must NOT leak to Class 10 student!)
        self.bp_item = create_knowledge_item(
            title="Bihar Capital",
            content_origin=ContentOrigin.VERIFIED_PYQ,
            verification_status=KBVerificationStatus.OFFICIAL_VERIFIED,
            exam=self.exam_bp,
            class_or_level="Competitive",
            subject_name="GK",
            language="en",
            question_text="What is the capital of Bihar?",
            correct_answer="Patna",
            source_name="CSBC Official",
        )

    def test_hybrid_search_retrieval_accuracy(self):
        out = hybrid_search("Photosynthesis प्रकाश संश्लेषण भोजन", exam_id=self.exam_c10.id, top_k=3)
        self.assertGreaterEqual(len(out["results"]), 1)
        self.assertEqual(out["results"][0]["item_id"], str(self.c10_item.id))
        self.assertGreater(out["results"][0]["keyword_score"], 0)
        self.assertGreater(out["results"][0]["vector_score"], 0)

    def test_wrong_answer_conflict_detection(self):
        ok = detect_answer_conflict("B", self.c10_item)
        self.assertFalse(ok["conflict_detected"])
        self.assertEqual(ok["status"], "match")

        bad = detect_answer_conflict("A", self.c10_item)
        self.assertTrue(bad["conflict_detected"])
        self.assertEqual(bad["status"], "conflict_detected")
        self.assertEqual(bad["official_answer"], "B")

    def test_anti_hallucination_ungrounded_query(self):
        rag = rag_answer(self.student_c10, "क्वांटम ग्रेविटी स्ट्रिंग थ्योरी डार्क एनर्जी समीकरण", language="hi")
        self.assertFalse(rag["grounded"])
        self.assertEqual(rag["verification_status"], "unverified_no_source")
        self.assertEqual(rag["citations"], [])
        self.assertIn("कोई आधिकारिक स्रोत उपलब्ध नहीं", rag["answer"])

    def test_rag_grounded_answer_has_citations_and_status(self):
        rag = rag_answer(self.student_c10, "Photosynthesis पौधे भोजन", language="hi")
        self.assertTrue(rag["grounded"])
        self.assertEqual(rag["verification_status"], KBVerificationStatus.OFFICIAL_VERIFIED)
        self.assertGreaterEqual(len(rag["citations"]), 1)
        self.assertEqual(rag["citations"][0]["source_name"], "NCERT Class 10 Science")

    def test_hard_guard_ai_generated_cannot_be_official_verified(self):
        with self.assertRaises(ValidationError):
            create_knowledge_item(
                title="Fake AI PYQ",
                content_origin=ContentOrigin.AI_GENERATED,
                verification_status=KBVerificationStatus.OFFICIAL_VERIFIED,
                exam=self.exam_c10,
                question_text="AI guessed question",
            )

    def test_access_isolation_enforced_on_backend(self):
        # Class 10 student must NOT see Class 12 Physics or Bihar Police items
        res_c12 = retrieve_for_student(self.student_c10, "Gauss Law electric flux")
        self.assertTrue(res_c12["ok"])
        self.assertEqual(res_c12["results"], [])

        res_bp = retrieve_for_student(self.student_c10, "capital of Bihar Patna")
        self.assertTrue(res_bp["ok"])
        self.assertEqual(res_bp["results"], [])

        # Student API also ignores forged exam_id overrides
        client = APIClient()
        client.force_authenticate(user=self.student_c10)
        api_res = client.post(
            "/api/v1/knowledge/retrieve/",
            {"query": "Gauss Law electric flux", "exam_id": str(self.exam_c12.id), "class_or_level": "Class 12 Science"},
            format="json",
        )
        self.assertEqual(api_res.status_code, 200)
        self.assertEqual(api_res.data["data"]["results"], [])

        # Student without active profile gets NO_ACTIVE_PROFILE error
        res_none = retrieve_for_student(self.student_no_profile, "Photosynthesis")
        self.assertFalse(res_none["ok"])
        self.assertEqual(res_none["error_code"], "NO_ACTIVE_PROFILE")

    def test_student_memory_separated_from_knowledge_db(self):
        field_names = {f.name for f in KnowledgeItem._meta.get_fields()}
        self.assertNotIn("user", field_names)
        self.assertNotIn("student", field_names)
        self.assertNotIn("owner", field_names)

    def test_versioning_and_immutable_history(self):
        updated = update_knowledge_item(
            self.c10_item,
            updates={"explanation": "अद्यतन स्पष्टीकरण: क्लोरोफिल सूर्य की ऊर्जा अवशोषित करता है।"},
            change_reason="NCERT revision note added",
        )
        self.assertEqual(updated.current_version, 2)
        versions = list(KnowledgeVersion.objects.filter(item=updated).order_by("version_number"))
        self.assertEqual(len(versions), 2)
        self.assertNotEqual(versions[0].snapshot_json["explanation"], versions[1].snapshot_json["explanation"])

        # Attempting to mutate historical snapshot must fail
        v1 = versions[0]
        v1.change_reason = "tampered"
        with self.assertRaises(ValueError):
            v1.save()

    def test_private_object_storage_guard(self):
        public_file = StoredFile.objects.create(
            owner_module="knowledge_base",
            object_key="public/leaked.pdf",
            original_name="leaked.pdf",
            content_type="application/pdf",
            is_private=False,
        )
        with self.assertRaises(ValidationError):
            create_knowledge_item(
                title="Public PDF forbidden",
                content_origin=ContentOrigin.VERIFIED_OFFICIAL,
                verification_status=KBVerificationStatus.OFFICIAL_VERIFIED,
                source_file=public_file,
                question_text="Should fail",
            )

        private_file = StoredFile.objects.create(
            owner_module="knowledge_base",
            object_key="private/ncert/c10_sci.pdf",
            original_name="c10_sci.pdf",
            content_type="application/pdf",
            is_private=True,
        )
        ok_item = create_knowledge_item(
            title="Private PDF allowed",
            content_origin=ContentOrigin.VERIFIED_OFFICIAL,
            verification_status=KBVerificationStatus.SOURCE_VERIFIED,
            source_file=private_file,
            exam=self.exam_c10,
            class_or_level="Class 10",
            subject_name="Science",
            question_text="Private source linked properly.",
        )
        self.assertTrue(ok_item.source_file.is_private)

    def test_provider_switching_preserves_knowledge_records(self):
        env = IntegrationEnvironment.objects.create(name="production")
        cat = IntegrationCategory.objects.create(slug="ai_llm", name="AI LLM APIs")
        p1 = IntegrationProvider.objects.create(category=cat, slug="provider-a", name="Provider A", adapter_implemented=False)
        p2 = IntegrationProvider.objects.create(category=cat, slug="provider-b", name="Provider B", adapter_implemented=False)
        c1 = IntegrationConfiguration.objects.create(
            name="LLM A", provider=p1, environment=env, model_name="model-a", is_primary=True, is_enabled=True
        )
        self.assertEqual(resolve_active_provider("ai_llm")["provider_slug"], "provider-a")

        # Switch primary provider via Addendum A
        c1.is_primary = False
        c1.save()
        IntegrationConfiguration.objects.create(
            name="LLM B", provider=p2, environment=env, model_name="model-b", is_primary=True, is_enabled=True
        )
        self.assertEqual(resolve_active_provider("ai_llm")["provider_slug"], "provider-b")
        # All KnowledgeItems remain intact
        self.assertEqual(KnowledgeItem.objects.count(), 3)

    def test_reembedding_migration_cutover_and_rollback(self):
        old_model = EmbeddingModelRegistry.objects.get(is_active_for_query=True)
        new_model = EmbeddingModelRegistry.objects.create(
            provider_slug="local-v2",
            model_name="bilingual-embed",
            model_version="v2",
            dimensions=128,
            is_simulated=True,
            is_active_for_write=False,
            is_active_for_query=False,
        )
        job = start_reembedding_job(new_model)
        job = run_reembedding_batch(job, batch_size=50)
        self.assertEqual(job.status, "ready_for_cutover")
        self.assertEqual(job.processed_chunks, job.total_chunks)
        # Old query model stays active until explicit cutover!
        self.assertTrue(EmbeddingModelRegistry.objects.get(pk=old_model.pk).is_active_for_query)

        cutover_embedding_model(job)
        self.assertTrue(EmbeddingModelRegistry.objects.get(pk=new_model.pk).is_active_for_query)
        self.assertEqual(KnowledgeEmbedding.objects.filter(model_registry=new_model).count(), job.total_chunks)

        # Rollback safely back to v1
        rollback_embedding_model(job)
        self.assertTrue(EmbeddingModelRegistry.objects.get(pk=old_model.pk).is_active_for_query)
        self.assertEqual(job.status, "rolled_back")

    def test_admin_overview_and_pgvector_sql(self):
        overview = get_admin_knowledge_overview()
        self.assertEqual(overview["total_knowledge_items"], 3)
        self.assertGreaterEqual(overview["missing_topics_count"], 1)
        self.assertIn("verified_official", overview["by_origin"])
        self.assertIn("verified_pyq", overview["by_origin"])

        ddl = get_pgvector_setup_sql(768)
        self.assertIn("CREATE EXTENSION IF NOT EXISTS vector;", ddl)
        self.assertIn("hnsw", ddl)
        self.assertIn("tsvector", ddl)
        self.assertIn("rrf_score", get_hybrid_search_sql_reference())
