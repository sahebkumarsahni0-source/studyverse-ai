"""3-in-1 AI Cost-Saver Engine for STUDYVERSE AI.

1. Chitchat & Off-Syllabus Pre-Filter (₹0 API cost for greetings / non-study spam)
2. Smart Scoped DB Answer Cache (₹0 API cost for repeat questions within same Exam/Class/Language)
3. Last-4-Message History Trimming (cuts input tokens 4x-5x on long chats)
"""
from __future__ import annotations

import hashlib
import re
from decimal import Decimal

from django.db.models import F

from .models import AIConversation, CachedAIAnswer

GREETING_WORDS = {
    "hi", "hii", "hiii", "hello", "helo", "hey", "namaste", "namaskar",
    "good morning", "good afternoon", "good evening", "good night",
    "ok", "okay", "thanks", "thank you", "thx", "bye", "hlo", "pranam",
}

OFF_SYLLABUS_PATTERNS = [
    r"\b(joke|jokes|chutkula|shayari|love story|girlfriend|boyfriend|movie download|song lyrics|pubg|free fire)\b",
]


def normalize_question(text: str) -> str:
    cleaned = (text or "").lower().replace("'", "").replace("’", "")
    cleaned = re.sub(r"[^\w\s\u0900-\u097F]", " ", cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


def check_zero_cost_prefilter(prompt: str, language: str = "hi", scope_label: str = "") -> str | None:
    """Return an instant ₹0 reply for pure greetings or off-syllabus spam; None if it is a real study question."""
    norm = normalize_question(prompt)
    if not norm:
        return None
    if norm in GREETING_WORDS or len(norm) <= 2:
        scope_hint = f" ({scope_label})" if scope_label else ""
        if language == "en":
            return f"Hello! I am your StudyVerse AI Teacher{scope_hint}. Ask any syllabus doubt, formula, or practice question and let's start studying!"
        return f"Namaste! Main aapka StudyVerse AI Teacher hoon{scope_hint}. Apna koi bhi subject doubt, formula, ya exam question puchiye — chaliye padhai shuru karte hain!"

    for pat in OFF_SYLLABUS_PATTERNS:
        if re.search(pat, norm):
            if language == "en":
                return "I am focused strictly on your exam syllabus and studies. Please ask a topic, formula, or question from your selected subjects!"
            return "Main sirf aapke exam syllabus aur padhai me madad karta hoon. Kripya apne subject ka koi doubt, chapter ya VVI question puchiye!"
    return None


def build_cache_key(scope_label: str, language: str, prompt: str) -> str:
    norm = normalize_question(prompt)
    raw = f"{scope_label.lower().strip()}|{(language or 'hi').lower().strip()}|{norm}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def lookup_cached_answer(scope_label: str, language: str, prompt: str) -> CachedAIAnswer | None:
    norm = normalize_question(prompt)
    if len(norm) < 6:
        return None
    key = build_cache_key(scope_label, language, prompt)
    entry = CachedAIAnswer.objects.filter(cache_key=key).first()
    if entry:
        CachedAIAnswer.objects.filter(pk=entry.pk).update(
            hit_count=F("hit_count") + 1,
            estimated_saved_inr=F("estimated_saved_inr") + Decimal("0.15"),
        )
        entry.refresh_from_db()
    return entry


def store_cached_answer(scope_label: str, language: str, prompt: str, answer_text: str, model_name: str = "") -> None:
    norm = normalize_question(prompt)
    if len(norm) < 6 or not answer_text or len(answer_text.strip()) < 25:
        return
    key = build_cache_key(scope_label, language, prompt)
    CachedAIAnswer.objects.update_or_create(
        cache_key=key,
        defaults={
            "scope_label": scope_label[:180],
            "language": (language or "hi")[:16],
            "normalized_question": norm[:1000],
            "answer_text": answer_text.strip(),
            "model_name": (model_name or "cached-ai")[:128],
        },
    )


def get_trimmed_history_context(conv: AIConversation, max_messages: int = 4) -> str:
    """Return ONLY the last N messages (excluding the brand-new user turn) to prevent token bloat."""
    recent = list(conv.messages.order_by("-created_at").values("role", "content")[1 : max_messages + 1])
    if not recent:
        return ""
    recent.reverse()
    lines = [f"{m['role'].upper()}: {str(m['content'])[:240]}" for m in recent]
    return "\n[Recent Context (Last 4 Turns Only)]:\n" + "\n".join(lines)
