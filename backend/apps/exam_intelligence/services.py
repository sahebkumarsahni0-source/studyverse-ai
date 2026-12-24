"""Part D Exam Intelligence, Syllabus Versioning, Source Validation & Verification Engine."""
from __future__ import annotations

import hashlib
import ipaddress
import re
from decimal import Decimal
from typing import Any
from urllib.parse import urlparse

from django.db import transaction
from django.utils import timezone

from apps.exams.models import BoardAuthority, Exam, ExamConfigVersion, SyllabusChangeRecord, Topic
from apps.personalization.models import ChapterMastery
from apps.question_bank.models import Question, SourceType, VerificationStatus
from .models import ExamIntelligenceAuditLog, SyllabusNotification, TopicPriorityScore


_INJECTION_PATTERNS = re.compile(
    r"(ignore\s+(all\s+)?previous\s+instructions|system\s+prompt|act\s+as\s+system|<\|im_start\|>)",
    re.IGNORECASE,
)


def sanitize_untrusted_text(raw: str) -> tuple[str, bool]:
    """Treat imported document text as untrusted data; flag prompt-injection attempts."""
    text = (raw or "").strip()
    flagged = bool(_INJECTION_PATTERNS.search(text))
    cleaned = _INJECTION_PATTERNS.sub("[FILTERED_UNTRUSTED_TEXT]", text)
    return cleaned, flagged


def validate_source_url(url: str, authority: BoardAuthority | None = None) -> dict[str, Any]:
    """Validate URL safety and determine whether domain matches an official board/authority."""
    raw = (url or "").strip()
    if not raw:
        return {"valid": False, "is_official": False, "reason": "Empty URL."}
    parsed = urlparse(raw)
    if parsed.scheme not in ("http", "https"):
        return {"valid": False, "is_official": False, "reason": f"Disallowed scheme: {parsed.scheme or 'none'}."}
    host = (parsed.hostname or "").lower()
    if not host or host in ("localhost", "127.0.0.1", "0.0.0.0"):
        return {"valid": False, "is_official": False, "reason": "Local/loopback hosts are blocked."}
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_private or ip.is_loopback or ip.is_link_local:
            return {"valid": False, "is_official": False, "reason": "Private IP addresses are blocked."}
    except ValueError:
        pass

    is_official = False
    matched_authority = None
    if authority and authority.official_website:
        auth_host = (urlparse(authority.official_website).hostname or "").lower().removeprefix("www.")
        if auth_host and (host == auth_host or host.endswith("." + auth_host)):
            is_official = True
            matched_authority = authority.code
    if not is_official:
        if host.endswith(".gov.in") or host.endswith(".nic.in") or host.endswith(".ac.in"):
            is_official = True

    return {
        "valid": True,
        "host": host,
        "is_official": is_official,
        "matched_authority": matched_authority,
        "reliability": "official" if is_official else "third_party_unverified",
        "reason": "Official domain verified." if is_official else "Third-party URL — NOT an official source.",
    }


def _collect_version_topics(version: ExamConfigVersion) -> dict[tuple[str, str, str], Topic]:
    mapping: dict[tuple[str, str, str], Topic] = {}
    topics = Topic.objects.filter(chapter__subject__stage__version=version).select_related(
        "chapter", "chapter__subject"
    )
    for t in topics:
        key = (
            t.chapter.subject.name.strip().lower(),
            t.chapter.name.strip().lower(),
            t.name.strip().lower(),
        )
        mapping[key] = t
    return mapping


def compare_syllabus_versions(
    from_version: ExamConfigVersion,
    to_version: ExamConfigVersion,
    *,
    actor=None,
    notify_students: bool = True,
) -> dict[str, Any]:
    """Compare two syllabus versions, preserve both, flag outdated questions (never delete!)."""
    if from_version.exam_id != to_version.exam_id:
        raise ValueError("Both syllabus versions must belong to the same exam.")

    old_map = _collect_version_topics(from_version)
    new_map = _collect_version_topics(to_version)

    old_keys = set(old_map.keys())
    new_keys = set(new_map.keys())

    added = [
        {"subject": new_map[k].chapter.subject.name, "chapter": new_map[k].chapter.name, "topic": new_map[k].name}
        for k in sorted(new_keys - old_keys)
    ]
    removed = [
        {"subject": old_map[k].chapter.subject.name, "chapter": old_map[k].chapter.name, "topic": old_map[k].name}
        for k in sorted(old_keys - new_keys)
    ]
    modified = []
    for k in sorted(old_keys & new_keys):
        o, n = old_map[k], new_map[k]
        if (o.name_hi or "") != (n.name_hi or "") or o.order != n.order:
            modified.append(
                {
                    "subject": n.chapter.subject.name,
                    "chapter": n.chapter.name,
                    "topic": n.name,
                    "change": "metadata_or_order_updated",
                }
            )

    removed_topic_ids = [old_map[k].id for k in (old_keys - new_keys)]
    outdated_count = 0
    with transaction.atomic():
        if removed_topic_ids:
            outdated_count = Question.objects.filter(topic_id__in=removed_topic_ids, is_outdated=False).update(
                is_outdated=True,
                verification_status=VerificationStatus.OUTDATED,
            )
        summary = f"Syllabus v{from_version.version_number} -> v{to_version.version_number}: +{len(added)} added, -{len(removed)} removed, ~{len(modified)} modified, {outdated_count} questions marked outdated."
        change_rec, _ = SyllabusChangeRecord.objects.update_or_create(
            from_version=from_version,
            to_version=to_version,
            defaults={
                "exam": to_version.exam,
                "added_topics_json": added,
                "removed_topics_json": removed,
                "modified_topics_json": modified,
                "outdated_questions_flagged": outdated_count,
                "summary": summary,
            },
        )
        if notify_students and (added or removed or modified):
            SyllabusNotification.objects.create(
                exam=to_version.exam,
                syllabus_version=to_version,
                title=f"Syllabus Updated: {to_version.exam.name} ({to_version.label})",
                message=summary,
                is_active=True,
            )
        ExamIntelligenceAuditLog.objects.create(
            actor=actor,
            action="compare_syllabus_versions",
            target_type="SyllabusChangeRecord",
            target_id=str(change_rec.id),
            details_json={
                "added": len(added),
                "removed": len(removed),
                "modified": len(modified),
                "outdated_flagged": outdated_count,
            },
        )
    return {
        "change_record_id": str(change_rec.id),
        "from_version": from_version.version_number,
        "to_version": to_version.version_number,
        "added_topics": added,
        "removed_topics": removed,
        "modified_topics": modified,
        "outdated_questions_flagged": outdated_count,
        "summary": summary,
    }


def _question_fingerprint(text: str) -> str:
    norm = re.sub(r"\s+", " ", re.sub(r"[^\w\s]", "", (text or "").lower())).strip()
    return hashlib.sha256(norm.encode("utf-8")).hexdigest()[:24]


def detect_and_group_duplicates(exam: Exam | None = None, *, actor=None) -> dict[str, Any]:
    """Group duplicate questions across sources, flag conflicting answers & preserve original source."""
    qs = Question.objects.all().order_by("created_at")
    if exam:
        qs = qs.filter(topic__chapter__subject__stage__version__exam=exam)

    groups: dict[str, list[Question]] = {}
    for q in qs:
        fp = _question_fingerprint(q.prompt_text)
        groups.setdefault(fp, []).append(q)

    dup_groups = 0
    flagged_questions = 0
    conflicting_groups = 0
    with transaction.atomic():
        for fp, items in groups.items():
            if len(items) < 2:
                continue
            dup_groups += 1
            distinct_answers = {str(x.correct_option_key).strip().upper() for x in items if x.correct_option_key}
            has_conflict = len(distinct_answers) > 1
            if has_conflict:
                conflicting_groups += 1
            for q in items:
                q.duplicate_group_id = fp
                q.has_conflicting_answer = has_conflict
                q.save(update_fields=["duplicate_group_id", "has_conflicting_answer", "updated_at"])
                flagged_questions += 1

        ExamIntelligenceAuditLog.objects.create(
            actor=actor,
            action="scan_duplicate_questions",
            target_type="Exam",
            target_id=str(exam.id) if exam else "all",
            details_json={
                "duplicate_groups": dup_groups,
                "flagged_questions": flagged_questions,
                "conflicting_answer_groups": conflicting_groups,
            },
        )
    return {
        "duplicate_groups": dup_groups,
        "flagged_questions": flagged_questions,
        "conflicting_answer_groups": conflicting_groups,
    }


def verify_question_status(
    question: Question,
    actor,
    target_status: str,
    *,
    official_paper_ref: str = "",
    promote_to_verified_pyq: bool = False,
) -> Question:
    """Enforce strict separation: AI-generated & unverified imported questions can NEVER be labeled Verified PYQ."""
    valid_statuses = {c[0] for c in VerificationStatus.choices}
    if target_status not in valid_statuses:
        raise ValueError(f"Invalid verification status: {target_status}")

    if promote_to_verified_pyq:
        if question.source_type == SourceType.AI_GENERATED:
            raise ValueError("AI-generated questions can NEVER be promoted to Verified Official PYQ.")
        if not official_paper_ref and not question.pyq_source_id:
            raise ValueError("Official paper reference or linked PYQSource is required to verify a PYQ.")
        question.source_type = SourceType.VERIFIED_PYQ

    if question.source_type == SourceType.VERIFIED_PYQ and target_status in (
        VerificationStatus.VERIFIED,
        VerificationStatus.PUBLISHED,
    ):
        if not question.pyq_source_id and not official_paper_ref:
            raise ValueError("Cannot verify/publish a PYQ without official source paper evidence.")

    old_status = question.verification_status
    question.verification_status = target_status
    if target_status in (VerificationStatus.VERIFIED, VerificationStatus.PUBLISHED):
        question.last_verified_at = timezone.now()
    if target_status == VerificationStatus.OUTDATED:
        question.is_outdated = True
    question.save()

    ExamIntelligenceAuditLog.objects.create(
        actor=actor,
        action="verify_question",
        target_type="Question",
        target_id=str(question.id),
        details_json={
            "old_status": old_status,
            "new_status": target_status,
            "source_type": question.source_type,
            "official_paper_ref": official_paper_ref,
        },
    )
    return question


def compute_topic_priority_score(
    exam: Exam,
    topic: Topic,
    *,
    user=None,
    official_weightage: Decimal | float | None = None,
    syllabus_version: ExamConfigVersion | None = None,
    actor=None,
) -> TopicPriorityScore:
    """Compute evidence-backed TopicPriorityScore. NEVER fabricates official_weightage when absent."""
    pyq_count = Question.objects.filter(
        topic=topic,
        source_type=SourceType.VERIFIED_PYQ,
        verification_status__in=(VerificationStatus.VERIFIED, VerificationStatus.PUBLISHED),
        is_outdated=False,
    ).count()

    has_official_w = official_weightage is not None
    w_val = Decimal(str(official_weightage)) if has_official_w else None

    # Base score derived strictly from real evidence (no fake weightage!)
    pyq_component = min(50.0, pyq_count * 10.0)
    weight_component = min(30.0, float(w_val) * 1.5) if has_official_w else 0.0
    weakness_boost = 0.0
    student_weakness_note = None
    if user is not None:
        cm = ChapterMastery.objects.filter(user=user, chapter_name__iexact=topic.chapter.name).first()
        if cm and cm.classification == "weak":
            weakness_boost = 20.0
            student_weakness_note = f"Student mastery weak ({cm.accuracy_pct}%)"

    total_score = round(min(100.0, pyq_component + weight_component + weakness_boost), 2)
    if total_score >= 65:
        tier = "high"
    elif total_score >= 30:
        tier = "medium"
    else:
        tier = "low"

    evidence = {
        "verified_pyq_count": pyq_count,
        "pyq_component": pyq_component,
        "official_weightage_provided": has_official_w,
        "official_weightage_value": str(w_val) if w_val is not None else None,
        "weightage_component": weight_component,
        "student_weakness_boost": weakness_boost,
        "student_note": student_weakness_note,
    }
    explanation = (
        f"PYQs={pyq_count} (+{pyq_component}); "
        + (f"Official weightage={w_val} (+{weight_component}); " if has_official_w else "Official weightage=NOT_AVAILABLE (+0, never fabricated); ")
        + (student_weakness_note or "No personal weakness boost applied.")
    )

    obj, _ = TopicPriorityScore.objects.update_or_create(
        exam=exam,
        topic=topic,
        defaults={
            "pyq_frequency_count": pyq_count,
            "priority_tier": tier,
            "score": Decimal(str(total_score)),
            "official_weightage": w_val,
            "weightage_is_official": has_official_w,
            "syllabus_importance": Decimal(str(round(pyq_component + weight_component, 2))),
            "evidence_json": evidence,
            "explanation": explanation,
            "syllabus_version": syllabus_version,
        },
    )
    if actor is not None:
        ExamIntelligenceAuditLog.objects.create(
            actor=actor,
            action="recompute_topic_priority",
            target_type="TopicPriorityScore",
            target_id=str(obj.id),
            details_json={"exam": exam.slug, "topic": topic.name, "score": total_score, "tier": tier},
        )
    return obj
