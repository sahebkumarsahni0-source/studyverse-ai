"""Real parsing, robots.txt checking, deduplication, AI quality checks, promotion guards & student filtering."""
from __future__ import annotations

import hashlib
import re
from datetime import date, timedelta
from urllib.robotparser import RobotFileParser

from django.db import transaction
from django.db.models import Q

from apps.ai_core.services import generate_text_response
from apps.exams.models import Topic
from apps.question_bank.models import Question, SourceType, VerificationStatus
from .models import (
    ContentStatus,
    CurrentAffairsCandidate,
    DiscoveredDocument,
    ExtractedQuestionCandidate,
    StudentExamProfile,
)

QUESTION_BLOCK_RE = re.compile(
    r"(?:^|\n)\s*(?:Q\.?\s*\d+|प्रश्न\s*\d+)[\.\):]?\s*(.+?)(?=(?:\n\s*(?:Q\.?\s*\d+|प्रश्न\s*\d+)[\.\):]?|\Z))",
    re.DOTALL | re.IGNORECASE,
)
OPTION_RE = re.compile(r"^\s*\(?([A-D])[\)\.]\s*(.+)$", re.MULTILINE)
ANSWER_RE = re.compile(r"(?:Answer|Ans|उत्तर)\s*[:\-]\s*\(?([A-D])\)?", re.IGNORECASE)
EXPLANATION_RE = re.compile(r"(?:Explanation|व्याख्या)\s*[:\-]\s*(.+)$", re.IGNORECASE | re.DOTALL)


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def compute_fingerprint(question_text: str) -> str:
    return hashlib.sha256(normalize_text(question_text).encode("utf-8")).hexdigest()


def check_robots_txt_text(robots_txt: str, target_url: str, user_agent: str = "STUDYVERSE-Bot") -> bool:
    """Real robots.txt parser — respects Disallow directives strictly."""
    rp = RobotFileParser()
    rp.parse(robots_txt.splitlines())
    return rp.can_fetch(user_agent, target_url)


def detect_document_change(document: DiscoveredDocument, raw_bytes: bytes) -> bool:
    """SHA-256 content hash check; triggers re-verification when official source changes."""
    new_hash = hashlib.sha256(raw_bytes).hexdigest()
    if document.sha256_hash and document.sha256_hash != new_hash:
        document.sha256_hash = new_hash
        document.needs_reverification = True
        document.save(update_fields=["sha256_hash", "needs_reverification", "updated_at"])
        return True
    if not document.sha256_hash:
        document.sha256_hash = new_hash
        document.save(update_fields=["sha256_hash", "updated_at"])
    return False


def extract_questions_from_text(document: DiscoveredDocument, raw_text: str) -> list[ExtractedQuestionCandidate]:
    """Extract structured Hindi & English MCQs from clean text/OCR output."""
    created: list[ExtractedQuestionCandidate] = []
    for block in QUESTION_BLOCK_RE.findall(raw_text):
        options = [{"key": k, "text": v.strip()} for k, v in OPTION_RE.findall(block)]
        ans_match = ANSWER_RE.search(block)
        exp_match = EXPLANATION_RE.search(block)
        # Stem is text before first option marker
        stem = re.split(r"\n\s*\(?[A-D][\)\.]", block, maxsplit=1)[0].strip()
        if not stem:
            continue
        fp = compute_fingerprint(stem)
        existing = ExtractedQuestionCandidate.objects.filter(fingerprint_hash=fp).first()
        lang = "hi" if any("\u0900" <= ch <= "\u097f" for ch in stem) else "en"
        cand = ExtractedQuestionCandidate.objects.create(
            document=document,
            exam=document.exam,
            fingerprint_hash=fp,
            question_text=stem,
            options_json=options,
            answer_key=ans_match.group(1).upper() if ans_match else "",
            explanation=exp_match.group(1).strip() if exp_match else "",
            language=lang,
            year=document.year,
            source_type="original_pyq" if document.content_type == "pyq" else "sample",
            copyright_status=document.copyright_status,
            is_duplicate=existing is not None,
            duplicate_of=existing,
            status=ContentStatus.EXTRACTED,
        )
        created.append(cand)
    if created:
        document.status = ContentStatus.EXTRACTED
        document.save(update_fields=["status", "updated_at"])
    return created


def run_ai_quality_checks(candidate: ExtractedQuestionCandidate) -> ExtractedQuestionCandidate:
    """Checks duplicates, missing answers, malformed options; NEVER promotes to VERIFIED automatically."""
    flags: list[str] = []
    if candidate.is_duplicate:
        flags.append("duplicate_detected")
    if not candidate.answer_key:
        flags.append("missing_answer")
    if len(candidate.options_json) < 2:
        flags.append("insufficient_options")
    if not candidate.explanation:
        flags.append("missing_explanation")
        # Route explanation draft through honest mock/configured ai_core adapter (clearly tagged)
        ai_res = generate_text_response("content_ingestion", candidate.question_text, language=candidate.language)
        candidate.explanation = ai_res["text"]

    candidate.quality_flags = flags
    candidate.status = ContentStatus.AI_CHECKED if not candidate.is_duplicate else ContentStatus.PENDING_EXPERT_REVIEW
    candidate.save(update_fields=["quality_flags", "explanation", "status", "updated_at"])
    return candidate


@transaction.atomic
def promote_to_question_bank(
    candidate: ExtractedQuestionCandidate,
    *,
    reviewer_user,
    topic: Topic,
    mark_as_verified_pyq: bool = False,
) -> Question:
    """HARD RULE: AI cannot auto-promote an estimated/AI-generated question to VERIFIED PYQ."""
    if reviewer_user is None:
        raise ValueError("Expert reviewer is required before promoting to VERIFIED.")
    if mark_as_verified_pyq and candidate.source_type != "original_pyq":
        raise ValueError("AI-generated or estimated questions can NEVER be marked as VERIFIED PYQ.")
    if "missing_answer" in (candidate.quality_flags or []) or not candidate.answer_key:
        raise ValueError("Cannot promote a question with a missing answer key.")
    if candidate.is_duplicate:
        raise ValueError("Duplicate question candidate cannot be promoted.")

    q_source = SourceType.VERIFIED_PYQ if mark_as_verified_pyq else SourceType.TEACHER_VERIFIED
    q = Question.objects.create(
        topic=topic,
        source_type=q_source,
        verification_status=VerificationStatus.PUBLISHED,
        difficulty=candidate.difficulty,
        prompt_text=candidate.question_text if candidate.language == "en" else candidate.question_text,
        prompt_text_hi=candidate.question_text if candidate.language == "hi" else "",
        options_json=candidate.options_json,
        correct_option_key=candidate.answer_key,
        explanation=candidate.explanation,
    )
    candidate.status = ContentStatus.PUBLISHED
    candidate.reviewed_by = reviewer_user
    candidate.promoted_question = q
    candidate.save(update_fields=["status", "reviewed_by", "promoted_question", "updated_at"])
    return q


def evaluate_current_affairs_freshness(
    candidate: CurrentAffairsCandidate, *, max_age_days: int = 14, today: date | None = None
) -> CurrentAffairsCandidate:
    """Prevents old news from being published as Current Affairs."""
    ref_today = today or date.today()
    candidate.is_stale = candidate.publication_date < (ref_today - timedelta(days=max_age_days))
    if candidate.is_stale and candidate.status not in (ContentStatus.ARCHIVED, ContentStatus.REJECTED):
        candidate.status = ContentStatus.ARCHIVED
    candidate.save(update_fields=["is_stale", "status", "updated_at"])
    return candidate


def filter_candidates_for_student(user):
    """Backend-enforced filtering strictly scoped to the student's ACTIVE StudentExamProfile."""
    active_profile = StudentExamProfile.objects.filter(user=user, is_active=True).select_related("exam").first()
    if not active_profile:
        return ExtractedQuestionCandidate.objects.none()
    qs = ExtractedQuestionCandidate.objects.filter(
        exam=active_profile.exam,
        status__in=(ContentStatus.VERIFIED, ContentStatus.PUBLISHED),
        is_duplicate=False,
    )
    if active_profile.selected_subjects:
        subject_q = Q()
        for subj in active_profile.selected_subjects:
            subject_q |= Q(subject_name__iexact=subj)
        qs = qs.filter(subject_q)
    return qs
