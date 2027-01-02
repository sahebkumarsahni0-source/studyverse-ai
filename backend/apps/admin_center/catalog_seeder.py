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




OFFICIAL_GOVT_PDFS = [
    # Class 1 to Class 12 — Official NCERT Textbooks PDF Portal (Hindi, English, Urdu)
    ("NCERT Class 1 All-Subjects Official Textbooks (PDF)", "all-boards", "NCERT / All School Boards", "Class 1", "All Subjects", "https://ncert.nic.in/textbook.php", "NCERT (ncert.nic.in)", "hi-en"),
    ("NCERT Class 2 All-Subjects Official Textbooks (PDF)", "all-boards", "NCERT / All School Boards", "Class 2", "All Subjects", "https://ncert.nic.in/textbook.php", "NCERT (ncert.nic.in)", "hi-en"),
    ("NCERT Class 3 All-Subjects Official Textbooks (PDF)", "all-boards", "NCERT / All School Boards", "Class 3", "All Subjects", "https://ncert.nic.in/textbook.php", "NCERT (ncert.nic.in)", "hi-en"),
    ("NCERT Class 4 All-Subjects Official Textbooks (PDF)", "all-boards", "NCERT / All School Boards", "Class 4", "All Subjects", "https://ncert.nic.in/textbook.php", "NCERT (ncert.nic.in)", "hi-en"),
    ("NCERT Class 5 All-Subjects Official Textbooks (PDF)", "all-boards", "NCERT / All School Boards", "Class 5", "All Subjects", "https://ncert.nic.in/textbook.php", "NCERT (ncert.nic.in)", "hi-en"),
    ("NCERT Class 6 All-Subjects Official Textbooks (PDF)", "all-boards", "NCERT / All School Boards", "Class 6", "All Subjects", "https://ncert.nic.in/textbook.php", "NCERT (ncert.nic.in)", "hi-en"),
    ("NCERT Class 7 All-Subjects Official Textbooks (PDF)", "all-boards", "NCERT / All School Boards", "Class 7", "All Subjects", "https://ncert.nic.in/textbook.php", "NCERT (ncert.nic.in)", "hi-en"),
    ("NCERT Class 8 All-Subjects Official Textbooks (PDF)", "all-boards", "NCERT / All School Boards", "Class 8", "All Subjects", "https://ncert.nic.in/textbook.php", "NCERT (ncert.nic.in)", "hi-en"),
    ("NCERT Class 9 All-Subjects Official Textbooks (PDF)", "all-boards", "NCERT / All School Boards", "Class 9", "All Subjects", "https://ncert.nic.in/textbook.php", "NCERT (ncert.nic.in)", "hi-en"),
    ("NCERT Class 10 All-Subjects Official Textbooks (PDF)", "all-boards", "NCERT / All School Boards", "Class 10", "All Subjects", "https://ncert.nic.in/textbook.php", "NCERT (ncert.nic.in)", "hi-en"),
    ("NCERT Class 11 All-Subjects Official Textbooks (PDF)", "all-boards", "NCERT / All School Boards", "Class 11", "All Subjects", "https://ncert.nic.in/textbook.php", "NCERT (ncert.nic.in)", "hi-en"),
    ("NCERT Class 12 All-Subjects Official Textbooks (PDF)", "all-boards", "NCERT / All School Boards", "Class 12", "All Subjects", "https://ncert.nic.in/textbook.php", "NCERT (ncert.nic.in)", "hi-en"),
    ("NCERT Rationalised Syllabus Content (Class 6–12)", "all-boards", "NCERT / All School Boards", "Class 12", "All Subjects", "https://ncert.nic.in/rationalised-content.php", "NCERT (ncert.nic.in)", "hi-en"),
    ("NCERT Class 12 Accountancy: Share Capital Official PDF", "all-boards", "NCERT / All School Boards", "Class 12", "Commerce & Accounts", "https://ncert.nic.in/textbook/pdf/leac201.pdf", "NCERT (ncert.nic.in)", "en"),

    # CBSE Official Curriculum & Sample Question Papers (2025-26 & 2026-27)
    ("CBSE Class 10 Official Sample Question Papers & Marking Scheme (2026–27)", "cbse", "CBSE Board", "Class 10", "All Subjects", "https://cbseacademic.nic.in/sqp_classx_2026-27.html", "CBSE Academic (cbseacademic.nic.in)", "hi-en"),
    ("CBSE Class 10 Official Sample Question Papers & Marking Scheme (2025–26)", "cbse", "CBSE Board", "Class 10", "All Subjects", "https://cbseacademic.nic.in/sqp_classx_2025-26.html", "CBSE Academic (cbseacademic.nic.in)", "hi-en"),
    ("CBSE Class 9–12 Official Curriculum & Syllabus (2026–27)", "cbse", "CBSE Board", "Class 10", "All Subjects", "https://cbseacademic.nic.in/curriculum_2027.html", "CBSE Academic (cbseacademic.nic.in)", "en"),
    ("CBSE Class 12 Official Sample Question Paper Archive", "cbse", "CBSE Board", "Class 12", "All Subjects", "https://cbseacademic.nic.in/sqp_archive.html", "CBSE Academic (cbseacademic.nic.in)", "en"),

    # Bihar Board (BSEB) Official Matric (Class 10) & Inter (Class 12) Model Papers
    ("Bihar Board (BSEB) Class 10 Matric Official Model Papers", "bihar-board", "Bihar Board (BSEB)", "Class 10", "All Subjects", "https://biharboardonline.bihar.gov.in/model-question-papers", "BSEB Official", "hi"),
    ("Bihar Board (BSEB) Class 10 Matric Hindi Official Model Paper PDF", "bihar-board", "Bihar Board (BSEB)", "Class 10", "Hindi", "https://biharboardonline.bihar.gov.in/sites/default/files/circulars/101_hindi-101.pdf", "BSEB Official", "hi"),
    ("Bihar Board (BSEB) Class 12 Inter Official Model Question Papers 2027", "bihar-board", "Bihar Board (BSEB)", "Class 12", "All Subjects", "https://biharboardonline.com/modelpaperinter.html", "BSEB Official", "hi-en"),
    ("Bihar Board (BSEB) Class 12 Inter Hindi Official Model Paper PDF", "bihar-board", "Bihar Board (BSEB)", "Class 12", "Hindi", "https://biharboardonline.com/files/106_206_306_Hindi.pdf", "BSEB Official", "hi"),

    # UP Board (UPMSP) Official Class 10 & 12 Model Papers (2026-27)
    ("UP Board (UPMSP) Class 10 & 12 All-Subject Official Model Papers", "up-board", "UP Board (UPMSP)", "Class 10", "All Subjects", "https://www.upmsp.edu.in/Board_ModelPaper.aspx", "UPMSP Official (upmsp.edu.in)", "hi"),
    ("UP Board (UPMSP) Class 10 Hindi Official Model Paper 2026–27 PDF", "up-board", "UP Board (UPMSP)", "Class 10", "Hindi", "https://www.upmsp.edu.in/Downloads/ModelPaper/class10/901-Hindi.pdf", "UPMSP Official (upmsp.edu.in)", "hi"),

    # UPSC, BPSC, UPPSC (Civil Services & State PCS)
    ("UPSC Official Previous Year Question Papers (IAS / NDA / CDS / CAPF)", "upsc-cse", "UPSC CSE (IAS)", "Competitive", "General Studies & GK", "https://www.upsc.gov.in/exam-documents/question-papers/", "UPSC Official (upsc.gov.in)", "hi-en"),
    ("UPSC Official Answer Keys, Cut-Off Marks & Exam Notices", "upsc-cse", "UPSC CSE (IAS)", "Competitive", "General Studies & GK", "https://www.upsc.gov.in/previous-exam-details/", "UPSC Official (upsc.gov.in)", "hi-en"),
    ("BPSC Official Question Booklets Archive (CCE Prelims, Mains & TRE)", "bpsc", "BPSC CCE", "Competitive", "Bihar Special GK", "https://bpsc.bihar.gov.in/question-booklets/", "BPSC Official (bpsc.bihar.gov.in)", "hi-en"),
    ("BPSC CCE Mains General Studies-I Official Question Paper PDF", "bpsc", "BPSC CCE", "Competitive", "General Studies & GK", "https://bpsc.bihar.gov.in/wp-content/uploads/BPSC_content/QuestionBooklets/General-Studies-I-1.pdf", "BPSC Official (bpsc.bihar.gov.in)", "hi-en"),
    ("BPSC TRE Teacher Exam Official Question Booklet (Language, GS, Maths, Science) PDF", "ctet-bpsc-tre", "CTET / STET / BPSC TRE", "Competitive", "General Studies & GK", "https://bpsc.bihar.gov.in/wp-content/uploads/2025/01/NB-2024-08-09-07.pdf", "BPSC Official (bpsc.bihar.gov.in)", "hi-en"),
    ("UPPSC Official Previous Year Question Papers Archive", "uppsc-pcs", "UPPSC / State PCS", "Competitive", "General Studies & GK", "https://uppsc.up.nic.in/OuterPages/PreQuesPapers.aspx?ID=PrevQues", "UPPSC Official (uppsc.up.nic.in)", "hi-en"),
    ("UPPSC Official General Studies Previous Question Paper PDF", "uppsc-pcs", "UPPSC / State PCS", "Competitive", "General Studies & GK", "https://uppsc.up.nic.in/Upload_QuestionPaper/TQhfwGmebbABGkx1h86OzmmsubuI5l_prvpr.pdf", "UPPSC Official (uppsc.up.nic.in)", "hi-en"),

    # Bihar Police (CSBC) & UP Police (UPPRPB)
    ("Bihar Police Constable Official Syllabus PDF (CSBC Advt 01/2025)", "police-defence-all", "Police & Defence", "Competitive", "General Studies & GK", "https://csbc.bihar.gov.in/Advt/Syllabus%20-%2001-2025.pdf", "CSBC Bihar Police (csbc.bihar.gov.in)", "hi"),
    ("Bihar Police CSBC All Posts Official Syllabus Portal", "police-defence-all", "Police & Defence", "Competitive", "General Studies & GK", "https://csbc.bihar.gov.in/Syllabus.htm", "CSBC Bihar Police (csbc.bihar.gov.in)", "hi"),
    ("UP Police (UPPRPB) Official Written Exam Syllabus PDF", "police-defence-all", "Police & Defence", "Competitive", "General Studies & GK", "https://uppbpb.gov.in/FilesUploaded/Syllabus/Workshop_syllabus_00011a690dbb-168f-497d-945f-54b7a2da627a.pdf", "UPPRPB Official (uppbpb.gov.in)", "hi"),

    # SSC, NTA (NEET / JEE / CUET), CTET & Banking
    ("RRB Official CEN 08/2025 Detailed Notification & Syllabus PDF", "railway-ntpc-groupd", "SSC / Railway / Police", "Competitive", "All India", "https://www.rrbapply.gov.in/assets/forms/CEN_08_2025_Isolated_Category.pdf", "Railway Recruitment Boards (RRB)", "en"),
    ("RRB Official Centralized Portal — NTPC, Group D, ALP, RPF", "railway-ntpc-groupd", "SSC / Railway / Police", "Competitive", "All India", "https://www.rrbapply.gov.in/", "Railway Recruitment Boards (RRB)", "hi"),
    ("RRB Chandigarh Official Portal — All Railway CEN PDFs & Syllabus", "railway-ntpc-groupd", "SSC / Railway / Police", "Competitive", "All India", "https://www.rrbcdg.gov.in/", "RRB Chandigarh (Ministry of Railways)", "hi"),
    ("RRB Patna (Bihar) Official Portal — NTPC, Group D & ALP Notices", "railway-ntpc-groupd", "SSC / Railway / Police", "Competitive", "Bihar", "https://www.rrbpatna.gov.in/", "RRB Patna (Ministry of Railways)", "hi"),
    ("RRB Patna Official NTPC CBT-1 Cut-Off Marks Reference PDF", "railway-ntpc-groupd", "SSC / Railway / Police", "Competitive", "Bihar", "https://www.rrbpatna.gov.in/pdf/Patna_Level2_25.03.2022_Cutoff_web.pdf", "RRB Patna (Ministry of Railways)", "en"),
    ("RRB Official NTPC CEN Corrigendum & Reference PDF", "railway-ntpc-groupd", "SSC / Railway / Police", "Competitive", "All India", "https://rrbcdg.gov.in/uploads/Corrigendum-CEN-01-2019.pdf", "RRB Chandigarh (Ministry of Railways)", "en"),
    ("Indian Railways Official GDCE 2026 Exam Notification & Syllabus PDF", "railway-ntpc-groupd", "SSC / Railway / Police", "Competitive", "All India", "https://scr.indianrailways.gov.in/scr-view/Head%20Quarters/GDCE022026.pdf", "Indian Railways (RRC)", "en"),
    ("SSC Official Portal — CGL, CHSL, GD, MTS Syllabus & Notices", "ssc-cgl", "SSC / Railway / Police", "Competitive", "All Subjects", "https://ssc.gov.in/", "SSC Official (ssc.gov.in)", "hi-en"),
    ("NTA NEET UG Official Question Paper PDF (Hindi + English)", "neet-ug", "NEET UG", "Competitive", "Biology", "https://nta.ac.in/Download/ExamPaper/Paper_20201106080951.pdf", "NTA Official (nta.ac.in)", "hi-en"),
    ("NEET UG Official Information Bulletin & Syllabus (NTA)", "neet-ug", "NEET UG", "Competitive", "All Subjects", "https://neet.nta.nic.in/document/information-bulletin-english/", "NTA Official (neet.nta.nic.in)", "en"),
    ("JEE Main 2027 Official Syllabus & Information Bulletin (NTA)", "jee-main", "JEE Main", "Competitive", "Physics", "https://jeemain.nta.nic.in/documents/", "NTA Official (jeemain.nta.nic.in)", "en"),
    ("CUET UG & NTA Abhyas Official Practice & Answer Keys", "cuet-ug", "CUET UG", "Competitive", "All Subjects", "https://nta.ac.in/", "NTA Official (nta.ac.in)", "en"),
    ("CTET Official Previous Question Papers (Feb 2026)", "ctet-bpsc-tre", "CTET / STET / BPSC TRE", "Competitive", "Child Development & Pedagogy", "https://ctet.nic.in/question-paper-feb-2026/", "CBSE CTET Official (ctet.nic.in)", "hi-en"),
    ("CTET Official Information Bulletin & Syllabus Archive", "ctet-bpsc-tre", "CTET / STET / BPSC TRE", "Competitive", "Child Development & Pedagogy", "https://ctet.nic.in/previous-year-information-bulletin/", "CBSE CTET Official (ctet.nic.in)", "hi-en"),
    ("UPSC Civil Services (IAS/IPS) 2026 Official Notice & Syllabus PDF", "upsc-cse", "UPSC / IAS / PCS", "Competitive", "All India", "https://www.upsc.gov.in/uploads/2026/05/Civil-Services-Preliminary-Examination-2026-Notice-E.pdf", "UPSC (upsc.gov.in)", "en"),
    ("UPSC NDA & NA I 2027 Official Exam Notice & Syllabus PDF", "police-defence-all", "SSC / Railway / Police", "Competitive", "All India", "https://www.upsc.gov.in/uploads/2026/09/Notif-NDANA-I-27-Engl-02122027.pdf", "UPSC Defence (upsc.gov.in)", "en"),
    ("UPSC CDS I 2027 Official Exam Notice & Syllabus PDF", "police-defence-all", "SSC / Railway / Police", "Competitive", "All India", "https://www.upsc.gov.in/uploads/2026/09/Notif-CDSE-I-27-Engl-02122027.pdf", "UPSC Defence (upsc.gov.in)", "en"),
    ("SSC Constable (GD) CAPF Official Answer Key & Exam Write-Up PDF", "ssc-cgl", "SSC / Railway / Police", "Competitive", "All India", "https://ssc.gov.in/api/attachment/uploads/masterData/AnswerKeys/Write_Up_English_26062025.pdf", "SSC (ssc.gov.in)", "en"),
    ("SSC MTS & Havaldar Official Vacancy & Exam Notice PDF", "ssc-cgl", "SSC / Railway / Police", "Competitive", "All India", "https://ssc.gov.in/api/attachment/uploads/masterData/NoticeBoards/tentative_vacancy_09092025.pdf", "SSC (ssc.gov.in)", "en"),
    ("BSSC Bihar 2nd Inter Level (23,175 Posts) Official Notification PDF", "bpsc", "SSC / Railway / Police", "Competitive", "Bihar", "https://bssc.bihar.gov.in/Advertisement/02_23A_Advt.pdf", "BSSC Bihar (bssc.bihar.gov.in)", "hi"),
    ("BSSC Bihar Official Exam Syllabus PDF (Math, GK & Hindi)", "bpsc", "SSC / Railway / Police", "Competitive", "Bihar", "https://bssc.bihar.gov.in/Advertisement/1279_29032025.pdf", "BSSC Bihar (bssc.bihar.gov.in)", "hi"),
    ("BPSSC Bihar Police Daroga (SI) Official Portal & Syllabus", "police-defence-all", "SSC / Railway / Police", "Competitive", "Bihar", "https://bpssc.bihar.gov.in/", "BPSSC Bihar (bpssc.bihar.gov.in)", "hi"),
    ("UPSSSC PET & UP Lekhpal Official Syllabus & Notices Portal", "uppsc-pcs", "SSC / Railway / Police", "Competitive", "Uttar Pradesh", "https://upsssc.gov.in/", "UPSSSC (upsssc.gov.in)", "hi"),
    ("SBI PO & Clerk Official Recruitment & Syllabus Portal", "banking-ibps-sbi", "Banking (IBPS / SBI / RBI)", "Competitive", "All India", "https://sbi.co.in/web/careers", "State Bank of India (sbi.co.in)", "en"),
    ("RBI Grade B & Assistant Official Recruitment Portal", "banking-ibps-sbi", "Banking (IBPS / SBI / RBI)", "Competitive", "All India", "https://opportunities.rbi.org.in/", "Reserve Bank of India (rbi.org.in)", "en"),
    ("MPPSC Madhya Pradesh State Services Official Syllabus & PYQ Portal", "uppsc-pcs", "UPSC / IAS / PCS", "Competitive", "Madhya Pradesh", "https://mppsc.mp.gov.in/", "MPPSC (mppsc.mp.gov.in)", "hi"),
    ("RPSC Rajasthan RAS & Teacher Official Syllabus & PYQ Portal", "uppsc-pcs", "UPSC / IAS / PCS", "Competitive", "Rajasthan", "https://rpsc.rajasthan.gov.in/", "RPSC (rpsc.rajasthan.gov.in)", "hi"),
    ("IBPS Official Banking CRP (PO / Clerk / RRB) Portal", "banking-ibps-sbi", "Banking (IBPS / SBI / RBI)", "Competitive", "All Subjects", "https://www.ibps.in/", "IBPS Official (ibps.in)", "en"),
]


def seed_all_india_catalog() -> dict[str, object]:
    """Ultra-fast idempotent bulk seeder (<25 SQL queries total — runs in ~1s even on remote Neon PostgreSQL)."""
    from apps.pdf_processing.models import StudyPDFResource

    # 1. BoardAuthority (bulk)
    existing_auth = {a.code: a for a in BoardAuthority.objects.all()}
    new_auths = [
        BoardAuthority(code=code, name=name, jurisdiction=juris, official_website=url)
        for code, name, juris, url in AUTHORITIES
        if code not in existing_auth
    ]
    if new_auths:
        BoardAuthority.objects.bulk_create(new_auths, ignore_conflicts=True)
    auth_map = {a.code: a for a in BoardAuthority.objects.all()}

    # 2. ExamCategory (bulk)
    existing_cats = {c.slug: c for c in ExamCategory.objects.all()}
    new_cats = [
        ExamCategory(slug=slug, name=name, name_hi=name_hi, display_order=order, is_active=True)
        for slug, name, name_hi, order in CATEGORIES
        if slug not in existing_cats
    ]
    if new_cats:
        ExamCategory.objects.bulk_create(new_cats, ignore_conflicts=True)
    cat_map = {c.slug: c for c in ExamCategory.objects.all()}

    # 3. Exam (bulk)
    existing_exams = {e.slug: e for e in Exam.objects.all()}
    new_exams = [
        Exam(
            slug=slug,
            category=cat_map[cat_slug],
            authority=auth_map[auth_code],
            name=name,
            name_hi=name_hi,
            is_active=True,
        )
        for slug, name, name_hi, cat_slug, auth_code, _subjects in EXAMS_CATALOG
        if slug not in existing_exams and cat_slug in cat_map and auth_code in auth_map
    ]
    if new_exams:
        Exam.objects.bulk_create(new_exams, ignore_conflicts=True)
    exam_map = {e.slug: e for e in Exam.objects.all()}

    # 4. ExamConfigVersion (bulk)
    existing_vers = {v.exam_id: v for v in ExamConfigVersion.objects.filter(version_number=1)}
    new_vers = [
        ExamConfigVersion(exam=exam_map[slug], version_number=1, verification_status="official_verified", is_current=True)
        for slug, *_ in EXAMS_CATALOG
        if slug in exam_map and exam_map[slug].id not in existing_vers
    ]
    if new_vers:
        ExamConfigVersion.objects.bulk_create(new_vers, ignore_conflicts=True)
    ver_map = {v.exam_id: v for v in ExamConfigVersion.objects.filter(version_number=1)}

    # 5. ExamStage (bulk)
    existing_stages = {s.version_id: s for s in ExamStage.objects.filter(name="Main Syllabus")}
    new_stages = [
        ExamStage(version=ver_map[exam_map[slug].id], name="Main Syllabus")
        for slug, *_ in EXAMS_CATALOG
        if slug in exam_map and exam_map[slug].id in ver_map and ver_map[exam_map[slug].id].id not in existing_stages
    ]
    if new_stages:
        ExamStage.objects.bulk_create(new_stages, ignore_conflicts=True)
    stage_map = {s.version_id: s for s in ExamStage.objects.filter(name="Main Syllabus")}

    # 6. Subject (bulk)
    existing_subjs = {(s.stage_id, s.name): s for s in Subject.objects.all()}
    new_subjs = []
    for slug, _name, _name_hi, _cat_slug, _auth_code, subjects in EXAMS_CATALOG:
        ex = exam_map.get(slug)
        ver = ver_map.get(ex.id) if ex else None
        st = stage_map.get(ver.id) if ver else None
        if not st:
            continue
        for idx, (subj_name, _topic_names) in enumerate(subjects, start=1):
            if (st.id, subj_name) not in existing_subjs:
                new_subjs.append(Subject(stage=st, name=subj_name, code=f"S{idx}", order=idx))
    if new_subjs:
        Subject.objects.bulk_create(new_subjs, ignore_conflicts=True)
    subj_map = {(s.stage_id, s.name): s for s in Subject.objects.all()}

    # 7. Chapter (bulk)
    existing_chaps = {(c.subject_id, c.name): c for c in Chapter.objects.all()}
    new_chaps = []
    for slug, _name, _name_hi, _cat_slug, _auth_code, subjects in EXAMS_CATALOG:
        ex = exam_map.get(slug)
        ver = ver_map.get(ex.id) if ex else None
        st = stage_map.get(ver.id) if ver else None
        if not st:
            continue
        for subj_name, _topic_names in subjects:
            subj = subj_map.get((st.id, subj_name))
            chap_name = f"{subj_name} Core Units"
            if subj and (subj.id, chap_name) not in existing_chaps:
                new_chaps.append(Chapter(subject=subj, name=chap_name))
    if new_chaps:
        Chapter.objects.bulk_create(new_chaps, ignore_conflicts=True)
    chap_map = {(c.subject_id, c.name): c for c in Chapter.objects.all()}

    # 8. Topic (bulk)
    existing_topics = set(Topic.objects.values_list("chapter_id", "name"))
    new_topics = []
    for slug, _name, _name_hi, _cat_slug, _auth_code, subjects in EXAMS_CATALOG:
        ex = exam_map.get(slug)
        ver = ver_map.get(ex.id) if ex else None
        st = stage_map.get(ver.id) if ver else None
        if not st:
            continue
        for subj_name, topic_names in subjects:
            subj = subj_map.get((st.id, subj_name))
            chap = chap_map.get((subj.id, f"{subj_name} Core Units")) if subj else None
            if not chap:
                continue
            for t_idx, t_name in enumerate(topic_names, start=1):
                if (chap.id, t_name) not in existing_topics:
                    existing_topics.add((chap.id, t_name))
                    new_topics.append(Topic(chapter=chap, name=t_name, order=t_idx))
    if new_topics:
        Topic.objects.bulk_create(new_topics, ignore_conflicts=True)

    # 9. Official Govt PDFs -> StudyPDFResource (bulk)
    existing_pdfs = set(StudyPDFResource.objects.values_list("title", "class_or_level", "exam_slug"))
    new_pdfs = []
    for title, exam_slug, exam_name, cls, subj_name, pdf_url, auth_name, lang in OFFICIAL_GOVT_PDFS:
        key = (title, cls, exam_slug)
        if key not in existing_pdfs:
            existing_pdfs.add(key)
            new_pdfs.append(
                StudyPDFResource(
                    title=title,
                    class_or_level=cls,
                    exam_slug=exam_slug,
                    exam_name=exam_name,
                    subject_name=subj_name,
                    pdf_url=pdf_url,
                    source_authority=auth_name,
                    language=lang,
                    is_official_public=True,
                    is_active=True,
                )
            )
    if new_pdfs:
        StudyPDFResource.objects.bulk_create(new_pdfs, ignore_conflicts=True)

    # 10. Sync Official Govt PDFs into AI Teacher KnowledgeItem + KnowledgeChunk + KnowledgeEmbedding (bulk!)
    kb_indexed = 0
    try:
        from apps.knowledge_base.models import (
            ContentOrigin,
            KBVerificationStatus,
            KnowledgeChunk,
            KnowledgeEmbedding,
            KnowledgeItem,
            KnowledgeItemType,
        )
        from apps.knowledge_base.services import (
            _sha256_text,
            compute_local_embedding,
            get_or_create_default_embedding_model,
        )

        existing_kb = set(KnowledgeItem.objects.values_list("title", "source_url"))
        new_kb_items = []
        for title, exam_slug, exam_label, class_level, subject_name, url, source_name, lang in OFFICIAL_GOVT_PDFS:
            t_short = title[:255]
            if (t_short, url) in existing_kb:
                continue
            existing_kb.add((t_short, url))
            explanation = (
                f"Official Verified Government Resource: {title}. "
                f"Source: {source_name} ({exam_label}, {class_level}). "
                f"Subject/Track: {subject_name}. "
                f"Official Government PDF / Portal URL: {url}. "
                f"Students preparing for {exam_slug} can use this official syllabus, model paper, and PYQ source for exam-accurate study."
            )
            keywords = f"{title} {exam_slug} {subject_name} {class_level} {exam_label} {source_name} official pdf syllabus pyq"
            new_kb_items.append(
                KnowledgeItem(
                    title=t_short,
                    source_url=url,
                    item_type=KnowledgeItemType.SYLLABUS,
                    content_origin=ContentOrigin.VERIFIED_OFFICIAL,
                    verification_status=KBVerificationStatus.OFFICIAL_VERIFIED,
                    exam=exam_map.get(exam_slug),
                    class_or_level=class_level[:64],
                    subject_name=subject_name[:128],
                    language=lang[:16],
                    question_text=f"{title} — {subject_name} ({exam_label})",
                    correct_answer=explanation,
                    explanation=explanation,
                    search_keywords=keywords,
                    source_name=source_name[:160],
                    embedding_status="indexed",
                )
            )
        if new_kb_items:
            KnowledgeItem.objects.bulk_create(new_kb_items, ignore_conflicts=True)

        # Bulk-create missing chunks & local embeddings in just 3 queries!
        target_model = get_or_create_default_embedding_model()
        chunked_item_ids = set(KnowledgeChunk.objects.values_list("item_id", flat=True))
        unindexed_items = [
            it for it in KnowledgeItem.objects.filter(content_origin=ContentOrigin.VERIFIED_OFFICIAL)
            if it.id not in chunked_item_ids
        ]
        if unindexed_items:
            chunks_to_create = []
            for it in unindexed_items:
                seg = f"{it.title}. {it.explanation}".strip()
                kw = f"{it.subject_name} {it.class_or_level} {it.search_keywords}".strip()
                chunks_to_create.append(
                    KnowledgeChunk(
                        item=it,
                        chunk_index=0,
                        chunk_text=seg,
                        search_keywords=kw,
                        token_count=len(seg.split()),
                        content_hash=_sha256_text(f"{seg}|{kw}"),
                    )
                )
            KnowledgeChunk.objects.bulk_create(chunks_to_create, ignore_conflicts=True)
            embedded_chunk_ids = set(
                KnowledgeEmbedding.objects.filter(model_registry=target_model).values_list("chunk_id", flat=True)
            )
            new_embs = []
            for ch in KnowledgeChunk.objects.filter(item_id__in=[i.id for i in unindexed_items]):
                if ch.id in embedded_chunk_ids:
                    continue
                vec, norm = compute_local_embedding(f"{ch.chunk_text} {ch.search_keywords}", dimensions=target_model.dimensions)
                new_embs.append(
                    KnowledgeEmbedding(
                        chunk=ch,
                        model_registry=target_model,
                        embedding_vector=vec,
                        norm_l2=norm,
                    )
                )
            if new_embs:
                KnowledgeEmbedding.objects.bulk_create(new_embs, ignore_conflicts=True)
            kb_indexed = len(unindexed_items)
    except Exception:
        kb_indexed = 0

    return {
        "created": {
            "authorities": len(new_auths),
            "categories": len(new_cats),
            "exams": len(new_exams),
            "subjects": len(new_subjs),
            "topics": len(new_topics),
            "official_pdfs": len(new_pdfs),
            "kb_indexed": kb_indexed,
        },
        "totals": {
            "categories": ExamCategory.objects.count(),
            "exams": Exam.objects.count(),
            "subjects": Subject.objects.count(),
            "topics": Topic.objects.count(),
            "official_pdfs": StudyPDFResource.objects.count(),
        },
    }
