"""Seed real official Indian board/exam authority source metadata (ZERO fake questions)."""
from django.core.management.base import BaseCommand

from apps.content_ingestion.models import ContentSource
from apps.exams.models import BoardAuthority, Exam, ExamCategory


OFFICIAL_SOURCES = [
    ("NCERT", "National Council of Educational Research and Training", "https://ncert.nic.in", "official_board"),
    ("CBSE", "Central Board of Secondary Education", "https://www.cbse.gov.in", "official_board"),
    ("BSEB", "Bihar School Examination Board", "https://biharboardonline.bihar.gov.in", "official_board"),
    ("BPSC", "Bihar Public Service Commission", "https://www.bpsc.bih.nic.in", "official_board"),
    ("SSC", "Staff Selection Commission", "https://ssc.gov.in", "official_board"),
    ("RRB", "Railway Recruitment Board", "https://indianrailways.gov.in", "official_board"),
    ("NTA", "National Testing Agency", "https://www.nta.ac.in", "official_board"),
    ("UPSC", "Union Public Service Commission", "https://upsc.gov.in", "official_board"),
    ("PIB", "Press Information Bureau", "https://pib.gov.in", "official_news"),
]

CORE_CATEGORIES = [
    ("school-board", "School Boards (Class 9–12)", "स्कूल बोर्ड (कक्षा 9–12)"),
    ("police-defence", "Police & Defence", "पुलिस एवं रक्षा"),
    ("ssc", "SSC Exams", "एसएससी परीक्षाएँ"),
    ("railway", "Railway Exams", "रेलवे परीक्षाएँ"),
    ("state-psc", "State PSC", "राज्य पीएससी"),
    ("upsc", "UPSC", "यूपीएससी"),
    ("entrance", "Entrance (JEE/NEET/CUET)", "प्रवेश परीक्षाएँ"),
]

CORE_EXAMS = [
    ("school-board", "CBSE", "class-9", "Class 9", "कक्षा 9"),
    ("school-board", "CBSE", "class-10", "Class 10", "कक्षा 10"),
    ("school-board", "CBSE", "class-12-science", "Class 12 Science", "कक्षा 12 विज्ञान"),
    ("police-defence", "BSEB", "bihar-police", "Bihar Police Constable", "बिहार पुलिस सिपाही"),
    ("ssc", "SSC", "ssc-cgl", "SSC CGL", "एसएससी सीजीएल"),
    ("railway", "RRB", "rrb-ntpc", "RRB NTPC", "आरआरबी एनटीपीसी"),
    ("state-psc", "BPSC", "bpsc-cce", "BPSC CCE", "बीपीएससी सीसीई"),
]


class Command(BaseCommand):
    help = "Seed verified official Indian source metadata (ZERO fake questions or papers)."

    def handle(self, *args, **options):
        auth_map = {}
        sources_created = 0
        for code, name, url, kind in OFFICIAL_SOURCES:
            auth, _ = BoardAuthority.objects.get_or_create(
                code=code, defaults={"name": name, "official_website": url}
            )
            auth_map[code] = auth
            _, created = ContentSource.objects.get_or_create(
                base_url=url,
                defaults={
                    "authority": auth,
                    "name": name,
                    "source_kind": kind,
                    "respect_robots_txt": True,
                    "license_status": "review_required",
                    "is_enabled": False,
                },
            )
            if created:
                sources_created += 1

        cat_map = {}
        for i, (slug, name, name_hi) in enumerate(CORE_CATEGORIES, start=1):
            cat, _ = ExamCategory.objects.get_or_create(
                slug=slug, defaults={"name": name, "name_hi": name_hi, "display_order": i}
            )
            cat_map[slug] = cat

        for cat_slug, auth_code, slug, name, name_hi in CORE_EXAMS:
            Exam.objects.get_or_create(
                slug=slug,
                defaults={
                    "category": cat_map[cat_slug],
                    "authority": auth_map[auth_code],
                    "name": name,
                    "name_hi": name_hi,
                },
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {sources_created} new official sources ({ContentSource.objects.count()} total) "
                f"and {Exam.objects.count()} core exams. ZERO fake questions inserted."
            )
        )
