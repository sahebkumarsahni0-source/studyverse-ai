"""English & Skill Development Hub: Voice-First Spoken English Coach, Roleplays, Listen & Repeat, Grammar/Vocab, Typing, Computer & Interview Prep."""
from __future__ import annotations

import re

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
    {
        "id": "he-4",
        "level": "Beginner",
        "title": "Asking for Help Confidently",
        "hindi": "माफ़ कीजिए, क्या आप मुझे इस टॉपिक के नोट्स दिखा सकते हैं?",
        "english": "Excuse me, could you show me the notes for this topic?",
        "grammar_tip": "Start with 'Excuse me' to sound polite and natural in classrooms or offices.",
    },
    {
        "id": "he-5",
        "level": "Intermediate",
        "title": "Job Interview Confidence Statement",
        "hindi": "मैं नई चीज़ें जल्दी सीखता हूँ और टीम के साथ अच्छा काम करता हूँ।",
        "english": "I am a quick learner and I work well with a team.",
        "grammar_tip": "'Quick learner' is a strong, natural phrase for HR interviews.",
    },
]

SPEAKING_ROLEPLAYS = [
    {
        "id": "job_interview",
        "title": "Job Interview (HR Round)",
        "level": "Intermediate",
        "ai_starter": "Good morning! Please tell me briefly about yourself and your educational background.",
        "hindi_hint": "Apna naam, padhai aur apni ek strength English me bolkar batayein.",
    },
    {
        "id": "self_intro",
        "title": "Self Introduction (Class / Stage)",
        "level": "Beginner",
        "ai_starter": "Hello! Welcome to the class. Can you introduce yourself and tell us your dream career?",
        "hindi_hint": "Bolein: Hello everyone, my name is... I am preparing for...",
    },
    {
        "id": "daily_office",
        "title": "Daily Life & Office Talk",
        "level": "Beginner",
        "ai_starter": "Hi! How is your day going today? What are your plans for this evening?",
        "hindi_hint": "Aaj ka din kaisa raha aur shaam ka kya plan hai, simple English me bolein.",
    },
    {
        "id": "exam_viva",
        "title": "Exam Viva & Group Discussion",
        "level": "Intermediate",
        "ai_starter": "Welcome to the viva panel. Why do you want to join public service or your chosen field?",
        "hindi_hint": "Apne goal ka reason 2-3 clear sentences me bolkar samjhayein.",
    },
    {
        "id": "travel_public",
        "title": "Travel, Bank & Public Speaking",
        "level": "Beginner",
        "ai_starter": "Hello! How can I help you today? Are you looking for ticket booking or account help?",
        "hindi_hint": "Polite English me bolein: Excuse me, I need help with...",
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


def _tokenize_english(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z']+", (text or "").lower())


def _confidence_level(score: int) -> str:
    if score >= 90:
        return "Super"
    if score >= 75:
        return "Strong"
    if score >= 60:
        return "Good"
    if score >= 40:
        return "Improving"
    return "Shy"


def _evaluate_listen_repeat(spoken: str, target: str) -> tuple[int, list[str]]:
    target_tokens = _tokenize_english(target)
    spoken_tokens = _tokenize_english(spoken)
    if not target_tokens:
        return 80, []
    spoken_bag = list(spoken_tokens)
    matched = 0
    missed: list[str] = []
    for tok in target_tokens:
        if tok in spoken_bag:
            matched += 1
            spoken_bag.remove(tok)
        else:
            missed.append(tok)
    pct = int(round((matched / len(target_tokens)) * 100))
    return max(0, min(100, pct)), missed[:6]


def _estimate_free_speech_confidence(spoken: str) -> int:
    tokens = _tokenize_english(spoken)
    if not tokens:
        return 25
    unique_ratio = len(set(tokens)) / max(1, len(tokens))
    length_score = min(45, len(tokens) * 6)
    base = 35 + length_score + int(unique_ratio * 20)
    return max(30, min(96, base))


def _parse_structured_reply(raw_reply: str, fallback_sentence: str) -> tuple[str, str, str]:
    corrected = ""
    hindi_tip = ""
    ai_reply = ""
    for line in (raw_reply or "").splitlines():
        clean = line.strip()
        low = clean.lower()
        if low.startswith("corrected:"):
            corrected = clean.split(":", 1)[1].strip()
        elif low.startswith("hindi tip:") or low.startswith("hindi feedback:"):
            hindi_tip = clean.split(":", 1)[1].strip()
        elif low.startswith("ai reply:") or low.startswith("reply:"):
            ai_reply = clean.split(":", 1)[1].strip()
    if not corrected:
        corrected = fallback_sentence
    if not hindi_tip:
        hindi_tip = "Bahut achha prayas! Roz 5 minute bolkar practice karein, fluency jaldi badhegi."
    if not ai_reply:
        ai_reply = raw_reply.strip() if raw_reply and len(raw_reply.strip()) < 260 else "That is a great start! Could you tell me a little more about it?"
    return corrected, hindi_tip, ai_reply


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def skills_hub_view(_request):
    return api_response(
        {
            "hindi_to_english": HINDI_TO_ENGLISH_LESSONS,
            "speaking_roleplays": SPEAKING_ROLEPLAYS,
            "grammar_vocab": GRAMMAR_VOCAB_CARDS,
            "typing_passages": TYPING_PASSAGES,
            "computer_mcqs": COMPUTER_KNOWLEDGE_MCQS,
            "interview_qa": INTERVIEW_PREP_QA,
            "voice_tips": [
                "Mic dabayein aur bina jhijhak bolein — AI turant sahi English bolkar sunayega.",
                "Har roz 10 minute Listen & Repeat aur Roleplay karne se hesitation door hoti hai.",
            ],
        }
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def speaking_partner_view(request):
    """Voice-First AI English Speaking Coach: roleplay replies, grammar coaching, Listen & Repeat accuracy & Confidence Meter."""
    user_sentence = (request.data.get("sentence") or "").strip()[:500]
    scenario = (request.data.get("scenario") or "").strip()[:60]
    topic = (request.data.get("topic") or scenario or "Daily Conversation").strip()[:80]
    target_sentence = (request.data.get("target_sentence") or "").strip()[:500]
    preferred_language = (request.data.get("preferred_language") or "hi").strip()[:16]

    if not user_sentence:
        return api_response(
            success=False,
            error={"code": "VALIDATION_ERROR", "message": "Please speak or type a sentence to practice."},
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

    match_accuracy_pct: int | None = None
    missed_words: list[str] = []
    if target_sentence:
        match_accuracy_pct, missed_words = _evaluate_listen_repeat(user_sentence, target_sentence)
        confidence_score = match_accuracy_pct
        if match_accuracy_pct >= 85:
            hindi_fb = "Shabaash! Aapka pronunciation aur sentence accuracy bilkul zabardast hai."
            ai_reply = f"Excellent! You said it clearly: {target_sentence}"
        elif match_accuracy_pct >= 55:
            missed_str = ", ".join(missed_words) if missed_words else "kuch shabd"
            hindi_fb = f"Achha prayas! Bas in shabdon par dhyan dein: {missed_str}. Ek baar aur bolkar dekhein."
            ai_reply = f"Good try! Listen carefully and repeat: {target_sentence}"
        else:
            hindi_fb = "Koi baat nahi! Pehle 'Sunen' button dabakar dhyan se sunein, phir dheere-dheere bolein."
            ai_reply = f"Let's practice together slowly: {target_sentence}"
        return api_response(
            {
                "topic": topic,
                "scenario": scenario or "listen_repeat",
                "student_sentence": user_sentence,
                "target_sentence": target_sentence,
                "corrected_english": target_sentence,
                "hindi_feedback": hindi_fb,
                "ai_reply": ai_reply,
                "partner_reply": f"Match: {match_accuracy_pct}%\nSahi English: {target_sentence}\nHindi Tip: {hindi_fb}",
                "match_accuracy_pct": match_accuracy_pct,
                "missed_words": missed_words,
                "confidence_score": confidence_score,
                "confidence_level": _confidence_level(confidence_score),
                "is_simulated": False,
            }
        )

    prompt = (
        f"[VOICE-FIRST AI ENGLISH SPEAKING COACH | Roleplay Topic: {topic} | Coach Language: {preferred_language}] "
        f"Student spoke: \"{user_sentence}\". "
        f"Respond in EXACTLY 3 short lines so a voice assistant can read it aloud clearly:\n"
        f"Corrected: <natural, polite English version of what the student said>\n"
        f"Hindi Tip: <short encouraging 1-line Hindi/Hinglish grammar or pronunciation tip>\n"
        f"AI Reply: <friendly 1-2 sentence English response in this roleplay ending with one easy follow-up question>"
    )
    unified = answer_question_unified(
        request.user,
        prompt,
        language="hinglish",
        level="beginner",
        allow_live_search=False,
        use_rag=False,
    )
    raw_answer = unified.get("answer") or ""
    corrected, hindi_tip, ai_reply = _parse_structured_reply(raw_answer, user_sentence)
    confidence_score = _estimate_free_speech_confidence(user_sentence)
    partner_reply = (
        f"Sahi English: {corrected}\n"
        f"Hindi Tip: {hindi_tip}\n"
        f"AI Coach: {ai_reply}"
    )
    return api_response(
        {
            "topic": topic,
            "scenario": scenario or "daily_office",
            "student_sentence": user_sentence,
            "corrected_english": corrected,
            "hindi_feedback": hindi_tip,
            "ai_reply": ai_reply,
            "partner_reply": partner_reply,
            "match_accuracy_pct": None,
            "missed_words": [],
            "confidence_score": confidence_score,
            "confidence_level": _confidence_level(confidence_score),
            "is_simulated": unified.get("is_simulated", False),
        }
    )
