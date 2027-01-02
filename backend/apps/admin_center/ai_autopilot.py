"""A-to-Z AI Exam Notice & Current Affairs Auto-Pilot.

Checks verified official Indian government portals & RSS feeds, deduplicates against DB,
summarizes with Gemini AI (when GEMINI_API_KEY is set, with clean fallback), publishes
to CurrentAffairsArticle, and automatically notifies all active students via Notification.
"""
from __future__ import annotations

import json
import os
import re
import xml.etree.ElementTree as ET
from datetime import date
from html import unescape
from typing import Any
from urllib.request import Request, urlopen

from apps.accounts.models import User
from apps.current_affairs.models import CurrentAffairsArticle
from apps.notifications.models import Notification

OFFICIAL_EXAM_FEEDS: list[dict[str, str]] = [
    {
        "name": "PIB India (Official Govt Press Releases)",
        "url": "https://pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Regid=3",
        "portal_url": "https://pib.gov.in/",
        "kind": "rss",
    },
    {
        "name": "UPSC Official (IAS / NDA / CDS)",
        "url": "https://www.upsc.gov.in/",
        "portal_url": "https://www.upsc.gov.in/",
        "kind": "html",
    },
    {
        "name": "BPSC Official (Bihar PSC)",
        "url": "https://www.bpsc.bih.nic.in/",
        "portal_url": "https://www.bpsc.bih.nic.in/",
        "kind": "html",
    },
    {
        "name": "SSC Official (CGL / CHSL / GD / MTS)",
        "url": "https://ssc.gov.in/",
        "portal_url": "https://ssc.gov.in/",
        "kind": "html",
    },
    {
        "name": "NTA Official (NEET / JEE / CUET)",
        "url": "https://www.nta.ac.in/",
        "portal_url": "https://www.nta.ac.in/",
        "kind": "html",
    },
    {
        "name": "CBSE Official (Class 10 & 12 Board)",
        "url": "https://www.cbse.gov.in/",
        "portal_url": "https://www.cbse.gov.in/",
        "kind": "html",
    },
]

EXAM_KEYWORDS = (
    "exam", "admit card", "result", "answer key", "notification", "recruitment",
    "vacancy", "schedule", "date sheet", "syllabus", "bpsc", "upsc", "ssc",
    "neet", "jee", "cuet", "cbse", "bseb", "railway", "rrb", "ibps", "ctet",
    "scholarship", "education", "board", "merit", "interview", "prelims", "mains",
)


def _clean_text(raw: str) -> str:
    txt = re.sub(r"<[^>]+>", " ", unescape(raw or ""))
    return re.sub(r"\s+", " ", txt).strip()


def _fetch_url_text(url: str, timeout: int = 8) -> str:
    req = Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; StudyVerseAI-Bot/1.0; +https://studyverse-ai-six.vercel.app)",
            "Accept": "application/rss+xml, application/xml, text/html;q=0.9, */*;q=0.8",
        },
    )
    with urlopen(req, timeout=timeout) as resp:
        return resp.read(250_000).decode("utf-8", errors="ignore")


def _extract_items_from_rss(xml_text: str, source_name: str, fallback_url: str, max_items: int = 5) -> list[dict[str, str]]:
    items: list[dict[str, str]] = []
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return items
    for item in root.findall(".//item")[: max_items * 2]:
        title = _clean_text(item.findtext("title") or "")
        desc = _clean_text(item.findtext("description") or "")
        link = (item.findtext("link") or fallback_url).strip()
        if not title or len(title) < 12:
            continue
        items.append(
            {
                "title": title[:240],
                "summary": (desc or title)[:800],
                "source_name": source_name,
                "source_url": link if link.startswith("http") else fallback_url,
            }
        )
        if len(items) >= max_items:
            break
    return items


def _extract_items_from_html(html_text: str, source_name: str, portal_url: str, max_items: int = 3) -> list[dict[str, str]]:
    items: list[dict[str, str]] = []
    seen: set[str] = set()
    for match in re.finditer(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html_text, flags=re.IGNORECASE | re.DOTALL):
        href, label = match.group(1).strip(), _clean_text(match.group(2))
        if len(label) < 18 or len(label) > 220:
            continue
        low = label.lower()
        if not any(k in low for k in EXAM_KEYWORDS):
            continue
        key = low[:80]
        if key in seen:
            continue
        seen.add(key)
        full_url = href if href.startswith("http") else (portal_url.rstrip("/") + "/" + href.lstrip("/"))
        items.append(
            {
                "title": label[:240],
                "summary": f"Official notice detected on {source_name}: {label}",
                "source_name": source_name,
                "source_url": full_url[:500],
            }
        )
        if len(items) >= max_items:
            break
    return items


def _summarize_with_gemini(title: str, raw_summary: str, source_name: str) -> str:
    """Enhance notice summary into clear Hinglish/Hindi student alert when GEMINI_API_KEY is available."""
    api_key = (os.environ.get("GEMINI_API_KEY") or "").strip()
    if not api_key:
        return f"{raw_summary}\n\nSource: {source_name} (Verified Official Portal)"
    try:
        endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={api_key}"
        payload = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": (
                                "You are STUDYVERSE AI Exam Notice Assistant. Summarize this official Indian government/exam notice "
                                "in 2-3 crisp lines in clear Hinglish/Hindi for students (mention what it is and what students should check on the official portal). "
                                "Do not invent dates or numbers.\n\n"
                                f"Source: {source_name}\nTitle: {title}\nDetails: {raw_summary}"
                            )
                        }
                    ]
                }
            ]
        }
        req = Request(
            endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(req, timeout=10) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        text = body["candidates"][0]["content"]["parts"][0]["text"].strip()
        return text[:1200] if text else raw_summary
    except Exception:
        return f"{raw_summary}\n\nSource: {source_name} (Verified Official Portal)"


def run_ai_exam_notice_autopilot(
    *,
    auto_publish: bool = True,
    notify_students: bool = True,
    max_new_items: int = 8,
    injected_items: list[dict[str, str]] | None = None,
) -> dict[str, Any]:
    """Run one complete A-to-Z AI Exam Notice sync cycle."""
    discovered: list[dict[str, str]] = []
    sources_checked = 0
    source_errors: list[str] = []

    if injected_items is not None:
        discovered = list(injected_items)
        sources_checked = 1
    else:
        for feed in OFFICIAL_EXAM_FEEDS:
            sources_checked += 1
            try:
                raw = _fetch_url_text(feed["url"], timeout=7)
                if feed["kind"] == "rss":
                    discovered.extend(_extract_items_from_rss(raw, feed["name"], feed["portal_url"]))
                else:
                    discovered.extend(_extract_items_from_html(raw, feed["name"], feed["portal_url"]))
            except Exception as exc:
                source_errors.append(f"{feed['name']}: {type(exc).__name__}")

    existing_titles = set(
        t.strip().lower()
        for t in CurrentAffairsArticle.objects.values_list("title", flat=True)
    )

    created_articles: list[dict[str, str]] = []
    skipped_duplicates = 0

    for item in discovered:
        if len(created_articles) >= max_new_items:
            break
        title = (item.get("title") or "").strip()[:255]
        if not title:
            continue
        if title.lower() in existing_titles:
            skipped_duplicates += 1
            continue

        summary = _summarize_with_gemini(
            title,
            (item.get("summary") or title).strip(),
            item.get("source_name") or "Official Portal",
        )
        article = CurrentAffairsArticle.objects.create(
            title=title,
            summary=summary,
            language="hi",
            primary_source_name=(item.get("source_name") or "Official Portal")[:128],
            primary_source_url=(item.get("source_url") or "https://www.india.gov.in/")[:512],
            published_date=date.today(),
            is_published=bool(auto_publish),
        )
        existing_titles.add(title.lower())
        created_articles.append(
            {
                "id": str(article.id),
                "title": article.title,
                "source": article.primary_source_name,
                "is_published": article.is_published,
            }
        )

    notifications_sent = 0
    if auto_publish and notify_students and created_articles:
        students = list(User.objects.filter(is_active=True).only("id")[:5000])
        top_titles = ", ".join(a["title"][:60] for a in created_articles[:2])
        notif_title = f"New Official Exam Alert ({len(created_articles)} Updates)"[:160]
        notif_body = f"AI Auto-Pilot ne naye official notices publish kiye hain: {top_titles}. Current Affairs & Alerts tab me dekhein."
        notifs = [
            Notification(
                user_id=u.id,
                category="exam_alert",
                title=notif_title,
                body=notif_body,
            )
            for u in students
        ]
        if notifs:
            Notification.objects.bulk_create(notifs, batch_size=500)
            notifications_sent = len(notifs)

    return {
        "sources_checked": sources_checked,
        "discovered_count": len(discovered),
        "new_articles_added": len(created_articles),
        "skipped_duplicates": skipped_duplicates,
        "auto_published": bool(auto_publish),
        "student_notifications_sent": notifications_sent,
        "created_articles": created_articles,
        "source_errors": source_errors[:6],
    }
