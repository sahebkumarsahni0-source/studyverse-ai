"""PDF Validation, Page-wise Extraction, OCR Status Check, Question Publishing & Resume Service."""
from __future__ import annotations

import hashlib
from typing import Any

from django.db import transaction

import re
from apps.integrations.models import IntegrationConfiguration
from apps.knowledge_base.models import ContentOrigin, KBVerificationStatus
from apps.knowledge_base.services import create_knowledge_item
from .models import PDFDocument, PDFExtractedQuestion, PDFPageResult, PDFStudyProgress

MAX_PDF_BYTES = 50 * 1024 * 1024  # 50 MB



def parse_mcqs_from_text(raw_text: str) -> list[dict[str, Any]]:
    """Lightweight bilingual HI/EN MCQ parser for PDF pages."""
    blocks = re.split(r"(?:^|\n)(?=Q\d+[\.\)]|\d+[\.\)]\s+)", (raw_text or "").strip())
    results: list[dict[str, Any]] = []
    for block in blocks:
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if not lines:
            continue
        stem = re.sub(r"^(?:Q\d+|\d+)[\.\)]\s*", "", lines[0]).strip()
        if not stem:
            continue
        options = []
        ans_key = ""
        expl = ""
        for ln in lines[1:]:
            opt_m = re.match(r"^([A-D])[\.\)]\s*(.+)$", ln, flags=re.IGNORECASE)
            ans_m = re.match(r"^(?:Answer|Ans|उत्तर)\s*[:\-]\s*([A-D])", ln, flags=re.IGNORECASE)
            exp_m = re.match(r"^(?:Explanation|व्याख्या)\s*[:\-]\s*(.+)$", ln, flags=re.IGNORECASE)
            if opt_m:
                options.append({"key": opt_m.group(1).upper(), "text": opt_m.group(2).strip()})
            elif ans_m:
                ans_key = ans_m.group(1).upper()
            elif exp_m:
                expl = exp_m.group(1).strip()
        if options or ans_key:
            results.append({
                "question_text": stem,
                "options_json": options,
                "answer_key": ans_key,
                "explanation": expl,
            })
    return results

def validate_pdf_bytes(raw_bytes: bytes, *, max_bytes: int = MAX_PDF_BYTES) -> dict[str, Any]:
    if not raw_bytes:
        return {"valid": False, "error": "Empty file."}
    if len(raw_bytes) > max_bytes:
        return {"valid": False, "error": f"PDF exceeds max size ({max_bytes} bytes)."}
    if not raw_bytes.startswith(b"%PDF-"):
        return {"valid": False, "error": "Invalid PDF magic header (file must start with %PDF-)."}
    return {
        "valid": True,
        "size_bytes": len(raw_bytes),
        "sha256": hashlib.sha256(raw_bytes).hexdigest(),
    }


def resolve_ocr_provider_status() -> dict[str, Any]:
    cfg = (
        IntegrationConfiguration.objects.select_related("provider", "provider__category")
        .filter(provider__category__slug="ocr_document", is_enabled=True, is_quarantined=False)
        .order_by("-is_primary", "priority")
        .first()
    )
    if not cfg:
        return {"configured": False, "status": "NOT_CONFIGURED"}
    if not cfg.provider.adapter_implemented or not cfg.secrets.filter(is_active=True).exists():
        return {"configured": False, "status": "ADAPTER_NOT_IMPLEMENTED"}
    return {"configured": True, "status": "READY", "provider": cfg.provider.slug}


@transaction.atomic
def process_pdf_pages(document: PDFDocument, pages_payload: list[dict[str, Any]]) -> dict[str, Any]:
    """Processes EVERY page explicitly — zero silent skips; reports failed/OCR-needed pages."""
    ocr_info = resolve_ocr_provider_status()
    seen_hashes: set[str] = set(
        PDFExtractedQuestion.objects.filter(document=document).values_list("fingerprint_hash", flat=True)
    )

    document.total_pages = len(pages_payload)
    processed = 0
    failed = 0
    extracted_q_count = 0

    for entry in pages_payload:
        page_num = int(entry["page_number"])
        text = (entry.get("text") or "").strip()
        is_scanned = bool(entry.get("is_scanned", False))
        forced_error = entry.get("error")

        if forced_error:
            PDFPageResult.objects.update_or_create(
                document=document,
                page_number=page_num,
                defaults={"status": "failed", "extracted_text": "", "error_message": str(forced_error)},
            )
            failed += 1
            continue

        if is_scanned and not text:
            PDFPageResult.objects.update_or_create(
                document=document,
                page_number=page_num,
                defaults={
                    "status": "ocr_needed",
                    "extracted_text": "",
                    "ocr_provider_status": ocr_info["status"],
                    "error_message": "OCR provider is not configured in Admin API Manager."
                    if not ocr_info["configured"]
                    else "Queued for OCR provider processing.",
                },
            )
            failed += 1
            continue

        if not text:
            PDFPageResult.objects.update_or_create(
                document=document,
                page_number=page_num,
                defaults={"status": "empty", "extracted_text": "", "error_message": ""},
            )
            processed += 1
            continue

        PDFPageResult.objects.update_or_create(
            document=document,
            page_number=page_num,
            defaults={"status": "extracted", "extracted_text": text, "error_message": ""},
        )
        parsed_qs = parse_mcqs_from_text(text)
        for q_idx, pq in enumerate(parsed_qs, start=1):
            fp = hashlib.sha256(pq["question_text"].strip().lower().encode("utf-8")).hexdigest()
            is_dup = fp in seen_hashes
            seen_hashes.add(fp)
            flags = []
            if not pq.get("answer_key"):
                flags.append("missing_answer")
            if len(pq.get("options_json", [])) < 2:
                flags.append("insufficient_options")
            PDFExtractedQuestion.objects.create(
                document=document,
                page_number=page_num,
                question_index=q_idx,
                fingerprint_hash=fp,
                question_text=pq["question_text"],
                options_json=pq.get("options_json", []),
                answer_key=pq.get("answer_key", ""),
                explanation=pq.get("explanation", ""),
                is_duplicate=is_dup,
                quality_flags=flags,
            )
            extracted_q_count += 1
        processed += 1

    document.processed_pages = processed
    document.failed_pages = failed
    document.status = "partial_failure" if failed > 0 else "preview_ready"
    document.save(update_fields=["total_pages", "processed_pages", "failed_pages", "status", "updated_at"])

    return {
        "document_id": str(document.id),
        "total_pages": document.total_pages,
        "processed_pages": processed,
        "failed_pages": failed,
        "extracted_questions": extracted_q_count,
        "status": document.status,
        "ocr_status": ocr_info["status"],
    }


@transaction.atomic
@transaction.atomic
def approve_and_publish_pdf_question(
    pq: PDFExtractedQuestion,
    *,
    actor,
    content_origin: str = ContentOrigin.TEACHER_VERIFIED,
    verification_status: str = KBVerificationStatus.SOURCE_VERIFIED,
) -> PDFExtractedQuestion:
    if pq.review_status not in {"pending_preview", "edited", "approved"}:
        raise ValueError("Only pending or reviewed PDF questions can be published.")
    if pq.is_duplicate:
        raise ValueError("Duplicate PDF questions cannot be published.")
    if not pq.question_text.strip():
        raise ValueError("Question text is empty.")
    if content_origin not in ContentOrigin.values:
        raise ValueError("Invalid knowledge content origin.")
    if verification_status not in KBVerificationStatus.values:
        raise ValueError("Invalid knowledge verification status.")
    option_keys = {str(o.get("key", "")).strip().upper() for o in (pq.options_json or []) if isinstance(o, dict)}
    if option_keys and pq.answer_key and pq.answer_key.strip().upper() not in option_keys:
        raise ValueError("Answer key does not match any extracted option.")
    if pq.published_item_id:
        raise ValueError("This PDF question has already been published.")
    doc = pq.document
    item = create_knowledge_item(
        actor=actor,
        title=f"{doc.title} (P.{pq.page_number} Q.{pq.question_index})",
        content_origin=content_origin,
        verification_status=verification_status,
        exam=doc.exam,
        class_or_level=doc.class_or_level,
        subject=doc.subject,
        subject_name=doc.subject_name,
        chapter=doc.chapter,
        chapter_name=doc.chapter_name,
        topic=doc.topic,
        topic_name=doc.topic_name,
        language=doc.language,
        question_text=pq.question_text,
        options_json=pq.options_json,
        correct_answer=pq.answer_key,
        explanation=pq.explanation,
        source_name=doc.title,
        source_page_ref=f"page-{pq.page_number}",
        source_file=doc.source_file,
    )
    pq.published_item = item
    pq.review_status = "published"
    pq.save(update_fields=["published_item", "review_status", "updated_at"])
    return pq


def get_next_pdf_question_for_student(user, document: PDFDocument) -> dict[str, Any]:
    progress, _ = PDFStudyProgress.objects.get_or_create(user=user, document=document)
    next_q = (
        document.extracted_questions.filter(is_duplicate=False)
        .exclude(review_status="rejected")
        .filter(
            page_number__gte=progress.last_page_number,
        )
        .order_by("page_number", "question_index")
    )
    candidate = None
    for q in next_q:
        if q.page_number > progress.last_page_number or q.question_index > progress.last_question_index:
            candidate = q
            break
    if not candidate:
        return {"done": True, "progress": {"last_page": progress.last_page_number, "last_q": progress.last_question_index}}
    return {
        "done": False,
        "page_number": candidate.page_number,
        "question_index": candidate.question_index,
        "question_text": candidate.question_text,
        "options": candidate.options_json,
        "resume_from": {"last_page": progress.last_page_number, "last_q": progress.last_question_index},
    }
