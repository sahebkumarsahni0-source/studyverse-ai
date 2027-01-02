"""Photo-Click Doubt Solver (Doubtnut-style Camera/Gallery Step-by-Step AI Teacher).

Security & Profit-Protection:
- Validates image mime/magic bytes and enforces a strict 4 MB decoded size cap.
- Enforces the same server-side AI Ticket Quota Gate (`get_user_ticket_status`).
- Uses SHA-256 scoped DB caching so duplicate question photos cost ₹0.
- Uses live Gemini Vision REST API when `GEMINI_API_KEY` (or active Gemini provider secret) is configured.
- NEVER fabricates fake answers when no Vision key is configured; returns an honest status + fallback to text solver if caption provided.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import urllib.error
import urllib.request
from typing import Any

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.ai_core.unified_engine import answer_question_unified
from apps.billing.plans_catalog import get_user_ticket_status
from apps.core.responses import api_response
from apps.personalization.services import get_or_create_profile
from .cost_saver import lookup_cached_answer, store_cached_answer
from .models import AIConversation, AIMessage

MAX_IMAGE_BYTES = 4 * 1024 * 1024  # 4 MB hard cap


def _detect_mime_from_bytes(raw: bytes) -> str | None:
    if raw.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if raw.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if raw.startswith(b"RIFF") and raw[8:12] == b"WEBP":
        return "image/webp"
    return None


def _decode_image_payload(image_base64: str) -> tuple[bytes | None, str | None, str | None]:
    raw_str = (image_base64 or "").strip()
    if not raw_str:
        return None, None, "Image is required."
    if "," in raw_str and raw_str.lower().startswith("data:image/"):
        raw_str = raw_str.split(",", 1)[1].strip()
    try:
        decoded = base64.b64decode(raw_str, validate=True)
    except Exception:
        return None, None, "Invalid base64 image payload."
    if not decoded or len(decoded) > MAX_IMAGE_BYTES:
        return None, None, "Image size must be under 4 MB."
    mime = _detect_mime_from_bytes(decoded)
    if not mime:
        return None, None, "Only JPEG, PNG, or WEBP question photos are supported."
    return decoded, mime, None


def _call_gemini_vision(
    image_b64: str,
    mime_type: str,
    *,
    question_text: str,
    language: str,
    scope_label: str,
    max_tokens: int,
) -> dict[str, Any]:
    api_key = (os.environ.get("GEMINI_API_KEY") or "").strip()
    if not api_key:
        return {"ok": False, "status": "NEEDS_GEMINI_KEY", "text": ""}

    model_name = (os.environ.get("STUDYVERSE_VISION_MODEL") or "gemini-2.0-flash").strip()
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"

    lang_instruction = (
        "Explain clearly in simple Hindi / Hinglish with numbered Step 1, Step 2, Final Answer, and 1 Exam Tip."
        if language in ("hi", "hinglish")
        else "Explain clearly in simple English with numbered Step 1, Step 2, Final Answer, and 1 Exam Tip."
    )
    prompt = (
        f"You are STUDYVERSE AI Photo Doubt Teacher for Indian students. "
        f"Student Syllabus Scope: {scope_label or 'General Indian School/Competitive Exam'}. "
        f"Read the question shown in the photo carefully. {lang_instruction} "
        f"Keep the solution accurate, concise (within ~{max_tokens} tokens), and exam-oriented."
    )
    if question_text:
        prompt += f"\nStudent extra note/question: {question_text}"

    body = {
        "contents": [
            {
                "parts": [
                    {"text": prompt},
                    {"inline_data": {"mime_type": mime_type, "data": image_b64}},
                ]
            }
        ],
        "generationConfig": {"maxOutputTokens": max(256, min(1024, max_tokens)), "temperature": 0.2},
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        candidates = payload.get("candidates") or []
        parts = (candidates[0].get("content") or {}).get("parts") or [] if candidates else []
        text = "\n".join(str(p.get("text", "")).strip() for p in parts if p.get("text")).strip()
        if text:
            return {"ok": True, "status": "LIVE_GEMINI_VISION", "model_name": model_name, "text": text}
        return {"ok": False, "status": "EMPTY_RESPONSE", "text": ""}
    except urllib.error.HTTPError as exc:
        return {"ok": False, "status": f"HTTP_{exc.code}", "text": ""}
    except Exception:
        return {"ok": False, "status": "NETWORK_UNAVAILABLE", "text": ""}


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def solve_photo_doubt_view(request):
    """Solves a photographed question step-by-step in Hindi/English/Hinglish."""
    # 1. Server-side Profit-Protected Quota Gate
    ticket_status = get_user_ticket_status(request.user)
    if ticket_status["upgrade_required"]:
        return api_response(
            success=False,
            data={"ticket_status": ticket_status},
            error={
                "code": "UPGRADE_REQUIRED",
                "message": ticket_status["upgrade_message"] or "Daily AI quota reached. Please upgrade your plan.",
            },
            status=402,
        )

    # 2. Extract image (multipart file OR base64 JSON)
    raw_bytes: bytes | None = None
    mime_type: str | None = None
    if request.FILES.get("image"):
        uploaded = request.FILES["image"]
        if uploaded.size > MAX_IMAGE_BYTES:
            return api_response(
                success=False,
                error={"code": "IMAGE_TOO_LARGE", "message": "Photo 4 MB se kam honi chahiye."},
                status=400,
            )
        raw_bytes = uploaded.read()
        mime_type = _detect_mime_from_bytes(raw_bytes)
        if not mime_type:
            return api_response(
                success=False,
                error={"code": "INVALID_IMAGE", "message": "Sirf JPEG, PNG ya WEBP photo supported hai."},
                status=400,
            )
    else:
        raw_bytes, mime_type, err = _decode_image_payload(str(request.data.get("image_base64") or ""))
        if err:
            return api_response(success=False, error={"code": "INVALID_IMAGE", "message": err}, status=400)

    question_text = (request.data.get("question_text") or "").strip()[:600]
    language = (request.data.get("language") or "hi").strip().lower()
    if language not in ("hi", "en", "hinglish"):
        language = "hi"
    subject = (request.data.get("subject") or "").strip()[:80]

    # 3. Syllabus scope binding
    scope_parts = []
    try:
        prof = get_or_create_profile(request.user)
        if prof.selected_state:
            scope_parts.append(f"State={prof.selected_state}")
        if prof.selected_exam:
            scope_parts.append(f"Exam/Board={prof.selected_exam}")
        if prof.class_or_board:
            scope_parts.append(f"Class/Level={prof.class_or_board}")
    except Exception:
        pass
    if subject:
        scope_parts.append(f"Subject={subject}")
    scope_label = " | ".join(scope_parts)

    # 4. SHA-256 Scoped DB Cache check (₹0 repeat photo solve)
    img_hash = hashlib.sha256(raw_bytes or b"").hexdigest()
    cache_key_prompt = f"PHOTO_DOUBT::{img_hash}::{question_text}"
    conv = AIConversation.objects.create(
        owner=request.user,
        title=(question_text or "Photo Doubt Scan")[:80],
        level="beginner",
        language=language,
    )
    AIMessage.objects.create(
        conversation=conv,
        role="user",
        content=f"[Photo Doubt] {question_text}" if question_text else "[Photo Doubt Uploaded]",
    )

    cached = lookup_cached_answer(scope_label, language, cache_key_prompt)
    if cached:
        msg = AIMessage.objects.create(
            conversation=conv,
            role="assistant",
            content=cached.answer_text,
            is_simulated=False,
            model_name="photo-db-cache",
        )
        return api_response(
            {
                "conversation_id": str(conv.id),
                "message_id": str(msg.id),
                "reply": msg.content,
                "served_from_cache": True,
                "vision_status": "DB_CACHE_HIT",
                "image_hash": img_hash[:16],
                "can_save_offline": True,
            }
        )

    # 5. Live Gemini Vision call (if GEMINI_API_KEY configured)
    max_tokens = int(ticket_status.get("max_output_tokens") or 420)
    clean_b64 = base64.b64encode(raw_bytes or b"").decode("ascii")
    vision_res = _call_gemini_vision(
        clean_b64,
        mime_type or "image/jpeg",
        question_text=question_text,
        language=language,
        scope_label=scope_label,
        max_tokens=max_tokens,
    )

    if vision_res["ok"]:
        reply_text = vision_res["text"]
        model_used = vision_res.get("model_name", "gemini-2.0-flash")
        store_cached_answer(scope_label, language, cache_key_prompt, reply_text, model_name=model_used)
        msg = AIMessage.objects.create(
            conversation=conv,
            role="assistant",
            content=reply_text,
            is_simulated=False,
            model_name=model_used,
        )
        return api_response(
            {
                "conversation_id": str(conv.id),
                "message_id": str(msg.id),
                "reply": reply_text,
                "served_from_cache": False,
                "vision_status": vision_res["status"],
                "image_hash": img_hash[:16],
                "can_save_offline": True,
            }
        )

    # 6. Honest Fallback when Vision API key is not yet configured
    if question_text:
        unified = answer_question_unified(
            request.user,
            f"[Photo Doubt Caption | {scope_label}] {question_text}",
            language=language,
            level="beginner",
            allow_live_search=False,
            use_rag=True,
        )
        reply_text = unified["answer"]
        model_used = unified.get("model_name", "text-fallback")
    else:
        reply_text = (
            "Photo receive ho gayi hai, lekin live Vision AI abhi Admin API Manager me GEMINI_API_KEY set hone ka intezar kar raha hai. "
            "Tab tak aap sawaal ki 1 line caption me likh kar bhejein to AI Teacher turant hal de dega."
        )
        model_used = "vision-not-configured"

    msg = AIMessage.objects.create(
        conversation=conv,
        role="assistant",
        content=reply_text,
        is_simulated=True,
        model_name=model_used,
    )
    return api_response(
        {
            "conversation_id": str(conv.id),
            "message_id": str(msg.id),
            "reply": reply_text,
            "served_from_cache": False,
            "vision_status": vision_res["status"],
            "image_hash": img_hash[:16],
            "can_save_offline": True,
        }
    )
