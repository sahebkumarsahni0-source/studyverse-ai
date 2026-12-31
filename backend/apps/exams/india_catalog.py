"""Complete All-India State, Category, Exam, Class & Subject Catalog for STUDYVERSE AI.

Researched real authorities, state-to-exam mappings, official-style badge metadata,
and exact exam/class-specific subject lists (zero demo/placeholder entries).
"""
from __future__ import annotations

from typing import Any

# ── ALL 28 INDIAN STATES + 8 UNION TERRITORIES ───────────────────────────────
INDIAN_STATES: list[dict[str, str]] = [
    {"code": "ALL", "name": "All India (Central)", "name_hi": "अखिल भारतीय (केंद्रीय)", "board": "CBSE / NCERT"},
    {"code": "AP", "name": "Andhra Pradesh", "name_hi": "आंध्र प्रदेश", "board": "BSEAP / BIEAP"},
    {"code": "AR", "name": "Arunachal Pradesh", "name_hi": "अरुणाचल प्रदेश", "board": "CBSE (Arunachal)"},
    {"code": "AS", "name": "Assam", "name_hi": "असम", "board": "SEBA / AHSEC"},
    {"code": "BR", "name": "Bihar", "name_hi": "बिहार", "board": "BSEB (Bihar Board)"},
    {"code": "CG", "name": "Chhattisgarh", "name_hi": "छत्तीसगढ़", "board": "CGBSE"},
    {"code": "GA", "name": "Goa", "name_hi": "गोवा", "board": "GBSHSE"},
    {"code": "GJ", "name": "Gujarat", "name_hi": "गुजरात", "board": "GSEB"},
    {"code": "HR", "name": "Haryana", "name_hi": "हरियाणा", "board": "HBSE"},
    {"code": "HP", "name": "Himachal Pradesh", "name_hi": "हिमाचल प्रदेश", "board": "HPBOSE"},
    {"code": "JH", "name": "Jharkhand", "name_hi": "झारखंड", "board": "JAC (Jharkhand Board)"},
    {"code": "KA", "name": "Karnataka", "name_hi": "कर्नाटक", "board": "KSEAB / PUE"},
    {"code": "KL", "name": "Kerala", "name_hi": "केरल", "board": "KBPE / DHSE Kerala"},
    {"code": "MP", "name": "Madhya Pradesh", "name_hi": "मध्य प्रदेश", "board": "MPBSE"},
    {"code": "MH", "name": "Maharashtra", "name_hi": "महाराष्ट्र", "board": "MSBSHSE"},
    {"code": "MN", "name": "Manipur", "name_hi": "मणिपुर", "board": "BOSEM / COHSEM"},
    {"code": "ML", "name": "Meghalaya", "name_hi": "मेघालय", "board": "MBOSE"},
    {"code": "MZ", "name": "Mizoram", "name_hi": "मिज़ोरम", "board": "MBSE"},
    {"code": "NL", "name": "Nagaland", "name_hi": "नागालैंड", "board": "NBSE"},
    {"code": "OR", "name": "Odisha", "name_hi": "ओडिशा", "board": "BSE Odisha / CHSE"},
    {"code": "PB", "name": "Punjab", "name_hi": "पंजाब", "board": "PSEB"},
    {"code": "RJ", "name": "Rajasthan", "name_hi": "राजस्थान", "board": "RBSE"},
    {"code": "SK", "name": "Sikkim", "name_hi": "सिक्किम", "board": "CBSE (Sikkim)"},
    {"code": "TN", "name": "Tamil Nadu", "name_hi": "तमिलनाडु", "board": "TNDGE"},
    {"code": "TS", "name": "Telangana", "name_hi": "तेलंगाना", "board": "BSE / BIE Telangana"},
    {"code": "TR", "name": "Tripura", "name_hi": "त्रिपुरा", "board": "TBSE"},
    {"code": "UP", "name": "Uttar Pradesh", "name_hi": "उत्तर प्रदेश", "board": "UPMSP (UP Board)"},
    {"code": "UK", "name": "Uttarakhand", "name_hi": "उत्तराखंड", "board": "UBSE"},
    {"code": "WB", "name": "West Bengal", "name_hi": "पश्चिम बंगाल", "board": "WBBSE / WBCHSE"},
    # 8 Union Territories
    {"code": "AN", "name": "Andaman & Nicobar Islands", "name_hi": "अंडमान और निकोबार", "board": "CBSE"},
    {"code": "CH", "name": "Chandigarh", "name_hi": "चंडीगढ़", "board": "CBSE"},
    {"code": "DN", "name": "Dadra & Nagar Haveli and Daman & Diu", "name_hi": "दादरा एवं नगर हवेली", "board": "GSEB / CBSE"},
    {"code": "DL", "name": "Delhi (NCT)", "name_hi": "दिल्ली", "board": "CBSE / DBSE"},
    {"code": "JK", "name": "Jammu & Kashmir", "name_hi": "जम्मू और कश्मीर", "board": "JKBOSE"},
    {"code": "LA", "name": "Ladakh", "name_hi": "लद्दाख", "board": "JKBOSE / CBSE"},
    {"code": "LD", "name": "Lakshadweep", "name_hi": "लक्षद्वीप", "board": "KBPE / CBSE"},
    {"code": "PY", "name": "Puducherry", "name_hi": "पुदुच्चेरी", "board": "TNDGE / CBSE"},
]

STATE_BY_CODE = {s["code"]: s for s in INDIAN_STATES}

# ── 10 HOME CATEGORIES (EXACTLY MATCHING MOCKUP 1000025127.png) ──────────────
EXAM_CATEGORIES: list[dict[str, str]] = [
    {"slug": "school", "name": "School Exams", "subtitle": "Class 1 – 12", "icon": "🎓", "tint": "#DBEAFE", "accent": "#1D4ED8"},
    {"slug": "college-entrance", "name": "College Entrance", "subtitle": "UG / PG / JEE / CUET", "icon": "🏛️", "tint": "#F3E8FF", "accent": "#7C3AED"},
    {"slug": "upsc-ssc", "name": "UPSC & SSC", "subtitle": "Central Govt. Jobs", "icon": "🇮🇳", "tint": "#FEF3C7", "accent": "#B45309"},
    {"slug": "railway", "name": "Railway", "subtitle": "RRB / RPF Exams", "icon": "🚆", "tint": "#FFE4E6", "accent": "#BE123C"},
    {"slug": "banking", "name": "Banking", "subtitle": "IBPS / SBI / RBI", "icon": "🏦", "tint": "#DCFCE7", "accent": "#15803D"},
    {"slug": "defence", "name": "Defence", "subtitle": "Army / Navy / Air Force", "icon": "🛡️", "tint": "#D1FAE5", "accent": "#047857"},
    {"slug": "teaching", "name": "Teaching", "subtitle": "CTET / TET / TRE / NET", "icon": "👩‍🏫", "tint": "#EDE9FE", "accent": "#6D28D9"},
    {"slug": "state-exams", "name": "State Exams", "subtitle": "All Indian States", "icon": "🗺️", "tint": "#FFEDD5", "accent": "#C2410C"},
    {"slug": "medical", "name": "Medical", "subtitle": "NEET / Nursing / AIIMS", "icon": "🩺", "tint": "#FEE2E2", "accent": "#DC2626"},
    {"slug": "professional", "name": "Professional", "subtitle": "CA / CS / CMA", "icon": "💼", "tint": "#E0F2FE", "accent": "#0369A1"},
]

# ── STANDARD SUBJECT SETS (RESEARCHED PER SYLLABUS) ──────────────────────────
SCHOOL_CLASSES = [f"Class {i}" for i in range(1, 13)]

SCHOOL_SUBJECTS_BY_LEVEL: dict[str, list[str]] = {
    "primary": ["Mathematics", "English", "Hindi", "Environmental Studies (EVS)", "General Knowledge"],
    "middle": ["Mathematics", "Science", "Social Science", "English", "Hindi", "Sanskrit / Regional Language", "Computer"],
    "secondary_bseb": ["Mathematics", "Science (Physics, Chemistry, Biology)", "Social Science (History, Geography, Civics, Economics)", "Hindi (Godhuli / Varnika)", "English", "Sanskrit / Urdu / Maithili"],
    "secondary_cbse": ["Mathematics", "Science", "Social Science", "English", "Hindi / Sanskrit", "Information Technology"],
    "secondary_state": ["Mathematics", "Science", "Social Science", "English", "Hindi / State Language", "Regional / Second Language"],
    "senior_science": ["Physics", "Chemistry", "Mathematics", "Biology", "English", "Hindi / Computer Science"],
    "senior_commerce": ["Accountancy", "Business Studies", "Economics", "English", "Mathematics / Entrepreneurship"],
    "senior_arts": ["History", "Geography", "Political Science", "Economics", "Sociology / Psychology", "English", "Hindi"],
}

SUBJ_TET_P1 = ["Child Development & Pedagogy (CDP)", "Language I (Hindi / State Language)", "Language II (English / Sanskrit)", "Mathematics", "Environmental Studies (EVS)"]
SUBJ_TET_P2 = ["Child Development & Pedagogy (CDP)", "Language I", "Language II", "Mathematics & Science (or Social Studies)"]
SUBJ_BANKING = ["Quantitative Aptitude", "Reasoning Ability", "English Language", "General / Banking & Financial Awareness", "Computer Knowledge"]
SUBJ_SSC_GEN = ["General Intelligence & Reasoning", "General Awareness", "Quantitative Aptitude", "English Comprehension"]
SUBJ_RAILWAY_GEN = ["Mathematics", "General Intelligence & Reasoning", "General Science", "General Awareness & Current Affairs"]
SUBJ_UPSC_CSE = ["Indian Polity & Governance", "History & Indian National Movement", "Geography", "Indian Economy", "Environment & Ecology", "Science & Technology", "Current Affairs", "CSAT (Aptitude & Comprehension)", "Ethics (GS IV)", "Essay"]
SUBJ_DEFENCE_GEN = ["Mathematics", "English", "General Knowledge & Science", "Reasoning & Military Aptitude"]
SUBJ_PCM = ["Physics", "Chemistry", "Mathematics"]
SUBJ_PCB = ["Physics", "Chemistry", "Biology (Botany & Zoology)"]
SUBJ_MBA = ["Quantitative Aptitude (QA)", "Verbal Ability & Reading Comprehension (VARC)", "Data Interpretation & Logical Reasoning (DILR)"]
SUBJ_LAW = ["English Language", "Current Affairs & GK", "Legal Reasoning", "Logical Reasoning", "Quantitative Techniques"]
SUBJ_DESIGN = ["Creative Ability Test (CAT)", "General Ability Test (GAT)", "Design Aptitude & Visualization", "Sketching & Spatial Reasoning"]


def _e(
    slug: str,
    name: str,
    category: str,
    authority: str,
    states: list[str],
    subjects: list[str],
    badge: str = "",
    accent: str = "#1E4ED8",
    popular: bool = False,
    has_classes: bool = False,
    note: str = "",
) -> dict[str, Any]:
    return {
        "slug": slug,
        "name": name,
        "category": category,
        "authority": authority,
        "states": states,
        "subjects": subjects,
        "badge": badge or name[:4].upper(),
        "accent": accent,
        "popular": popular,
        "has_classes": has_classes,
        "classes": SCHOOL_CLASSES if has_classes else [],
        "logo_url": "",
        "note": note,
    }


# ── COMPLETE RESEARCHED ALL-INDIA EXAM CATALOG ───────────────────────────────
ALL_EXAMS: list[dict[str, Any]] = [
    # 1. SCHOOL BOARDS (CENTRAL + ALL MAJOR STATE BOARDS)
    _e("cbse-board", "CBSE Board (Class 1–12)", "school", "Central Board of Secondary Education", ["ALL"], SCHOOL_SUBJECTS_BY_LEVEL["secondary_cbse"], "CBSE", "#1D4ED8", popular=True, has_classes=True),
    _e("icse-isc", "ICSE / ISC Board (Class 1–12)", "school", "CISCE", ["ALL"], SCHOOL_SUBJECTS_BY_LEVEL["secondary_cbse"], "ICSE", "#2563EB", has_classes=True),
    _e("bihar-board", "Bihar Board (BSEB Class 1–12)", "school", "Bihar School Examination Board", ["BR"], SCHOOL_SUBJECTS_BY_LEVEL["secondary_bseb"], "BSEB", "#1E40AF", popular=True, has_classes=True),
    _e("up-board", "UP Board (UPMSP Class 1–12)", "school", "UP Madhyamik Shiksha Parishad", ["UP"], SCHOOL_SUBJECTS_BY_LEVEL["secondary_state"], "UPMSP", "#B45309", popular=True, has_classes=True),
    _e("mp-board", "MP Board (MPBSE Class 1–12)", "school", "Madhya Pradesh Board of Secondary Education", ["MP"], SCHOOL_SUBJECTS_BY_LEVEL["secondary_state"], "MPBSE", "#047857", has_classes=True),
    _e("maharashtra-board", "Maharashtra Board (MSBSHSE)", "school", "Maharashtra State Board", ["MH"], SCHOOL_SUBJECTS_BY_LEVEL["secondary_state"], "MH", "#C2410C", has_classes=True),
    _e("rajasthan-board", "Rajasthan Board (RBSE)", "school", "Board of Secondary Education Rajasthan", ["RJ"], SCHOOL_SUBJECTS_BY_LEVEL["secondary_state"], "RBSE", "#BE123C", has_classes=True),
    _e("haryana-board", "Haryana Board (HBSE)", "school", "Board of School Education Haryana", ["HR"], SCHOOL_SUBJECTS_BY_LEVEL["secondary_state"], "HBSE", "#1D4ED8", has_classes=True),
    _e("jharkhand-board", "Jharkhand Board (JAC)", "school", "Jharkhand Academic Council", ["JH"], SCHOOL_SUBJECTS_BY_LEVEL["secondary_state"], "JAC", "#0F766E", has_classes=True),
    _e("wb-board", "West Bengal Board (WBBSE/WBCHSE)", "school", "West Bengal Board of Secondary Education", ["WB"], SCHOOL_SUBJECTS_BY_LEVEL["secondary_state"], "WBBSE", "#4338CA", has_classes=True),
    _e("gujarat-board", "Gujarat Board (GSEB)", "school", "Gujarat Secondary Education Board", ["GJ", "DN"], SCHOOL_SUBJECTS_BY_LEVEL["secondary_state"], "GSEB", "#D97706", has_classes=True),
    _e("karnataka-board", "Karnataka Board (KSEAB)", "school", "Karnataka School Examination Board", ["KA"], SCHOOL_SUBJECTS_BY_LEVEL["secondary_state"], "KSEAB", "#B91C1C", has_classes=True),
    _e("kerala-board", "Kerala Board (KBPE / DHSE)", "school", "Kerala Board of Public Examinations", ["KL", "LD"], SCHOOL_SUBJECTS_BY_LEVEL["secondary_state"], "KBPE", "#15803D", has_classes=True),
    _e("tn-board", "Tamil Nadu Board (TNDGE)", "school", "TN Directorate of Govt Examinations", ["TN", "PY"], SCHOOL_SUBJECTS_BY_LEVEL["secondary_state"], "TNDGE", "#7C3AED", has_classes=True),
    _e("odisha-board", "Odisha Board (BSE / CHSE)", "school", "Board of Secondary Education Odisha", ["OR"], SCHOOL_SUBJECTS_BY_LEVEL["secondary_state"], "BSE-O", "#0369A1", has_classes=True),
    _e("punjab-board", "Punjab Board (PSEB)", "school", "Punjab School Education Board", ["PB"], SCHOOL_SUBJECTS_BY_LEVEL["secondary_state"], "PSEB", "#B45309", has_classes=True),
    _e("ap-board", "Andhra Pradesh Board (BSEAP)", "school", "Board of Secondary Education AP", ["AP"], SCHOOL_SUBJECTS_BY_LEVEL["secondary_state"], "BSEAP", "#0284C7", has_classes=True),
    _e("ts-board", "Telangana Board (BSE Telangana)", "school", "Board of Secondary Education Telangana", ["TS"], SCHOOL_SUBJECTS_BY_LEVEL["secondary_state"], "BSETS", "#6D28D9", has_classes=True),
    _e("assam-board", "Assam Board (SEBA / AHSEC)", "school", "Board of Secondary Education Assam", ["AS"], SCHOOL_SUBJECTS_BY_LEVEL["secondary_state"], "SEBA", "#047857", has_classes=True),
    _e("cg-board", "Chhattisgarh Board (CGBSE)", "school", "Chhattisgarh Board of Secondary Education", ["CG"], SCHOOL_SUBJECTS_BY_LEVEL["secondary_state"], "CGBSE", "#0D9488", has_classes=True),
    _e("uk-board", "Uttarakhand Board (UBSE)", "school", "Uttarakhand Board of School Education", ["UK"], SCHOOL_SUBJECTS_BY_LEVEL["secondary_state"], "UBSE", "#1D4ED8", has_classes=True),
    _e("hp-board", "Himachal Board (HPBOSE)", "school", "Himachal Pradesh Board of School Education", ["HP"], SCHOOL_SUBJECTS_BY_LEVEL["secondary_state"], "HPBSE", "#2563EB", has_classes=True),
    _e("jk-board", "J&K Board (JKBOSE)", "school", "J&K Board of School Education", ["JK", "LA"], SCHOOL_SUBJECTS_BY_LEVEL["secondary_state"], "JKBS", "#4F46E5", has_classes=True),

    # 2. DEFENCE & MILITARY EXAMS (13)
    _e("nda", "NDA (National Defence Academy)", "defence", "UPSC", ["ALL"], ["Mathematics", "English", "Physics & Chemistry", "General Studies (History, Geography, Polity, Current Affairs)"], "NDA", "#047857", popular=True),
    _e("cds", "CDS (Combined Defence Services)", "defence", "UPSC", ["ALL"], ["English", "General Knowledge", "Elementary Mathematics"], "CDS", "#065F46"),
    _e("afcat", "AFCAT", "defence", "Indian Air Force", ["ALL"], ["General Awareness", "Verbal Ability in English", "Numerical Ability", "Reasoning & Military Aptitude"], "AFCT", "#0284C7"),
    _e("agniveer-army", "Agniveer Army", "defence", "Indian Army", ["ALL"], ["General Knowledge", "General Science", "Mathematics", "Logical Reasoning"], "ARMY", "#15803D"),
    _e("agniveer-navy", "Agniveer Navy", "defence", "Indian Navy", ["ALL"], ["English", "Science", "Mathematics", "General Awareness"], "NAVY", "#1E3A8A"),
    _e("agniveer-airforce", "Agniveer Air Force", "defence", "Indian Air Force", ["ALL"], ["English", "Physics", "Mathematics", "Reasoning & General Awareness (RAGA)"], "IAF", "#0369A1"),
    _e("navy-ssr", "Indian Navy SSR", "defence", "Indian Navy", ["ALL"], ["English", "Science", "Mathematics", "General Awareness"], "SSR", "#1E40AF"),
    _e("navy-mr", "Indian Navy MR", "defence", "Indian Navy", ["ALL"], ["Science & Mathematics", "General Awareness"], "MR", "#1D4ED8"),
    _e("coast-guard-navik", "Coast Guard Navik (GD / DB)", "defence", "Indian Coast Guard", ["ALL"], ["Mathematics", "Science", "English", "Reasoning", "General Knowledge", "Physics (GD)"], "ICG", "#0E7490"),
    _e("coast-guard-yantrik", "Coast Guard Yantrik", "defence", "Indian Coast Guard", ["ALL"], ["Mathematics", "Science", "English", "Reasoning", "GK", "Electrical / Mechanical / Electronics Engineering"], "YNT", "#0F766E"),
    _e("mns", "Military Nursing Service (MNS)", "defence", "Indian Army (AFMS)", ["ALL"], ["General Intelligence", "General English", "Physics", "Chemistry", "Biology"], "MNS", "#BE123C"),
    _e("territorial-army", "Territorial Army", "defence", "Indian Army (TA)", ["ALL"], ["Reasoning", "Elementary Mathematics", "General Knowledge", "English"], "TA", "#166534"),
    _e("ssb-prep", "SSB Selection Preparation", "defence", "Services Selection Board", ["ALL"], ["OIR (Verbal & Non-Verbal Reasoning)", "PPDT & TAT/WAT/SRT Psychology", "GTO Group Tasks & Lecturette", "Personal Interview & Current Affairs"], "SSB", "#047857"),

    # 3. RAILWAY EXAMS (10)
    _e("rrb-ntpc-grad", "RRB NTPC Graduate", "railway", "Railway Recruitment Board", ["ALL"], ["Mathematics", "General Intelligence & Reasoning", "General Awareness"], "NTPC", "#BE123C", popular=True),
    _e("rrb-ntpc-ug", "RRB NTPC Undergraduate", "railway", "Railway Recruitment Board", ["ALL"], ["Mathematics", "General Intelligence & Reasoning", "General Awareness"], "NTPC", "#E11D48"),
    _e("rrb-group-d", "RRB Group D", "railway", "Railway Recruitment Board", ["ALL"], SUBJ_RAILWAY_GEN, "GRPD", "#9F1239", popular=True),
    _e("rrb-alp", "RRB ALP (Assistant Loco Pilot)", "railway", "Railway Recruitment Board", ["ALL"], ["Mathematics", "Mental Ability", "General Science", "General Awareness", "Basic Science & Engineering", "Relevant Trade"], "ALP", "#B91C1C"),
    _e("rrb-technician", "RRB Technician", "railway", "Railway Recruitment Board", ["ALL"], ["Mathematics", "General Intelligence & Reasoning", "General Science", "General Awareness", "Basic Science & Engineering"], "TECH", "#DC2626"),
    _e("rrb-je", "RRB JE (Junior Engineer)", "railway", "Railway Recruitment Board", ["ALL"], ["Mathematics", "General Intelligence & Reasoning", "General Awareness", "General Science", "Technical Abilities (Civil / Mech / Elec / ECE / CS)"], "RRBJE", "#991B1B"),
    _e("rrb-paramedical", "RRB Paramedical", "railway", "Railway Recruitment Board", ["ALL"], ["Professional Ability (Nursing / Pharmacy / Lab)", "General Awareness", "General Arithmetic & Reasoning", "General Science"], "PARA", "#BE185D"),
    _e("rrb-mi", "RRB Ministerial & Isolated Categories", "railway", "Railway Recruitment Board", ["ALL"], ["Professional Ability", "General Awareness", "General Intelligence & Reasoning", "Mathematics", "General Science"], "RRBM", "#881337"),
    _e("rpf-constable", "RPF Constable", "railway", "Railway Protection Force", ["ALL"], ["General Awareness", "Arithmetic", "General Intelligence & Reasoning"], "RPFC", "#B91C1C"),
    _e("rpf-si", "RPF SI (Sub-Inspector)", "railway", "Railway Protection Force", ["ALL"], ["General Awareness", "Arithmetic", "General Intelligence & Reasoning"], "RPFS", "#991B1B"),

    # 4. TEACHING & EDUCATION EXAMS (20)
    _e("ctet-p1", "CTET Paper 1 (Classes 1–5)", "teaching", "CBSE", ["ALL"], SUBJ_TET_P1, "CTET", "#6D28D9", popular=True),
    _e("ctet-p2", "CTET Paper 2 (Classes 6–8)", "teaching", "CBSE", ["ALL"], SUBJ_TET_P2, "CTET", "#7C3AED"),
    _e("uptet", "UPTET (Uttar Pradesh TET)", "teaching", "UPBEB", ["UP"], SUBJ_TET_P1 + ["Maths & Science / Social Studies (Paper 2)"], "UPT", "#7C3AED"),
    _e("btet", "BTET (Bihar TET)", "teaching", "BSEB", ["BR"], SUBJ_TET_P1 + ["Maths & Science / Social Studies (Paper 2)"], "BTET", "#6D28D9"),
    _e("bihar-stet", "Bihar STET", "teaching", "BSEB", ["BR"], ["Specific Subject (Paper I / II)", "Art of Teaching", "General Knowledge & Reasoning", "Environmental Science & Mathematical Aptitude"], "STET", "#5B21B6", popular=True),
    _e("bihar-tre", "Bihar TRE (BPSC Teacher)", "teaching", "BPSC", ["BR"], ["Language Qualifying (Hindi/English/Urdu)", "General Studies", "Subject Concerned (PRT / TGT / PGT)"], "TRE", "#4C1D95", popular=True),
    _e("reet", "REET (Rajasthan Eligibility Exam)", "teaching", "RBSE", ["RJ"], SUBJ_TET_P1 + ["Rajasthan GK & Subject Paper (Level 2)"], "REET", "#9333EA"),
    _e("htet", "HTET (Haryana TET)", "teaching", "HBSE", ["HR"], ["Child Development & Pedagogy", "Hindi & English", "Quantitative Aptitude, Reasoning & Haryana GK", "EVS / Specific Subject"], "HTET", "#6D28D9"),
    _e("mptet", "MPTET (Madhya Pradesh TET)", "teaching", "MPESB", ["MP"], SUBJ_TET_P1 + ["Subject Concerned (Varg 1/2)"], "MPT", "#7E22CE"),
    _e("maha-tet", "MAHA TET (Maharashtra TET)", "teaching", "MSCE Pune", ["MH"], SUBJ_TET_P1 + ["Marathi / Hindi / English & Paper 2 Subject"], "MTET", "#6B21A8"),
    _e("ktet", "KTET (Kerala TET)", "teaching", "Pareeksha Bhavan Kerala", ["KL"], ["Child Development & Pedagogy", "Malayalam / Regional Language", "English", "EVS / Mathematics / Category Subject"], "KTET", "#581C87"),
    _e("tntet", "TNTET (Tamil Nadu TET)", "teaching", "TRB Tamil Nadu", ["TN"], ["Child Development & Pedagogy", "Tamil", "English", "Mathematics & EVS / Science / Social Science"], "TNT", "#7C3AED"),
    _e("otet", "OTET (Odisha TET)", "teaching", "BSE Odisha", ["OR"], ["Child Development & Pedagogy", "Odia / Language I", "English", "Mathematics & EVS / Optional Subject"], "OTET", "#6D28D9"),
    _e("pstet", "PSTET (Punjab State TET)", "teaching", "PSEB", ["PB"], ["Child Development & Pedagogy", "Punjabi", "English", "Mathematics & EVS / Social Studies"], "PST", "#5B21B6"),
    _e("kvs-recruitment", "KVS Recruitment (PRT / TGT / PGT)", "teaching", "Kendriya Vidyalaya Sangathan", ["ALL"], ["General English & Hindi", "GK & Current Affairs", "Reasoning & Computer Literacy", "Perspectives on Education & Leadership", "Subject Concerned"], "KVS", "#4F46E5"),
    _e("nvs-recruitment", "NVS Recruitment (TGT / PGT)", "teaching", "Navodaya Vidyalaya Samiti", ["ALL"], ["General Awareness", "Reasoning Ability", "Knowledge of ICT", "Teaching Aptitude", "Domain Subject", "Language Competency"], "NVS", "#4338CA"),
    _e("dsssb-teacher", "DSSSB Teacher (PRT / TGT / PGT)", "teaching", "DSSSB Delhi", ["DL"], ["General Awareness", "General Intelligence & Reasoning", "Arithmetical & Numerical Ability", "Hindi & English", "Teaching Methodology / Subject Concerned"], "DSSB", "#3730A3"),
    _e("emrs-recruitment", "EMRS Recruitment (TGT / PGT)", "teaching", "NESTS (Ministry of Tribal Affairs)", ["ALL"], ["General Awareness", "Reasoning", "Knowledge of ICT", "Teaching Aptitude", "Domain Knowledge", "NEP 2020 & Language Competency"], "EMRS", "#6D28D9"),
    _e("ugc-net", "UGC NET", "teaching", "NTA", ["ALL"], ["Paper 1: Teaching & Research Aptitude", "Paper 1: Comprehension, Communication & Reasoning", "Paper 1: Data Interpretation, ICT, People & Environment, Higher Education", "Paper 2: Subject Specific"], "NET", "#4C1D95", popular=True),
    _e("csir-net", "CSIR NET", "teaching", "NTA / CSIR", ["ALL"], ["Part A: General Aptitude", "Chemical Sciences", "Earth, Atmospheric, Ocean & Planetary Sciences", "Life Sciences", "Mathematical Sciences", "Physical Sciences"], "CSIR", "#5B21B6"),

    # 5. BANKING & FINANCE EXAMS (18 — aligned with IBPS Official Calendar)
    _e("ibps-po", "IBPS PO", "banking", "IBPS", ["ALL"], SUBJ_BANKING, "IBPS", "#15803D", popular=True, note="Aligned with IBPS official examination calendar."),
    _e("ibps-clerk", "IBPS Clerk / CSA", "banking", "IBPS", ["ALL"], SUBJ_BANKING, "CSA", "#16A34A", note="Aligned with IBPS official examination calendar."),
    _e("ibps-so", "IBPS SO (Specialist Officer)", "banking", "IBPS", ["ALL"], ["English Language", "Reasoning", "Quantitative Aptitude / General Awareness", "Professional Knowledge (IT / Agri / Law / HR / Marketing / Rajbhasha)"], "SO", "#166534"),
    _e("ibps-rrb-po", "IBPS RRB PO (Officer Scale I)", "banking", "IBPS", ["ALL"], ["Reasoning", "Quantitative Aptitude", "General Awareness", "English / Hindi Language", "Computer Knowledge"], "RRBP", "#047857"),
    _e("ibps-rrb-clerk", "IBPS RRB Clerk (Office Assistant)", "banking", "IBPS", ["ALL"], ["Reasoning", "Numerical Ability", "General Awareness", "English / Hindi Language", "Computer Knowledge"], "RRBC", "#059669"),
    _e("sbi-po", "SBI PO", "banking", "State Bank of India", ["ALL"], SUBJ_BANKING + ["Descriptive Essay & Letter Writing"], "SBI", "#1D4ED8", popular=True),
    _e("sbi-clerk", "SBI Clerk (Junior Associate)", "banking", "State Bank of India", ["ALL"], SUBJ_BANKING, "SBIC", "#2563EB"),
    _e("sbi-so", "SBI SO (Specialist Cadre)", "banking", "State Bank of India", ["ALL"], ["Reasoning", "Quantitative Aptitude", "English", "Professional Knowledge"], "SBIS", "#1E40AF"),
    _e("rbi-grade-b", "RBI Grade B", "banking", "Reserve Bank of India", ["ALL"], ["General Awareness", "English", "Quantitative Aptitude", "Reasoning", "Economic & Social Issues (ESI)", "Finance & Management (FM)"], "RBI", "#0F766E"),
    _e("rbi-assistant", "RBI Assistant", "banking", "Reserve Bank of India", ["ALL"], SUBJ_BANKING, "RBIA", "#115E59"),
    _e("nabard-grade-ab", "NABARD Grade A / B", "banking", "NABARD", ["ALL"], ["Reasoning", "English", "Computer Knowledge", "Quantitative Aptitude", "Decision Making", "General Awareness", "Economic & Social Issues (ESI)", "Agriculture & Rural Development (ARD)"], "NBRD", "#15803D"),
    _e("sebi-grade-a", "SEBI Grade A", "banking", "SEBI", ["ALL"], ["General Awareness", "English", "Quantitative Aptitude", "Reasoning", "Commerce & Accountancy", "Management, Finance, Costing, Companies Act & Economics"], "SEBI", "#1E3A8A"),
    _e("irdai-am", "IRDAI Assistant Manager", "banking", "IRDAI", ["ALL"], ["Reasoning", "English", "General Awareness", "Quantitative Aptitude", "Economic & Social Issues Impacting Insurance", "Insurance & Management"], "IRDA", "#0369A1"),
    _e("lic-aao", "LIC AAO", "banking", "LIC of India", ["ALL"], ["Reasoning Ability", "Quantitative Aptitude", "English Language", "General Knowledge & Current Affairs", "Insurance & Financial Market Awareness"], "LIC", "#0284C7"),
    _e("lic-ado", "LIC ADO", "banking", "LIC of India", ["ALL"], ["Reasoning & Numerical Ability", "General Knowledge, Current Affairs & English", "Insurance & Financial Marketing Awareness"], "ADO", "#0369A1"),
    _e("lic-assistant", "LIC Assistant", "banking", "LIC of India", ["ALL"], ["Numerical Ability", "Reasoning Ability", "English / Hindi Language", "General / Financial Awareness"], "LICA", "#075985"),
    _e("niacl-ao", "NIACL AO", "banking", "New India Assurance", ["ALL"], ["English Language", "Reasoning Ability", "Quantitative Aptitude", "General Awareness", "Descriptive Test"], "NIAC", "#1E40AF"),
    _e("gic-am", "GIC Assistant Manager", "banking", "GIC Re", ["ALL"], ["Higher Order Reasoning", "English Language", "General Awareness", "Numerical Ability & Computer Literacy", "Descriptive English"], "GIC", "#1D4ED8"),

    # 6. SSC – CENTRAL GOVERNMENT JOBS (12)
    _e("ssc-cgl", "SSC CGL", "upsc-ssc", "Staff Selection Commission", ["ALL"], SUBJ_SSC_GEN + ["Computer Knowledge"], "CGL", "#B45309", popular=True),
    _e("ssc-chsl", "SSC CHSL", "upsc-ssc", "Staff Selection Commission", ["ALL"], SUBJ_SSC_GEN + ["Computer Knowledge"], "CHSL", "#D97706"),
    _e("ssc-mts", "SSC MTS", "upsc-ssc", "Staff Selection Commission", ["ALL"], ["Numerical & Mathematical Ability", "Reasoning Ability & Problem Solving", "General Awareness", "English Language & Comprehension"], "MTS", "#CA8A04"),
    _e("ssc-gd", "SSC GD Constable", "upsc-ssc", "Staff Selection Commission", ["ALL"], ["General Intelligence & Reasoning", "General Knowledge & Awareness", "Elementary Mathematics", "English / Hindi"], "GD", "#A16207", popular=True),
    _e("ssc-cpo", "SSC CPO (SI in Delhi Police & CAPF)", "upsc-ssc", "Staff Selection Commission", ["ALL"], SUBJ_SSC_GEN, "CPO", "#92400E"),
    _e("ssc-je", "SSC JE (Junior Engineer)", "upsc-ssc", "Staff Selection Commission", ["ALL"], ["General Intelligence & Reasoning", "General Awareness", "General Engineering (Civil / Electrical / Mechanical)"], "JE", "#B45309"),
    _e("ssc-steno", "SSC Stenographer (Grade C & D)", "upsc-ssc", "Staff Selection Commission", ["ALL"], ["General Intelligence & Reasoning", "General Awareness", "English Language & Comprehension"], "STNO", "#D97706"),
    _e("ssc-selection-post", "SSC Selection Post", "upsc-ssc", "Staff Selection Commission", ["ALL"], SUBJ_SSC_GEN, "POST", "#B45309"),
    _e("ssc-jht", "SSC JHT (Junior Hindi Translator)", "upsc-ssc", "Staff Selection Commission", ["ALL"], ["General Hindi", "General English", "Translation & Essay"], "JHT", "#92400E"),
    _e("ssc-dp-constable", "SSC Delhi Police Constable", "upsc-ssc", "SSC / Delhi Police", ["DL", "ALL"], ["General Knowledge & Current Affairs", "Reasoning", "Numerical Ability", "Computer Fundamentals"], "DPC", "#1E3A8A"),
    _e("ssc-dp-hc", "SSC Delhi Police Head Constable", "upsc-ssc", "SSC / Delhi Police", ["DL", "ALL"], ["General Awareness", "Quantitative Aptitude", "General Intelligence", "English Language", "Computer Fundamentals"], "DPHC", "#1E40AF"),
    _e("ssc-departmental", "SSC Departmental Exam", "upsc-ssc", "Staff Selection Commission", ["ALL"], ["General Awareness", "Reasoning & Aptitude", "English / Hindi", "Office Procedure & Service Rules"], "DEPT", "#78350F"),

    # 7. UPSC – NATIONAL GOVERNMENT EXAMS (11 — NDA/CDS cross-listed in Defence too)
    _e("upsc-cse", "UPSC Civil Services (IAS, IPS, IFS)", "upsc-ssc", "UPSC", ["ALL"], SUBJ_UPSC_CSE, "UPSC", "#1E3A8A", popular=True),
    _e("upsc-ifos", "UPSC Indian Forest Service (IFoS)", "upsc-ssc", "UPSC", ["ALL"], ["Prelims GS & CSAT", "General English", "General Knowledge", "Optional Science / Forestry Subjects"], "IFoS", "#166534"),
    _e("upsc-ese", "UPSC Engineering Services (ESE)", "upsc-ssc", "UPSC", ["ALL"], ["General Studies & Engineering Aptitude", "Civil / Mechanical / Electrical / Electronics & Telecom Engineering"], "ESE", "#1D4ED8"),
    _e("upsc-capf-ac", "UPSC CAPF Assistant Commandant", "upsc-ssc", "UPSC", ["ALL"], ["General Ability & Intelligence", "General Studies, Essay & Comprehension"], "CAPF", "#047857"),
    _e("upsc-cms", "UPSC Combined Medical Services (CMS)", "upsc-ssc", "UPSC", ["ALL"], ["General Medicine & Paediatrics", "Surgery, Gynaecology & Obstetrics", "Preventive & Social Medicine"], "CMS", "#DC2626"),
    _e("upsc-ies", "UPSC Indian Economic Service (IES)", "upsc-ssc", "UPSC", ["ALL"], ["General English", "General Studies", "General Economics I, II & III", "Indian Economics"], "IES", "#0F766E"),
    _e("upsc-iss", "UPSC Indian Statistical Service (ISS)", "upsc-ssc", "UPSC", ["ALL"], ["General English", "General Studies", "Statistics I, II, III & IV"], "ISS", "#0369A1"),
    _e("upsc-geoscientist", "UPSC Combined Geo-Scientist", "upsc-ssc", "UPSC", ["ALL"], ["General Studies", "Geology / Geophysics / Chemistry / Hydrogeology"], "GEO", "#4F46E5"),
    _e("capf-recruitment", "CAPF Recruitment Exams (BSF/CRPF/CISF/ITBP/SSB)", "upsc-ssc", "MHA / CAPF", ["ALL"], ["General Intelligence & Reasoning", "General Knowledge", "Elementary Mathematics", "English / Hindi"], "CAPF", "#065F46"),

    # 8. MEDICAL & NURSING EXAMS (11)
    _e("neet-ug", "NEET UG", "medical", "NTA", ["ALL"], SUBJ_PCB, "NEET", "#DC2626", popular=True),
    _e("neet-pg", "NEET PG", "medical", "NBEMS", ["ALL"], ["Pre-Clinical (Anatomy, Physiology, Biochemistry)", "Para-Clinical (Pathology, Pharmacology, Microbiology, Forensic, PSM)", "Clinical (Medicine, Surgery, OBG, Paediatrics, Ortho, ENT, Ophthal)"], "NPG", "#B91C1C"),
    _e("ini-cet", "INI CET (AIIMS / JIPMER / PGIMER)", "medical", "AIIMS New Delhi", ["ALL"], ["Pre-Clinical Subjects", "Para-Clinical Subjects", "Clinical Subjects"], "INIC", "#991B1B"),
    _e("aiims-nursing", "AIIMS Nursing (B.Sc / M.Sc)", "medical", "AIIMS New Delhi", ["ALL"], ["Physics", "Chemistry", "Biology", "General Knowledge"], "AIMS", "#E11D48"),
    _e("jipmer-admissions", "JIPMER Medical / Allied Health Admissions", "medical", "JIPMER / NTA", ["ALL", "PY"], SUBJ_PCB + ["English & Logical Reasoning (Allied Health)"], "JIPM", "#BE123C"),
    _e("neet-mds", "NEET MDS", "medical", "NBEMS", ["ALL"], ["General Anatomy, Physiology, Biochemistry", "Dental Anatomy & Oral Pathology", "Prosthodontics, Orthodontics, Periodontology, Oral Surgery, Endodontics"], "MDS", "#DC2626"),
    _e("aiapget", "AIAPGET (Ayurveda / Homeopathy / Unani / Siddha)", "medical", "NTA", ["ALL"], ["BAMS / BHMS / BUMS / BSMS Core Syllabus", "Clinical & Samhita / Materia Medica"], "AYSH", "#15803D"),
    _e("nursing-entrance", "State & Central Nursing Entrance Exams", "medical", "State Health Universities / INC", ["ALL"], ["Physics", "Chemistry", "Biology", "Nursing Aptitude", "English & GK"], "NURS", "#E11D48"),
    _e("state-paramedical", "State Paramedical Entrance Exams (BCECE / UP / MP)", "medical", "State Entrance Boards", ["ALL", "BR", "UP", "MP"], ["Physics", "Chemistry", "Biology / Mathematics", "Hindi & English", "General Knowledge"], "PMED", "#BE185D"),
    _e("veterinary-entrance", "Veterinary Entrance Exams (AIPVT / State)", "medical", "VCI / State Universities", ["ALL"], SUBJ_PCB, "VET", "#047857"),
    _e("pharmacy-entrance", "Pharmacy Entrance Exams (GPAT / State B.Pharm)", "medical", "NBEMS / State Boards", ["ALL"], ["Pharmaceutics", "Pharmaceutical Chemistry", "Pharmacology", "Pharmacognosy", "Physics & Chemistry (UG)"], "PHRM", "#0284C7"),

    # 9. ENGINEERING & TECHNICAL EXAMS (17)
    _e("jee-main", "JEE Main", "college-entrance", "NTA", ["ALL"], SUBJ_PCM, "JEE", "#1D4ED8", popular=True),
    _e("jee-advanced", "JEE Advanced", "college-entrance", "IITs (JAB)", ["ALL"], SUBJ_PCM, "JADV", "#1E3A8A"),
    _e("jee-paper-2", "JEE Paper 2 (B.Arch / B.Planning)", "college-entrance", "NTA", ["ALL"], ["Mathematics", "Aptitude Test", "Drawing Test (B.Arch) / Planning Questions (B.Planning)"], "ARCH", "#2563EB"),
    _e("bitsat", "BITSAT", "college-entrance", "BITS Pilani", ["ALL"], SUBJ_PCM + ["English Proficiency", "Logical Reasoning"], "BITS", "#0369A1"),
    _e("viteee", "VITEEE", "college-entrance", "VIT", ["ALL"], SUBJ_PCM + ["English", "Aptitude"], "VIT", "#4F46E5"),
    _e("srmjeee", "SRMJEEE", "college-entrance", "SRMIST", ["ALL"], SUBJ_PCM + ["English", "Aptitude"], "SRM", "#0284C7"),
    _e("comedk", "COMEDK UGET", "college-entrance", "COMEDK Karnataka", ["KA", "ALL"], SUBJ_PCM, "CMDK", "#7C3AED"),
    _e("nata", "NATA (Architecture)", "college-entrance", "Council of Architecture", ["ALL"], ["Drawing & Composition", "Visual Reasoning & Logical Derivation", "Architectural Awareness & General Aptitude"], "NATA", "#C2410C"),
    _e("wbjee", "WBJEE", "college-entrance", "WBJEEB", ["WB"], SUBJ_PCM, "WBJE", "#4338CA"),
    _e("mht-cet", "MHT CET", "college-entrance", "State CET Cell Maharashtra", ["MH"], ["Physics", "Chemistry", "Mathematics (PCM) / Biology (PCB)"], "MHTC", "#C2410C"),
    _e("kcet", "KCET", "college-entrance", "KEA Karnataka", ["KA"], ["Physics", "Chemistry", "Mathematics / Biology"], "KCET", "#B91C1C"),
    _e("ap-eapcet", "AP EAPCET", "college-entrance", "APSCHE", ["AP"], ["Physics", "Chemistry", "Mathematics / Biology"], "APEC", "#0284C7"),
    _e("ts-eapcet", "TS EAPCET", "college-entrance", "TGCHE", ["TS"], ["Physics", "Chemistry", "Mathematics / Biology"], "TSEC", "#6D28D9"),
    _e("keam", "KEAM", "college-entrance", "CEE Kerala", ["KL"], SUBJ_PCM, "KEAM", "#15803D"),
    _e("gujcet", "GUJCET", "college-entrance", "GSEB", ["GJ"], ["Physics", "Chemistry", "Mathematics / Biology"], "GUJC", "#D97706"),
    _e("ojee", "OJEE", "college-entrance", "OJEE Odisha", ["OR"], ["Physics", "Chemistry", "Mathematics / Biology", "Aptitude (MBA/MCA)"], "OJEE", "#0369A1"),
    _e("uptac", "UPTAC (UP Technical Admissions)", "college-entrance", "AKTU Uttar Pradesh", ["UP"], SUBJ_PCM + ["CUET / General Aptitude (Non-BTech)"], "UPTC", "#B45309"),

    # 10. UNIVERSITY, HIGHER-ED, MANAGEMENT, LAW & DESIGN (19 unique — UGC/CSIR NET in Teaching)
    _e("cuet-ug", "CUET UG", "college-entrance", "NTA", ["ALL"], ["Section IA/IB: Languages", "Section II: Domain Subjects (NCERT Class 12)", "Section III: General Test (GK, Reasoning, Quantitative)"], "CUET", "#7C3AED", popular=True),
    _e("cuet-pg", "CUET PG", "college-entrance", "NTA", ["ALL"], ["Domain-Specific PG Subject Paper"], "CPG", "#6D28D9"),
    _e("iit-jam", "IIT JAM", "college-entrance", "IITs", ["ALL"], ["Physics", "Chemistry", "Mathematics", "Biotechnology", "Economics", "Geology", "Mathematical Statistics"], "JAM", "#1E40AF"),
    _e("gate", "GATE", "college-entrance", "IISc / IITs", ["ALL"], ["General Aptitude", "Engineering Mathematics", "Core Branch Paper (CS/DA/EC/EE/ME/CE/IN/CH)"], "GATE", "#1D4ED8", popular=True),
    _e("jest", "JEST", "college-entrance", "SERB / Participating Institutes", ["ALL"], ["Physics", "Theoretical Computer Science"], "JEST", "#4338CA"),
    _e("cat", "CAT (IIMs / MBA)", "college-entrance", "IIMs", ["ALL"], SUBJ_MBA, "CAT", "#7C3AED", popular=True),
    _e("xat", "XAT", "college-entrance", "XLRI", ["ALL"], SUBJ_MBA + ["Decision Making", "General Knowledge"], "XAT", "#6D28D9"),
    _e("mat", "MAT", "college-entrance", "AIMA", ["ALL"], ["Language Comprehension", "Mathematical Skills", "Data Analysis & Sufficiency", "Intelligence & Critical Reasoning", "Economic & Business Environment"], "MAT", "#9333EA"),
    _e("cmat", "CMAT", "college-entrance", "NTA", ["ALL"], ["Quantitative Techniques & DI", "Logical Reasoning", "Language Comprehension", "General Awareness", "Innovation & Entrepreneurship"], "CMAT", "#7E22CE"),
    _e("atma", "ATMA", "college-entrance", "AIMS", ["ALL"], ["Analytical Reasoning", "Verbal Skills", "Quantitative Skills"], "ATMA", "#6B21A8"),
    _e("snap", "SNAP", "college-entrance", "SIU (Symbiosis)", ["ALL"], ["General English", "Analytical & Logical Reasoning", "Quantitative, DI & DS"], "SNAP", "#BE123C"),
    _e("nmat", "NMAT", "college-entrance", "GMAC", ["ALL"], ["Language Skills", "Quantitative Skills", "Logical Reasoning"], "NMAT", "#4F46E5"),
    _e("jipmat", "JIPMAT", "college-entrance", "NTA (IIM Bodh Gaya / Jammu)", ["ALL"], ["Quantitative Aptitude", "Data Interpretation & Logical Reasoning", "Verbal Ability & Reading Comprehension"], "JIPM", "#0284C7"),
    _e("clat", "CLAT (Law)", "college-entrance", "Consortium of NLUs", ["ALL"], SUBJ_LAW, "CLAT", "#1E3A8A"),
    _e("ailet", "AILET (NLU Delhi)", "college-entrance", "NLU Delhi", ["ALL", "DL"], ["English Language", "Current Affairs & General Knowledge", "Logical Reasoning"], "AILT", "#1E40AF"),
    _e("lsat-india", "LSAT—India (where applicable)", "college-entrance", "LSAC", ["ALL"], ["Analytical Reasoning", "Logical Reasoning", "Reading Comprehension"], "LSAT", "#3730A3"),
    _e("nift", "NIFT Entrance Exam", "college-entrance", "NTA / NIFT", ["ALL"], SUBJ_DESIGN, "NIFT", "#DB2777"),
    _e("nid-dat", "NID DAT", "college-entrance", "National Institute of Design", ["ALL"], SUBJ_DESIGN, "NID", "#E11D48"),
    _e("uceed", "UCEED", "college-entrance", "IIT Bombay", ["ALL"], ["Visualization & Spatial Ability", "Practical & Scientific Knowledge", "Observation & Design Sensitivity", "Analytical & Logical Reasoning", "Drawing"], "UCED", "#7C3AED"),

    # 11. STATE EXAMS (STATE PSC + STATE POLICE — STATE-SCOPED)
    _e("bpsc", "BPSC CCE (Bihar PCS)", "state-exams", "Bihar Public Service Commission", ["BR"], ["History (Bihar & India)", "Geography", "Indian Polity", "Indian & Bihar Economy", "General Science", "Bihar Special & Current Affairs", "General Mental Ability"], "BPSC", "#1E40AF", popular=True),
    _e("bihar-police", "Bihar Police (Constable / SI)", "state-exams", "CSBC / BPSSC", ["BR"], ["General Knowledge & Current Affairs", "Bihar Special GK", "General Science", "Hindi & English", "Mathematics & Reasoning"], "BPOL", "#1D4ED8", popular=True),
    _e("uppsc", "UPPSC PCS", "state-exams", "UP Public Service Commission", ["UP"], ["Indian History & UP Special", "Geography", "Indian Polity", "Economy & Social Development", "Environment & Science", "CSAT"], "UPPC", "#B45309", popular=True),
    _e("up-police", "UP Police (Constable / SI)", "state-exams", "UPPRPB", ["UP"], ["General Knowledge & UP Special", "General Hindi", "Numerical & Mental Ability", "Reasoning & IQ"], "UPP", "#C2410C", popular=True),
    _e("mppsc", "MPPSC State Services", "state-exams", "MP Public Service Commission", ["MP"], ["MP History, Culture & Geography", "Indian Polity & Economy", "Science & Environment", "ICT & Current Affairs", "CSAT"], "MPPC", "#047857"),
    _e("mpsc", "MPSC Rajyaseva", "state-exams", "Maharashtra PSC", ["MH"], ["Maharashtra & Indian History/Geography", "Polity & Governance", "Economy", "Environment & Science", "CSAT"], "MPSC", "#C2410C"),
    _e("rpsc-ras", "RPSC RAS", "state-exams", "Rajasthan PSC", ["RJ"], ["Rajasthan History, Art, Culture & Geography", "Indian Polity & Economy", "Science & Technology", "Reasoning & Current Affairs"], "RAS", "#BE123C"),
    _e("hpsc-hcs", "HPSC HCS", "state-exams", "Haryana PSC", ["HR"], ["General Studies & Haryana GK", "CSAT"], "HCS", "#1D4ED8"),
    _e("jpsc", "JPSC Combined Civil Services", "state-exams", "Jharkhand PSC", ["JH"], ["General Studies Paper I (India)", "General Studies Paper II (Jharkhand Special)"], "JPSC", "#0F766E"),
    _e("wbcs", "WBCS (West Bengal Civil Service)", "state-exams", "WBPSC", ["WB"], ["English", "General Science", "Current Events", "History & Geography of India & West Bengal", "Indian Polity & Economy", "Mental Ability"], "WBCS", "#4338CA"),
    _e("gpsc", "GPSC Class 1 & 2", "state-exams", "Gujarat PSC", ["GJ"], ["History & Cultural Heritage (Gujarat & India)", "Polity", "Geography", "Economy", "Science & Reasoning"], "GPSC", "#D97706"),
    _e("tnpsc", "TNPSC Group 1 / 2 / 4", "state-exams", "TNPSC", ["TN"], ["General Studies", "Tamil Eligibility & Scoring", "Aptitude & Mental Ability", "Unit 8 & 9 Tamil Nadu History & Admin"], "TNPS", "#7C3AED"),
    _e("kpsc-kas", "KPSC KAS", "state-exams", "Karnataka PSC", ["KA"], ["General Studies & Karnataka Special", "Humanities, Science & Mental Ability"], "KAS", "#B91C1C"),
    _e("opsc-oas", "OPSC OAS", "state-exams", "Odisha PSC", ["OR"], ["General Studies & Odisha Special", "CSAT"], "OAS", "#0369A1"),
    _e("ppsc-pcs", "PPSC PCS", "state-exams", "Punjab PSC", ["PB"], ["General Studies & Punjab Special", "CSAT"], "PPSC", "#B45309"),
    _e("appsc", "APPSC Group 1 / 2", "state-exams", "Andhra Pradesh PSC", ["AP"], ["History & AP History", "Polity", "Economy", "Geography", "Science & Mental Ability"], "APPC", "#0284C7"),
    _e("tspsc", "TSPSC Group 1 / 2", "state-exams", "Telangana PSC", ["TS"], ["Telangana Movement & State Formation", "General Studies", "Mental Ability"], "TSPC", "#6D28D9"),
    _e("cgpsc", "CGPSC State Services", "state-exams", "Chhattisgarh PSC", ["CG"], ["General Studies & Chhattisgarh Special", "Aptitude Test"], "CGPC", "#0D9488"),
    _e("ukpsc", "UKPSC PCS", "state-exams", "Uttarakhand PSC", ["UK"], ["General Studies & Uttarakhand Special", "General Aptitude"], "UKPC", "#1D4ED8"),
    _e("apsc", "APSC CCE (Assam)", "state-exams", "Assam PSC", ["AS"], ["General Studies & Assam Special", "CSAT"], "APSC", "#047857"),

    # 12. PROFESSIONAL EXAMS (3)
    _e("icai-ca", "CA (Foundation / Inter / Final)", "professional", "ICAI", ["ALL"], ["Accounting", "Business Laws", "Quantitative Aptitude", "Business Economics", "Taxation & Auditing (Inter/Final)"], "CA", "#0369A1", popular=True),
    _e("icsi-cs", "CS (CSEET / Executive / Professional)", "professional", "ICSI", ["ALL"], ["Business Communication", "Legal Aptitude & Logical Reasoning", "Economic & Business Environment", "Company Law & Corporate Governance"], "CS", "#0284C7"),
    _e("icmai-cma", "CMA (Foundation / Inter / Final)", "professional", "ICMAI", ["ALL"], ["Business Laws & Ethics", "Financial & Cost Accounting", "Business Mathematics & Statistics", "Management Accounting & Taxation"], "CMA", "#075985"),
]

EXAM_BY_SLUG = {ex["slug"]: ex for ex in ALL_EXAMS}


def filter_catalog(state_code: str = "", category: str = "", query: str = "") -> dict[str, Any]:
    """Filter the All-India exam catalog strictly by State, Category, and Search query."""
    st = (state_code or "").strip().upper()
    cat = (category or "").strip().lower()
    q = (query or "").strip().lower()

    results = []
    for ex in ALL_EXAMS:
        if cat and ex["category"] != cat:
            continue
        if st and st != "ALL":
            # Include state-specific exams for this state + All-India exams (unless category == state-exams)
            if cat == "state-exams":
                if st not in ex["states"]:
                    continue
            else:
                if st not in ex["states"] and "ALL" not in ex["states"]:
                    continue
        if q:
            hay = f"{ex['name']} {ex['authority']} {ex['category']} {ex['slug']} {' '.join(ex['subjects'])}".lower()
            if q not in hay:
                continue
        results.append(ex)

    # Sort state-specific matches first when a state is selected
    if st and st != "ALL":
        results.sort(key=lambda item: (0 if st in item["states"] else 1, 0 if item["popular"] else 1, item["name"]))
    else:
        results.sort(key=lambda item: (0 if item["popular"] else 1, item["name"]))

    popular = [e for e in results if e["popular"]][:10]
    if not popular:
        popular = results[:8]

    return {
        "states": INDIAN_STATES,
        "categories": EXAM_CATEGORIES,
        "selected_state": STATE_BY_CODE.get(st or "ALL", INDIAN_STATES[0]),
        "total_exams": len(results),
        "exams": results,
        "popular_exams": popular,
    }


def get_subjects_for_selection(exam_slug: str, class_level: str = "", stream: str = "") -> dict[str, Any]:
    """Return ONLY the real researched subjects for the exact Exam + Class + Stream."""
    ex = EXAM_BY_SLUG.get((exam_slug or "").strip().lower())
    if not ex:
        return {"exam_slug": exam_slug, "exam_name": exam_slug, "subjects": [], "has_classes": False, "classes": []}

    subjects = list(ex["subjects"])
    cls = (class_level or "").strip()
    stm = (stream or "").strip().lower()

    if ex["has_classes"] and cls:
        num = 0
        for tok in cls.split():
            if tok.isdigit():
                num = int(tok)
                break
        if 1 <= num <= 5:
            subjects = list(SCHOOL_SUBJECTS_BY_LEVEL["primary"])
        elif 6 <= num <= 8:
            subjects = list(SCHOOL_SUBJECTS_BY_LEVEL["middle"])
        elif num in (9, 10):
            if ex["slug"] == "bihar-board":
                subjects = list(SCHOOL_SUBJECTS_BY_LEVEL["secondary_bseb"])
            elif ex["slug"] in ("cbse-board", "icse-isc"):
                subjects = list(SCHOOL_SUBJECTS_BY_LEVEL["secondary_cbse"])
            else:
                subjects = list(SCHOOL_SUBJECTS_BY_LEVEL["secondary_state"])
        elif num in (11, 12):
            if "commerce" in stm:
                subjects = list(SCHOOL_SUBJECTS_BY_LEVEL["senior_commerce"])
            elif "art" in stm or "human" in stm:
                subjects = list(SCHOOL_SUBJECTS_BY_LEVEL["senior_arts"])
            else:
                subjects = list(SCHOOL_SUBJECTS_BY_LEVEL["senior_science"])

    return {
        "exam_slug": ex["slug"],
        "exam_name": ex["name"],
        "authority": ex["authority"],
        "category": ex["category"],
        "states": ex["states"],
        "has_classes": ex["has_classes"],
        "classes": ex["classes"],
        "class_level": cls,
        "subjects": subjects,
    }
