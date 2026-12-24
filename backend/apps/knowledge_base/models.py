"""Centralized AI Knowledge & Learning Database Models (RAG + pgvector-ready).

Strictly enforces:
- Separation of structured Knowledge DB from student personal learning memory (ZERO user PII FKs on KB items/chunks/embeddings).
- Strict separation of verified official/PYQ content from AI-generated content.
- Hard guard preventing AI-generated content from ever being marked `official_verified`.
- Immutable version snapshots & source history on every content edit.
- Private object storage reference (`core.StoredFile` with `is_private=True`).
- Dual-model embedding registry & safe zero-downtime re-embedding migration.
"""
from __future__ import annotations

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from apps.core.models import StoredFile, TimeStampedUUIDModel
from apps.exams.models import BoardAuthority, Chapter, Exam, Subject, Topic
from apps.integrations.models import IntegrationConfiguration
from apps.question_bank.models import ContentLicense, Question


class ContentOrigin(models.TextChoices):
    VERIFIED_OFFICIAL = "verified_official", "Verified Official Material"
    VERIFIED_PYQ = "verified_pyq", "Verified Previous Year Question"
    TEACHER_VERIFIED = "teacher_verified", "Teacher Verified Content"
    AI_GENERATED = "ai_generated", "AI Generated (Unverified Practice)"


class KBVerificationStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    PENDING_REVIEW = "pending_review", "Pending Review"
    SOURCE_VERIFIED = "source_verified", "Source Verified"
    OFFICIAL_VERIFIED = "official_verified", "Official Verified"
    REJECTED = "rejected", "Rejected"
    ARCHIVED = "archived", "Archived"


class KnowledgeItemType(models.TextChoices):
    QUESTION_ANSWER = "question_answer", "Question & Answer"
    CONCEPT_EXPLANATION = "concept_explanation", "Concept Explanation"
    SYLLABUS = "syllabus", "Official Syllabus"
    ANSWER_KEY = "answer_key", "Official Answer Key"
    MARKING_SCHEME = "marking_scheme", "Marking Scheme"
    CURRENT_AFFAIRS = "current_affairs", "Current Affairs"
    DOCUMENT_EXTRACT = "document_extract", "Document Extract"


class EmbeddingModelRegistry(TimeStampedUUIDModel):
    """Tracks embedding provider/model versions for safe provider switching & re-embedding."""
    integration = models.ForeignKey(
        IntegrationConfiguration,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="embedding_models",
    )
    provider_slug = models.CharField(max_length=64, db_index=True)
    model_name = models.CharField(max_length=128)
    model_version = models.CharField(max_length=32, default="v1")
    dimensions = models.PositiveSmallIntegerField(default=64)
    is_simulated = models.BooleanField(default=True)  # Honest flag when local mock adapter used
    is_active_for_write = models.BooleanField(default=False, db_index=True)
    is_active_for_query = models.BooleanField(default=False, db_index=True)
    notes = models.TextField(blank=True)

    class Meta:
        unique_together = ("provider_slug", "model_name", "model_version")

    def __str__(self) -> str:
        return f"{self.provider_slug}:{self.model_name}@{self.model_version} ({self.dimensions}d)"


class KnowledgeItem(TimeStampedUUIDModel):
    """Canonical structured Knowledge Base entry — ZERO student PII fields."""
    item_type = models.CharField(max_length=32, choices=KnowledgeItemType.choices, default=KnowledgeItemType.QUESTION_ANSWER)
    content_origin = models.CharField(max_length=24, choices=ContentOrigin.choices, db_index=True)
    verification_status = models.CharField(
        max_length=24, choices=KBVerificationStatus.choices, default=KBVerificationStatus.DRAFT, db_index=True
    )

    # Full Indian curriculum & exam taxonomy mapping
    board = models.ForeignKey(BoardAuthority, null=True, blank=True, on_delete=models.PROTECT, related_name="knowledge_items")
    exam = models.ForeignKey(Exam, null=True, blank=True, on_delete=models.PROTECT, related_name="knowledge_items")
    class_or_level = models.CharField(max_length=64, blank=True, db_index=True)  # e.g., "Class 9", "Class 10", "Class 12 Science"
    subject = models.ForeignKey(Subject, null=True, blank=True, on_delete=models.PROTECT, related_name="knowledge_items")
    subject_name = models.CharField(max_length=128, blank=True, db_index=True)
    chapter = models.ForeignKey(Chapter, null=True, blank=True, on_delete=models.PROTECT, related_name="knowledge_items")
    chapter_name = models.CharField(max_length=160, blank=True)
    topic = models.ForeignKey(Topic, null=True, blank=True, on_delete=models.PROTECT, related_name="knowledge_items")
    topic_name = models.CharField(max_length=160, blank=True)
    language = models.CharField(max_length=16, default="hi", db_index=True)  # hi, en, hi-en
    year = models.PositiveSmallIntegerField(null=True, blank=True, db_index=True)
    shift_label = models.CharField(max_length=64, blank=True)

    # Structured content
    title = models.CharField(max_length=255)
    question_text = models.TextField(blank=True)
    options_json = models.JSONField(default=list, blank=True)
    correct_answer = models.TextField(blank=True)
    explanation = models.TextField(blank=True)
    search_keywords = models.TextField(blank=True)

    # Source provenance & private object storage
    source_name = models.CharField(max_length=160, blank=True)
    source_url = models.URLField(max_length=1024, blank=True)
    source_page_ref = models.CharField(max_length=64, blank=True)
    source_sha256 = models.CharField(max_length=64, blank=True, db_index=True)
    source_file = models.ForeignKey(
        StoredFile,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="knowledge_items",
    )
    license = models.ForeignKey(ContentLicense, null=True, blank=True, on_delete=models.PROTECT)
    linked_question = models.OneToOneField(
        Question,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="knowledge_item",
    )

    # Versioning & indexing status
    current_version = models.PositiveIntegerField(default=1)
    embedding_status = models.CharField(
        max_length=24,
        choices=[("pending", "Pending"), ("indexed", "Indexed"), ("failed", "Failed")],
        default="pending",
        db_index=True,
    )
    is_active = models.BooleanField(default=True, db_index=True)

    def clean(self) -> None:
        # HARD GUARD: AI-generated content can NEVER be marked official_verified
        if self.content_origin == ContentOrigin.AI_GENERATED and self.verification_status in (
            KBVerificationStatus.OFFICIAL_VERIFIED,
            KBVerificationStatus.SOURCE_VERIFIED,
        ):
            raise ValidationError(
                "AI-generated content can never be promoted to SOURCE_VERIFIED or OFFICIAL_VERIFIED."
            )
        # Private storage guard: original PDFs/documents must always remain private
        if self.source_file_id and not self.source_file.is_private:
            raise ValidationError(
                "Original source documents linked to KnowledgeItem must be stored with is_private=True."
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"[{self.content_origin}/{self.verification_status}] {self.title[:60]}"


class KnowledgeVersion(TimeStampedUUIDModel):
    """Immutable version snapshot & source history for every KnowledgeItem update."""
    item = models.ForeignKey(KnowledgeItem, on_delete=models.CASCADE, related_name="versions")
    version_number = models.PositiveIntegerField()
    snapshot_json = models.JSONField(default=dict)
    source_url = models.URLField(max_length=1024, blank=True)
    source_sha256 = models.CharField(max_length=64, blank=True)
    change_reason = models.CharField(max_length=255, blank=True)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)

    class Meta:
        unique_together = ("item", "version_number")
        ordering = ["-version_number"]

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValueError("KnowledgeVersion history records are immutable.")
        super().save(*args, **kwargs)


class KnowledgeChunk(TimeStampedUUIDModel):
    """Searchable chunk of a KnowledgeItem (hybrid keyword + pgvector semantic search target)."""
    item = models.ForeignKey(KnowledgeItem, on_delete=models.CASCADE, related_name="chunks")
    chunk_index = models.PositiveIntegerField(default=0)
    chunk_text = models.TextField()
    search_keywords = models.TextField(blank=True)
    token_count = models.PositiveIntegerField(default=0)
    content_hash = models.CharField(max_length=64, db_index=True)

    class Meta:
        unique_together = ("item", "chunk_index")
        ordering = ["chunk_index"]


class KnowledgeEmbedding(TimeStampedUUIDModel):
    """Versioned embedding vector linked to a specific EmbeddingModelRegistry entry.

    Dual-index safe: multiple embedding versions can coexist during re-embedding migration.
    On PostgreSQL with pgvector, `pgvector_sql.py` adds the native `vector(N)` HNSW column.
    """
    chunk = models.ForeignKey(KnowledgeChunk, on_delete=models.CASCADE, related_name="embeddings")
    model_registry = models.ForeignKey(
        EmbeddingModelRegistry, on_delete=models.PROTECT, related_name="embeddings"
    )
    embedding_vector = models.JSONField(default=list)
    norm_l2 = models.FloatField(default=1.0)
    is_simulated = models.BooleanField(default=True)

    class Meta:
        unique_together = ("chunk", "model_registry")


class EmbeddingMigrationJob(TimeStampedUUIDModel):
    """Tracks safe re-embedding and atomic cutover between embedding models."""
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("running", "Running"),
        ("ready_for_cutover", "Ready for Cutover"),
        ("completed", "Completed"),
        ("rolled_back", "Rolled Back"),
        ("failed", "Failed"),
    ]
    source_model = models.ForeignKey(
        EmbeddingModelRegistry,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="migrations_from",
    )
    target_model = models.ForeignKey(
        EmbeddingModelRegistry,
        on_delete=models.PROTECT,
        related_name="migrations_to",
    )
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="pending", db_index=True)
    total_chunks = models.PositiveIntegerField(default=0)
    processed_chunks = models.PositiveIntegerField(default=0)
    failed_chunks = models.PositiveIntegerField(default=0)
    started_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    error_log = models.TextField(blank=True)


class RetrievalAuditLog(TimeStampedUUIDModel):
    """Privacy-safe operational log for RAG retrieval accuracy & grounding checks (no full student chats)."""
    query_hash = models.CharField(max_length=64, db_index=True)
    exam = models.ForeignKey(Exam, null=True, blank=True, on_delete=models.SET_NULL)
    class_or_level = models.CharField(max_length=64, blank=True)
    hit_count = models.PositiveIntegerField(default=0)
    top_score = models.FloatField(default=0.0)
    was_grounded = models.BooleanField(default=False)
    verification_outcome = models.CharField(max_length=32, default="unverified_no_source")
    embedding_model_used = models.CharField(max_length=160, blank=True)
    llm_provider_used = models.CharField(max_length=160, blank=True)
