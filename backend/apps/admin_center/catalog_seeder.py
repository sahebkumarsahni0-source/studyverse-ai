"""Idempotent All-India Classes (1-12), Boards, Competitive Exams, Subjects & Topics Seeder.

Zero fake users or fake questions — seeds only real Indian education structure:
BoardAuthority -> ExamCategory -> Exam -> ExamConfigVersion -> ExamStage -> Subject -> Chapter -> Topic.
"""
from __future__ import annotations

from apps.exams.models import (
    BoardAuthority,
    Chapter,
    Exam,
    ExamCategory,
    ExamConfigVersion,
    ExamStage,
    Subject,
    Topic,
)

AUTHORITIES = [
    ("CBSE", "Central Board of Secondary Education", "India", "https://www.cbse.gov.in/"),
    ("BSEB", "Bihar School Examination Board", "Bihar", "https://secondary.biharboardonline.com/"),
    ("UPMSP", "Uttar Pradesh Madhyamik Shiksha Parishad", "Uttar Pradesh", "https://upmsp.edu.in/"),
    ("CISCE", "Council for the Indian School Certificate Examinations", "India", "https://cisce.org/"),
    ("STATE_BOARDS", "All-India State Boards (MP, RBSE, MSBSHSE, WBBSE, TN, etc.)", "India", "https://www.education.gov.in/"),
    ("UPSC", "Union Public Service Commission", "India", "https://www.upsc.gov.in/"),
    ("BPSC", "Bihar Public Service Commission", "Bihar", "https://www.bpsc.bih.nic.in/"),
    ("SSC", "Staff Selection Commission", "India", "https://ssc.gov.in/"),
    ("RRB", "Railway Recruitment Boards", "India", "https://www.rrbcdg.gov.in/"),
    ("IBPS", "Institute of Banking Personnel Selection", "India", "https://www.ibps.in/"),
    ("NTA", "National Testing Agency", "India", "https://www.nta.ac.in/"),
    ("POLICE_DEF", "State Police & Indian Defence Recruitment Boards", "India", "https://joinindianarmy.nic.in/"),
]

CATEGORIES = [
    ("school-classes-1-5", "Primary School (Class 1–5)", "कक्षा 1–5 (प्राथमिक)", 1),
    ("school-classes-6-8", "Middle School (Class 6–8)", "कक्षा 6–8 (मिडिल)", 2),
    ("board-class-9-10", "Class 9th & 10th Board Exams", "कक्षा 9वीं व 10वीं बोर्ड", 3),
    ("board-class-11-12", "Class 11th & 12th Board Exams", "कक्षा 11वीं व 12वीं बोर्ड", 4),
    ("upsc-state-pcs", "UPSC & State PCS (BPSC, UPPSC, MPPSC)", "यूपीएससी व राज्य पीसीएस", 5),
    ("ssc-railway", "SSC & Railway Exams", "एसएससी व रेलवे परीक्षा", 6),
    ("banking-insurance", "Banking & Insurance (IBPS, SBI, RBI)", "बैंकिंग व बीमा", 7),
    ("medical-engineering", "NEET UG, JEE Main & CUET", "नीट, जेईई व सीयूईटी", 8),
    ("teaching-exams", "Teaching Exams (CTET, STET, BPSC TRE)", "शिक्षक पात्रता व भर्ती", 9),
    ("police-defence", "Police & Defence (Bihar/UP Police, NDA, Agniveer)", "पुलिस व रक्षा सेवाएं", 10),
]

# (slug, name, name_hi, category_slug, authority_code, subjects_with_topics)
EXAMS_CATALOG = [
    (
        "class-1-5-ncert", "Class 1–5 Foundation (NCERT / All Boards)", "कक्षा 1–5 फाउंडेशन",
        "school-classes-1-5", "CBSE",
        [("Mathematics", ["Numbers & Counting", "Addition & Subtraction", "Fractions & Shapes"]),
         ("English", ["Phonics & Grammar", "Reading Comprehension", "Vocabulary"]),
         ("Hindi", ["वर्णमाला व मात्राएँ", "व्याकरण परिचय", "कहानी व गद्यांश"]),
         ("EVS", ["Our Environment", "Plants & Animals", "Health & Hygiene"])],
    ),
    (
        "class-6-8-ncert", "Class 6–8 Middle School (NCERT / CBSE / BSEB)", "कक्षा 6–8 (एनसीईआरटी व राज्य बोर्ड)",
        "school-classes-6-8", "CBSE",
        [("Mathematics", ["Integers & Fractions", "Algebraic Expressions", "Geometry & Mensuration"]),
         ("Science", ["Light & Electricity", "Cell & Microorganisms", "Acids, Bases & Salts"]),
         ("Social Science", ["Indian History", "Geography of India", "Civics & Constitution"]),
         ("English", ["Tenses & Voice", "Comprehension", "Letter & Paragraph Writing"]),
         ("Hindi", ["संज्ञा, सर्वनाम व विशेषण", "संधि व समास", "अपठित गद्यांश"])],
    ),
    (
        "class-9-all-boards", "Class 9th (CBSE / Bihar Board / UP Board)", "कक्षा 9वीं (सभी बोर्ड)",
        "board-class-9-10", "CBSE",
        [("Mathematics", ["Number Systems", "Polynomials", "Triangles & Circles"]),
         ("Science", ["Motion & Laws of Motion", "Atoms & Molecules", "Tissues"]),
         ("Social Science", ["French Revolution", "India Size & Location", "Democratic Politics"])],
    ),
    (
        "class-10-cbse", "Class 10th CBSE Board", "कक्षा 10वीं सीबीएसई बोर्ड",
        "board-class-9-10", "CBSE",
        [("Mathematics", ["Real Numbers", "Quadratic Equations", "Trigonometry", "Statistics & Probability"]),
         ("Science", ["Chemical Reactions", "Life Processes", "Light Reflection & Refraction", "Electricity"]),
         ("Social Science", ["Nationalism in India", "Resources & Development", "Power Sharing"]),
         ("English", ["Grammar & Editing", "First Flight Prose/Poetry", "Formal Letters"])],
    ),
    (
        "class-10-bihar-board", "Class 10th Bihar Board (BSEB Matric)", "कक्षा 10वीं बिहार बोर्ड (मैट्रिक)",
        "board-class-9-10", "BSEB",
        [("Mathematics (गणित)", ["वास्तविक संख्याएँ", "द्विघात समीकरण", "त्रिकोणमिति", "निर्देशांक ज्यामिति"]),
         ("Science (विज्ञान)", ["रासायनिक अभिक्रियाएँ", "जैव प्रक्रम", "प्रकाश का परावर्तन", "विद्युत धारा"]),
         ("Social Science (सामाजिक विज्ञान)", ["यूरोप में राष्ट्रवाद", "भारत में राष्ट्रवाद", "लोकतंत्र में सत्ता की साझेदारी"]),
         ("Hindi (गोधूलि / वर्णिका)", ["व्याकरण व मुहावरे", "गद्य व पद्य खंड", "निबंध व पत्र लेखन"])],
    ),
    (
        "class-10-up-board", "Class 10th UP Board (UPMSP)", "कक्षा 10वीं यूपी बोर्ड",
        "board-class-9-10", "UPMSP",
        [("Mathematics", ["Polynomials", "Trigonometry", "Surface Areas & Volumes"]),
         ("Science", ["Carbon & Compounds", "Magnetic Effects of Current", "Heredity"]),
         ("Hindi & Social Science", ["हिंदी साहित्य व व्याकरण", "आधुनिक भारत का इतिहास"])],
    ),
    (
        "class-11-science-arts", "Class 11th (Science, Commerce & Arts)", "कक्षा 11वीं (विज्ञान, वाणिज्य व कला)",
        "board-class-11-12", "CBSE",
        [("Physics", ["Units & Measurements", "Laws of Motion", "Thermodynamics"]),
         ("Chemistry", ["Atomic Structure", "Chemical Bonding", "Equilibrium"]),
         ("Mathematics", ["Sets & Functions", "Complex Numbers", "Limits & Derivatives"]),
         ("Biology", ["Biological Classification", "Cell Cycle", "Plant Physiology"])],
    ),
    (
        "class-12-cbse", "Class 12th CBSE Board", "कक्षा 12वीं सीबीएसई बोर्ड",
        "board-class-11-12", "CBSE",
        [("Physics", ["Electrostatics", "Current Electricity", "Ray & Wave Optics", "Semiconductors"]),
         ("Chemistry", ["Solutions", "Electrochemistry", "Aldehydes & Ketones", "Biomolecules"]),
         ("Mathematics", ["Matrices & Determinants", "Integration", "Differential Equations", "Vectors & 3D"]),
         ("Biology", ["Human Reproduction", "Principles of Inheritance", "Biotechnology"])],
    ),
    (
        "class-12-bihar-board", "Class 12th Bihar Board (BSEB Inter)", "कक्षा 12वीं बिहार बोर्ड (इंटर)",
        "board-class-11-12", "BSEB",
        [("Physics (भौतिकी)", ["विद्युत आवेश व क्षेत्र", "किरण प्रकाशिकी", "आधुनिक भौतिकी"]),
         ("Chemistry (रसायन विज्ञान)", ["विलयन", "वैद्युत रसायन", "कार्बनिक यौगिक"]),
         ("Mathematics (गणित)", ["आव्यूह व सारणिक", "अवकलन व समाकलन", "प्रायिकता"]),
         ("Biology (जीव विज्ञान)", ["आनुवंशिकी", "जैव प्रौद्योगिकी", "मानव स्वास्थ्य व रोग"])],
    ),
    (
        "upsc-cse", "UPSC Civil Services (IAS / IPS)", "यूपीएससी सिविल सेवा (IAS)",
        "upsc-state-pcs", "UPSC",
        [("Indian Polity & Governance", ["Constitution & Fundamental Rights", "Parliament & Judiciary", "Federalism"]),
         ("History & Culture", ["Modern Indian Freedom Struggle", "Ancient & Medieval India", "Art & Culture"]),
         ("Economy & Geography", ["Indian Economy & Budget", "Physical & Indian Geography", "Environment & Ecology"]),
         ("CSAT", ["Reading Comprehension", "Logical Reasoning", "Quantitative Aptitude"])],
    ),
    (
        "bpsc-cce", "BPSC Combined Competitive Exam (CCE)", "बीपीएससी संयुक्त प्रतियोगी परीक्षा",
        "upsc-state-pcs", "BPSC",
        [("Bihar Special GK", ["Bihar History & Revolt of 1857", "Bihar Geography & Rivers", "Bihar Economy & Schemes"]),
         ("General Studies", ["Indian History", "Indian Polity", "General Science", "Current Affairs"])],
    ),
    (
        "uppsc-pcs", "UPPSC / MPPSC / RAS State PCS", "यूपीपीएससी व राज्य पीसीएस",
        "upsc-state-pcs", "UPSC",
        [("General Studies", ["Indian Polity", "Modern History", "Geography", "State GK & Current Affairs"])],
    ),
    (
        "ssc-cgl", "SSC CGL (Combined Graduate Level)", "एसएससी सीजीएल",
        "ssc-railway", "SSC",
        [("Quantitative Aptitude", ["Percentage & Ratio", "Profit, Loss & Discount", "Geometry & Trigonometry", "Data Interpretation"]),
         ("General Intelligence & Reasoning", ["Analogy & Classification", "Coding-Decoding", "Syllogism & Puzzles"]),
         ("English Comprehension", ["Error Spotting", "Idioms & One-Word Substitution", "Cloze Test"]),
         ("General Awareness", ["Static GK", "Polity & History", "Current Affairs"])],
    ),
    (
        "ssc-chsl-mts-gd", "SSC CHSL, MTS & GD Constable", "एसएससी सीएचएसएल, एमटीएस व जीडी",
        "ssc-railway", "SSC",
        [("Maths & Reasoning", ["Number System", "Time & Work", "Series & Coding"]),
         ("GK & Hindi/English", ["Indian Constitution", "General Science", "Grammar & Comprehension"])],
    ),
    (
        "railway-ntpc-groupd", "Railway RRB NTPC, Group D & ALP", "रेलवे एनटीपीसी, ग्रुप डी व एएलपी",
        "ssc-railway", "RRB",
        [("Mathematics", ["Simplification & LCM/HCF", "Time, Speed & Distance", "Mensuration"]),
         ("General Science", ["Physics Numericals", "Chemistry Reactions", "Human Biology"]),
         ("General Awareness & Reasoning", ["Railway & Static GK", "Venn Diagrams & Puzzles"])],
    ),
    (
        "banking-ibps-sbi", "Banking (IBPS PO/Clerk, SBI, RBI)", "बैंकिंग परीक्षा (IBPS / SBI / RBI)",
        "banking-insurance", "IBPS",
        [("Quantitative Aptitude", ["Data Interpretation", "Number Series", "Quadratic & Arithmetic"]),
         ("Reasoning Ability", ["Seating Arrangement", "Floor & Box Puzzles", "Inequality & Syllogism"]),
         ("Banking & Financial Awareness", ["RBI Monetary Policy", "Digital Banking & UPI", "Union Budget"])],
    ),
    (
        "neet-ug", "NEET UG (Medical Entrance)", "नीट यूजी (मेडिकल)",
        "medical-engineering", "NTA",
        [("Biology (Botany & Zoology)", ["Human Physiology", "Genetics & Evolution", "Cell Biology & Ecology"]),
         ("Chemistry", ["Organic Reaction Mechanisms", "Coordination Compounds", "Chemical Kinetics"]),
         ("Physics", ["Mechanics", "Electrodynamics", "Optics & Modern Physics"])],
    ),
    (
        "jee-main", "JEE Main & Advanced (Engineering)", "जेईई मेन व एडवांस्ड",
        "medical-engineering", "NTA",
        [("Physics", ["Rotational Motion", "Electrostatics & Magnetism", "Modern Physics"]),
         ("Chemistry", ["Thermodynamics", "General Organic Chemistry", "p & d Block Elements"]),
         ("Mathematics", ["Calculus", "Coordinate Geometry", "Vectors, 3D & Matrices"])],
    ),
    (
        "cuet-ug", "CUET UG (Central University Entrance)", "सीयूईटी यूजी",
        "medical-engineering", "NTA",
        [("Language & General Test", ["Reading Comprehension", "Quantitative Reasoning", "Current Affairs & GK"])],
    ),
    (
        "ctet-bpsc-tre", "CTET, STET & BPSC TRE Teacher Exam", "सीटीईटी, एसटीईटी व बिहार शिक्षक भर्ती",
        "teaching-exams", "CBSE",
        [("Child Development & Pedagogy", ["Piaget, Vygotsky & Kohlberg", "Inclusive Education", "NEP 2020"]),
         ("Subject Pedagogy & GS", ["EVS & Maths Pedagogy", "Hindi & English Pedagogy", "Bihar & Indian GS"])],
    ),
    (
        "police-defence-all", "Bihar Police, UP Police, NDA & Agniveer", "बिहार/यूपी पुलिस, एनडीए व अग्निवीर",
        "police-defence", "POLICE_DEF",
        [("General Knowledge & Science", ["Indian History & Constitution", "General Science", "State GK"]),
         ("Maths, Reasoning & Hindi", ["Arithmetic", "Reasoning Drills", "Hindi Vyakaran"])],
    ),
]


def seed_all_india_catalog() -> dict[str, int]:
    """Idempotently populate Authorities, Categories, Exams, Subjects, Chapters, and Topics."""
    created = {
        "authorities": 0,
        "categories": 0,
        "exams": 0,
        "subjects": 0,
        "topics": 0,
    }
    auth_map: dict[str, BoardAuthority] = {}
    for code, name, juris, url in AUTHORITIES:
        obj, is_new = BoardAuthority.objects.get_or_create(
            code=code,
            defaults={"name": name, "jurisdiction": juris, "official_website": url},
        )
        auth_map[code] = obj
        if is_new:
            created["authorities"] += 1

    cat_map: dict[str, ExamCategory] = {}
    for slug, name, name_hi, order in CATEGORIES:
        obj, is_new = ExamCategory.objects.get_or_create(
            slug=slug,
            defaults={"name": name, "name_hi": name_hi, "display_order": order, "is_active": True},
        )
        cat_map[slug] = obj
        if is_new:
            created["categories"] += 1

    for slug, name, name_hi, cat_slug, auth_code, subjects in EXAMS_CATALOG:
        exam, is_new = Exam.objects.get_or_create(
            slug=slug,
            defaults={
                "category": cat_map[cat_slug],
                "authority": auth_map[auth_code],
                "name": name,
                "name_hi": name_hi,
                "is_active": True,
            },
        )
        if is_new:
            created["exams"] += 1

        ver, _ = ExamConfigVersion.objects.get_or_create(
            exam=exam,
            version_number=1,
            defaults={"verification_status": "official_verified", "is_current": True},
        )
        stage, _ = ExamStage.objects.get_or_create(version=ver, name="Main Syllabus")

        for idx, (subj_name, topic_names) in enumerate(subjects, start=1):
            subj, s_new = Subject.objects.get_or_create(
                stage=stage,
                name=subj_name,
                defaults={"code": f"S{idx}", "order": idx},
            )
            if s_new:
                created["subjects"] += 1
            chap, _ = Chapter.objects.get_or_create(subject=subj, name=f"{subj_name} Core Units")
            for t_idx, t_name in enumerate(topic_names, start=1):
                _, t_new = Topic.objects.get_or_create(
                    chapter=chap,
                    name=t_name,
                    defaults={"order": t_idx},
                )
                if t_new:
                    created["topics"] += 1

    return {
        "created": created,
        "totals": {
            "categories": ExamCategory.objects.count(),
            "exams": Exam.objects.count(),
            "subjects": Subject.objects.count(),
            "topics": Topic.objects.count(),
        },
    }
