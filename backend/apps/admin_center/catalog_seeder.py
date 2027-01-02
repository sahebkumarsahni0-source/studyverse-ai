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
    ("Bihar Board (BSEB) Class 10 Matric Official Model Papers", "bihar-board", "Bihar Board (BSEB)", "Class 10", "All Subjects", "http://biharboardonline.bihar.gov.in/model-question-papers", "BSEB Official", "hi"),
    ("Bihar Board (BSEB) Class 10 Matric Hindi Official Model Paper PDF", "bihar-board", "Bihar Board (BSEB)", "Class 10", "Hindi", "http://biharboardonline.bihar.gov.in/sites/default/files/circulars/101_hindi-101.pdf", "BSEB Official", "hi"),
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


def seed_all_india_catalog() -> dict[str, int]:
    """Idempotently populate Authorities, Categories, Exams, Subjects, Chapters, and Topics."""
    created = {
        "authorities": 0,
        "categories": 0,
        "exams": 0,
        "subjects": 0,
        "topics": 0,
        "official_pdfs": 0,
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

    from apps.pdf_processing.models import StudyPDFResource

    for title, exam_slug, exam_name, cls, subj_name, pdf_url, auth_name, lang in OFFICIAL_GOVT_PDFS:
        _, p_new = StudyPDFResource.objects.get_or_create(
            title=title,
            class_or_level=cls,
            exam_slug=exam_slug,
            defaults={
                "exam_name": exam_name,
                "subject_name": subj_name,
                "pdf_url": pdf_url,
                "source_authority": auth_name,
                "language": lang,
                "is_official_public": True,
                "is_active": True,
            },
        )
        if p_new:
            created["official_pdfs"] += 1


    # 3. Sync & index ALL Official Govt PDFs into AI Teacher Permanent Knowledge Library (RAG)
    kb_indexed = 0
    try:
        from apps.knowledge_base.models import (
            ContentOrigin,
            KBVerificationStatus,
            KnowledgeItem,
            KnowledgeItemType,
        )
        from apps.knowledge_base.services import index_knowledge_item

        for title, exam_slug, exam_label, class_level, subject_name, url, source_name, lang in OFFICIAL_GOVT_PDFS:
            exam_obj = Exam.objects.filter(slug=exam_slug).first()
            explanation = (
                f"Official Verified Government Resource: {title}. "
                f"Source: {source_name} ({exam_label}, {class_level}). "
                f"Subject/Track: {subject_name}. "
                f"Official Government PDF / Portal URL: {url}. "
                f"Students preparing for {exam_slug} can use this official syllabus, model paper, and PYQ source for exam-accurate study."
            )
            keywords = f"{title} {exam_slug} {subject_name} {class_level} {exam_label} {source_name} official pdf syllabus pyq"
            item, kb_created = KnowledgeItem.objects.get_or_create(
                title=title[:255],
                source_url=url,
                defaults={
                    "item_type": KnowledgeItemType.SYLLABUS,
                    "content_origin": ContentOrigin.VERIFIED_OFFICIAL,
                    "verification_status": KBVerificationStatus.OFFICIAL_VERIFIED,
                    "exam": exam_obj,
                    "class_or_level": class_level[:64],
                    "subject_name": subject_name[:128],
                    "language": lang[:16],
                    "question_text": f"{title} — {subject_name} ({exam_label})",
                    "correct_answer": explanation,
                    "explanation": explanation,
                    "search_keywords": keywords,
                    "source_name": source_name[:160],
                },
            )
            if kb_created or not item.chunks.exists():
                index_knowledge_item(item)
                kb_indexed += 1
    except Exception:
        kb_indexed = 0

    return {
        "created": created,
        "totals": {
            "categories": ExamCategory.objects.count(),
            "exams": Exam.objects.count(),
            "subjects": Subject.objects.count(),
            "topics": Topic.objects.count(),
            "official_pdfs": StudyPDFResource.objects.count(),
        },
    }
