"""Compact, versioned Built-in Knowledge Pack for STUDYVERSE AI.

Design goal:
- Keeps the LLM immediately helpful on foundational academic concepts, core formulas,
  grammar rules, and teaching instructions WITHOUT stuffing millions of questions into the model.
- Managed separately from the external Cloud Knowledge Library (apps.knowledge_base).
"""
from __future__ import annotations

from typing import Any

BUILTIN_PACK_VERSION = "1.0.0"

TEACHING_INSTRUCTIONS: dict[str, str] = {
    "hi": (
        "Aap ek friendly aur accurate Indian exam teacher hain. "
        "Hamesha step-by-step aur asaan Hindi/Hinglish mein samjhao. "
        "Agar fact verified source se na ho to saaf batao ki yeh AI reasoning/anuman hai."
    ),
    "en": (
        "You are a clear, supportive Indian exam teacher. "
        "Always explain step-by-step in simple English. "
        "Clearly distinguish verified sources from AI reasoning or estimates."
    ),
}

BUILTIN_ENTRIES: list[dict[str, Any]] = [
    {
        "id": "math-si",
        "subject": "Mathematics",
        "topic": "Simple Interest",
        "keywords": ["simple interest", "sadharan byaj", "si formula", "si =", "byaj"],
        "answer_en": "Simple Interest: SI = (P × R × T) / 100, where P = Principal, R = Annual Rate (%), T = Time (years). Total Amount A = P + SI.",
        "answer_hi": "साधारण ब्याज (SI) = (मूलधन × दर × समय) / 100, और कुल राशि (A) = मूलधन + साधारण ब्याज।",
    },
    {
        "id": "math-ci",
        "subject": "Mathematics",
        "topic": "Compound Interest",
        "keywords": ["compound interest", "chakravriddhi byaj", "ci formula"],
        "answer_en": "Compound Interest: A = P(1 + R/100)^T and CI = A − P (compounded annually).",
        "answer_hi": "चक्रवृद्धि ब्याज (CI): A = P(1 + R/100)^T और CI = A − P (वार्षिक संयोजन)।",
    },
    {
        "id": "math-quad",
        "subject": "Mathematics",
        "topic": "Quadratic Equation",
        "keywords": ["quadratic", "dwighat", "discriminant", "roots"],
        "answer_en": "For ax² + bx + c = 0, roots are x = (−b ± √(b² − 4ac)) / (2a). Discriminant D = b² − 4ac determines real/equal/complex roots.",
        "answer_hi": "द्विघात समीकरण ax² + bx + c = 0 के मूल: x = (−b ± √(b² − 4ac)) / (2a)। विविक्तकर D = b² − 4ac मूलों की प्रकृति बताता है।",
    },
    {
        "id": "sci-newton2",
        "subject": "Physics",
        "topic": "Newton's Second Law",
        "keywords": ["newton", "second law", "f = ma", "force formula", "bal ka niyam"],
        "answer_en": "Newton's Second Law: Rate of change of momentum is directly proportional to applied force. F = m × a (SI unit: Newton, N).",
        "answer_hi": "न्यूटन का द्वितीय नियम: संवेग परिवर्तन की दर लगाए गए बल के समानुपाती होती है। सूत्र: F = m × a (मात्रक: न्यूटन)।",
    },
    {
        "id": "sci-ohm",
        "subject": "Physics",
        "topic": "Ohm's Law",
        "keywords": ["ohm", "v = ir", "resistance", "pratirodh"],
        "answer_en": "Ohm's Law: At constant temperature, V = I × R, where V = Voltage (Volt), I = Current (Ampere), R = Resistance (Ohm, Ω).",
        "answer_hi": "ओम का नियम: स्थिर ताप पर V = I × R (V = विभवांतर, I = धारा, R = प्रतिरोध)।",
    },
    {
        "id": "sci-photo",
        "subject": "Biology",
        "topic": "Photosynthesis",
        "keywords": ["photosynthesis", "prakash sanshleshan", "chlorophyll"],
        "answer_en": "Photosynthesis: 6CO₂ + 6H₂O + Sunlight (chlorophyll) → C₆H₁₂O₆ + 6O₂. Plants convert light energy into chemical energy.",
        "answer_hi": "प्रकाश संश्लेषण: 6CO₂ + 6H₂O + सूर्य का प्रकाश (क्लोरोफिल) → C₆H₁₂O₆ + 6O₂।",
    },
    {
        "id": "gk-art14",
        "subject": "Polity",
        "topic": "Article 14",
        "keywords": ["article 14", "anuchchhed 14", "right to equality", "samanta ka adhikar"],
        "answer_en": "Article 14 of the Indian Constitution guarantees Equality before the Law and Equal Protection of the Laws within India.",
        "answer_hi": "भारतीय संविधान का अनुच्छेद 14 कानून के समक्ष समानता और कानूनों के समान संरक्षण की गारंटी देता है।",
    },
    {
        "id": "gk-art32",
        "subject": "Polity",
        "topic": "Article 32",
        "keywords": ["article 32", "anuchchhed 32", "constitutional remedies", "heart and soul"],
        "answer_en": "Article 32 provides the Right to Constitutional Remedies (5 writs). Dr. B. R. Ambedkar called it the 'Heart and Soul' of the Constitution.",
        "answer_hi": "अनुच्छेद 32 संवैधानिक उपचारों का अधिकार देता है। डॉ. बी. आर. अम्बेडकर ने इसे संविधान की 'आत्मा और हृदय' कहा।",
    },
    {
        "id": "eng-tense",
        "subject": "English Grammar",
        "topic": "Subject-Verb Agreement",
        "keywords": ["subject verb", "grammar rule", "singular verb", "plural verb"],
        "answer_en": "Core Grammar Rule: Singular subjects take singular verbs (He plays), while plural subjects take plural verbs (They play).",
        "answer_hi": "मुख्य व्याकरण नियम: एकवचन कर्ता के साथ एकवचन क्रिया (He plays) और बहुवचन कर्ता के साथ बहुवचन क्रिया (They play) लगती है।",
    },
]


def get_builtin_pack_meta() -> dict[str, Any]:
    return {
        "version": BUILTIN_PACK_VERSION,
        "entry_count": len(BUILTIN_ENTRIES),
        "subjects": sorted({e["subject"] for e in BUILTIN_ENTRIES}),
        "storage_mode": "embedded_versioned_pack",
    }


def lookup_builtin_knowledge(query: str, language: str = "hi") -> dict[str, Any] | None:
    """Lightweight keyword match against the embedded pack."""
    q = (query or "").strip().lower()
    if not q:
        return None
    best: dict[str, Any] | None = None
    best_score = 0
    for entry in BUILTIN_ENTRIES:
        score = sum(1 for kw in entry["keywords"] if kw in q)
        if score > best_score:
            best_score = score
            best = entry
    if not best or best_score == 0:
        return None
    answer = best["answer_hi"] if language.startswith("hi") else best["answer_en"]
    return {
        "id": best["id"],
        "subject": best["subject"],
        "topic": best["topic"],
        "answer": answer,
        "pack_version": BUILTIN_PACK_VERSION,
        "source_type": "builtin_knowledge_pack",
    }
