"""Current Affairs, Daily GK Quiz & Official Government Exam Updates Hub (Notifications, Admit Cards, Results, Answer Keys)."""
from __future__ import annotations

from datetime import date
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.core.responses import api_response
from .models import CurrentAffairsArticle

OFFICIAL_GOVT_PORTAL_UPDATES = [
    {
        "id": "upd-upsc",
        "category": "notification",
        "authority": "UPSC (Union Public Service Commission)",
        "title": "UPSC Exam Calendar, Admit Cards, Answer Keys & Results",
        "official_url": "https://www.upsc.gov.in/",
        "summary": "Official portal for Civil Services, NDA, CDS, CAPF notifications, e-Admit Cards and final results.",
    },
    {
        "id": "upd-ssc",
        "category": "admit_card",
        "authority": "SSC (Staff Selection Commission)",
        "title": "SSC CGL, CHSL, MTS, GD Notifications, Admit Card & Answer Key",
        "official_url": "https://ssc.gov.in/",
        "summary": "Official SSC portal for latest recruitment notices, status/admit cards, and answer keys.",
    },
    {
        "id": "upd-bpsc",
        "category": "result",
        "authority": "BPSC (Bihar Public Service Commission)",
        "title": "BPSC CCE, TRE Teacher Exam Notices, Answer Key & Results",
        "official_url": "https://www.bpsc.bih.nic.in/",
        "summary": "Official Bihar PSC portal for exam schedules, provisional answer keys, and merit lists.",
    },
    {
        "id": "upd-rrb",
        "category": "notification",
        "authority": "RRB (Railway Recruitment Boards)",
        "title": "RRB NTPC, Group D, ALP, Technician Official Updates",
        "official_url": "https://www.rrbcdg.gov.in/",
        "summary": "Official Railway Recruitment Board portal for CEN notices, CBT city intimation, and scorecards.",
    },
    {
        "id": "upd-nta",
        "category": "admit_card",
        "authority": "NTA (National Testing Agency)",
        "title": "JEE Main, NEET UG, CUET, UGC NET Admit Cards & Results",
        "official_url": "https://www.nta.ac.in/",
        "summary": "Official NTA portal for entrance exam public notices, admit cards, and official answer keys.",
    },
    {
        "id": "upd-bseb",
        "category": "result",
        "authority": "CBSE & Bihar Board (BSEB)",
        "title": "Class 10th & 12th Board Exam Date Sheet, Model Paper & Results",
        "official_url": "https://www.cbse.gov.in/",
        "summary": "Official board portal for Class 10 & 12 exam timetables, sample papers, and results.",
    },
]

DAILY_GK_QUIZ = [
    {
        "id": "gk-1",
        "question": "Who is the ex-officio Chairman of NITI Aayog in India?",
        "options": ["President of India", "Prime Minister of India", "Finance Minister", "RBI Governor"],
        "correct_index": 1,
        "explanation": "The Prime Minister of India serves as the ex-officio Chairperson of NITI Aayog.",
    },
    {
        "id": "gk-2",
        "question": "Which Article of the Indian Constitution guarantees the Right to Constitutional Remedies?",
        "options": ["Article 14", "Article 19", "Article 21", "Article 32"],
        "correct_index": 3,
        "explanation": "Article 32 empowers citizens to move the Supreme Court directly for enforcement of Fundamental Rights.",
    },
    {
        "id": "gk-3",
        "question": "Where is the headquarters of ISRO (Indian Space Research Organisation) located?",
        "options": ["Hyderabad", "Bengaluru", "Thiruvananthapuram", "Sriharikota"],
        "correct_index": 1,
        "explanation": "ISRO headquarters (Antariksh Bhavan) is located in Bengaluru, Karnataka.",
    },
    {
        "id": "gk-4",
        "question": "Which river is known as the 'Sorrow of Bihar' due to frequent shifting of its course?",
        "options": ["Gandak", "Kosi", "Son", "Punpun"],
        "correct_index": 1,
        "explanation": "The Kosi river frequently changes course and causes floods in northern Bihar.",
    },
    {
        "id": "gk-5",
        "question": "Which constitutional amendment lowered the voting age in India from 21 to 18 years?",
        "options": ["42nd Amendment", "44th Amendment", "61st Amendment", "73rd Amendment"],
        "correct_index": 2,
        "explanation": "The 61st Constitutional Amendment Act (1988) reduced the voting age from 21 to 18 years.",
    },
]


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def current_affairs_hub_view(request):
    lang = (request.GET.get("language") or "").strip().lower()
    qs = CurrentAffairsArticle.objects.filter(is_published=True).order_by("-published_date")
    if lang:
        qs = qs.filter(language=lang)
    articles = list(
        qs.values("id", "title", "summary", "language", "primary_source_name", "primary_source_url", "published_date")[:30]
    )
    return api_response(
        {
            "date": date.today().isoformat(),
            "articles": articles,
            "daily_gk_quiz": DAILY_GK_QUIZ,
            "exam_updates": OFFICIAL_GOVT_PORTAL_UPDATES,
        }
    )
