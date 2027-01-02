"""English & Skill Development Hub: Hindi->English, AI Speaking Partner, Grammar/Vocab, Typing, Computer & Interview Prep."""
from __future__ import annotations

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.ai_core.unified_engine import answer_question_unified
from apps.billing.plans_catalog import get_user_ticket_status
from apps.core.responses import api_response

HINDI_TO_ENGLISH_LESSONS = [
    {
        "id": "he-1",
        "level": "Beginner",
        "title": "Daily Routine & Self Introduction",
        "hindi": "नमस्ते, मेरा नाम आरव है और मैं सरकारी परीक्षा की तैयारी कर रहा हूँ।",
        "english": "Hello, my name is Aarav and I am preparing for government exams.",
        "grammar_tip": "Use 'am preparing for' (Present Continuous) for ongoing exam preparation.",
    },
    {
        "id": "he-2",
        "level": "Beginner",
        "title": "Polite Requests in Interviews & Offices",
        "hindi": "क्या आप कृपया इस प्रश्न को दोबारा समझा सकते हैं?",
        "english": "Could you please explain this question once again?",
        "grammar_tip": "'Could you please...' is more polite and professional than 'Can you...'.",
    },
    {
        "id": "he-3",
        "level": "Intermediate",
        "title": "Talking About Past Achievements",
        "hindi": "मैंने पिछले वर्ष अपनी कक्षा में प्रथम स्थान प्राप्त किया था।",
        "english": "I secured the first rank in my class last year.",
        "grammar_tip": "Use Simple Past ('secured') with specific past time markers like 'last year'.",
    },
]

GRAMMAR_VOCAB_CARDS = [
    {
        "id": "gv-1",
        "word": "Perseverance",
        "hindi_meaning": "दृढ़ संकल्प / लगातार मेहनत",
        "usage": "Success in competitive exams requires daily perseverance.",
        "grammar_rule": "Noun (Abstract) — pairs with 'requires', 'shows', or 'through'.",
    },
    {
        "id": "gv-2",
        "word": "Meticulous",
        "hindi_meaning": "अति सावधान / बारीकी से काम करने वाला",
        "usage": "A meticulous revision plan eliminates silly exam mistakes.",
        "grammar_rule": "Adjective — commonly asked in SSC CGL & Banking Vocabulary.",
    },
    {
        "id": "gv-3",
        "word": "Since vs. For",
        "hindi_meaning": "निश्चित समय (Since) बनाम अवधि (For)",
        "usage": "I have been studying since 6 AM / for 3 hours.",
        "grammar_rule": "Golden SSC/Banking Error-Spotting Rule: Since = point in time, For = duration.",
    },
]

TYPING_PASSAGES = [
    {
        "id": "tp-1",
        "title": "SSC / CPCT Standard Passage (Easy)",
        "target_wpm": 35,
        "text": "Consistent daily practice builds accuracy and speed for every competitive examination in India. Focus on zero errors before increasing your typing speed.",
    },
    {
        "id": "tp-2",
        "title": "Digital India & E-Governance (Medium)",
        "target_wpm": 40,
        "text": "Digital public infrastructure in India connects citizens to transparent public services, instant payments, and online educational opportunities across villages and cities.",
    },
]

COMPUTER_KNOWLEDGE_MCQS = [
    {
        "id": "ck-1",
        "question": "Which shortcut key is used to permanently delete a file in Windows without sending it to Recycle Bin?",
        "options": ["Ctrl + D", "Shift + Delete", "Alt + Delete", "Ctrl + Shift + X"],
        "correct_index": 1,
        "explanation": "Shift + Delete permanently removes a file bypassing the Recycle Bin (frequently asked in SSC/Banking/CCC).",
    },
    {
        "id": "ck-2",
        "question": "What does HTTPS stand for in web security?",
        "options": [
            "HyperText Transfer Protocol Secure",
            "High Transmission Text Protocol System",
            "Hyperlink Transfer Terminal Protocol Service",
            "Host Transfer Text Protection Standard",
        ],
        "correct_index": 0,
        "explanation": "HTTPS encrypts data between your browser/app and the server using TLS/SSL.",
    },
    {
        "id": "ck-3",
        "question": "Which memory is volatile and loses data when power is turned off?",
        "options": ["ROM", "SSD", "RAM", "Hard Disk"],
        "correct_index": 2,
        "explanation": "RAM (Random Access Memory) is volatile primary memory; ROM and SSD retain data without power.",
    },
]

INTERVIEW_PREP_QA = [
    {
        "id": "ip-1",
        "question": "Tell me about yourself. (अपने बारे में बताइए)",
        "ideal_structure": "1. Name & Education -> 2. Key Strength/Exam Preparation -> 3. Why this role/service.",
        "sample_answer": "Good morning Sir/Ma'am. I am a dedicated graduate with strong analytical and computer skills. I have been preparing systematically for public service and want to contribute with integrity and efficiency.",
    },
    {
        "id": "ip-2",
        "question": "What is your biggest weakness? (आपकी सबसे बड़ी कमजोरी क्या है?)",
        "ideal_structure": "Share a real minor habit + show the concrete step you are taking to improve it.",
        "sample_answer": "Earlier I used to spend extra time perfecting small notes, which slowed my revision. Now I use a strict daily timetable with timed mock tests to stay fast and balanced.",
    },
]


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def skills_hub_view(_request):
    return api_response(
        {
            "hindi_to_english": HINDI_TO_ENGLISH_LESSONS,
            "grammar_vocab": GRAMMAR_VOCAB_CARDS,
            "typing_passages": TYPING_PASSAGES,
            "computer_mcqs": COMPUTER_KNOWLEDGE_MCQS,
            "interview_qa": INTERVIEW_PREP_QA,
        }
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def speaking_partner_view(request):
    """AI English Speaking Partner: corrects grammar and replies naturally in simple English + Hindi tip."""
    user_sentence = (request.data.get("sentence") or "").strip()[:500]
    topic = (request.data.get("topic") or "Daily Conversation").strip()[:80]
    if not user_sentence:
        return api_response(
            success=False,
            error={"code": "VALIDATION_ERROR", "message": "Please type or speak a sentence to practice."},
            status=400,
        )

    ticket_status = get_user_ticket_status(request.user)
    if ticket_status["upgrade_required"]:
        return api_response(
            success=False,
            data={"ticket_status": ticket_status},
            error={"code": "UPGRADE_REQUIRED", "message": ticket_status["upgrade_message"] or "Daily AI quota reached."},
            status=402,
        )

    prompt = (
        f"[AI ENGLISH SPEAKING PARTNER | Topic: {topic}] "
        f"Student said: \"{user_sentence}\". "
        f"1. Give a Corrected Natural English version. "
        f"2. Give a short 1-line Hindi grammar tip. "
        f"3. Reply naturally in 1-2 simple English sentences with a follow-up question to keep the conversation going."
    )
    unified = answer_question_unified(
        request.user,
        prompt,
        language="hinglish",
        level="beginner",
        allow_live_search=False,
        use_rag=False,
    )
    return api_response(
        {
            "topic": topic,
            "student_sentence": user_sentence,
            "partner_reply": unified.get("answer") or "Great effort! Keep speaking daily to build fluency.",
            "is_simulated": unified.get("is_simulated", False),
        }
    )
