from pathlib import Path
import argparse
import subprocess
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak,
    Table, TableStyle, Image, KeepTogether, Preformatted
)
from PIL import Image as PILImage

ROOT = Path(__file__).resolve().parent
SCREENSHOTS = ROOT / "screenshots"
parser = argparse.ArgumentParser(description="Generate a new Round 3 report candidate.")
parser.add_argument("--output", type=Path, required=True, help="New PDF path; existing files are never overwritten")
parser.add_argument("--test-count", type=int, required=True, help="Passed tests in the recorded local run")
args = parser.parse_args()
OUTPUT = args.output.resolve()
if OUTPUT.suffix.lower() != ".pdf" or OUTPUT.exists() or args.test_count < 1:
    parser.error("Provide a new .pdf path and a positive passed-test count.")

def local_ref(ref):
    return subprocess.check_output(
        ["git", "rev-parse", "--short=12", "--verify", ref], cwd=ROOT, text=True
    ).strip()

HEAD_FULL = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
HEAD_REF = local_ref("HEAD")
TRACKING_REF = local_ref("refs/remotes/origin/main")

font_regular = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
font_bold = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")

if not font_regular.exists() or not font_bold.exists():
    raise FileNotFoundError("DejaVu Sans fonts not found on this system.")

pdfmetrics.registerFont(TTFont("DejaVu", str(font_regular)))
pdfmetrics.registerFont(TTFont("DejaVu-Bold", str(font_bold)))

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="CoverTitle", fontName="DejaVu-Bold", fontSize=29,
    leading=37, alignment=TA_CENTER, textColor=colors.HexColor("#163A5F"),
    spaceAfter=18
))
styles.add(ParagraphStyle(
    name="CoverSub", fontName="DejaVu", fontSize=13,
    leading=21, alignment=TA_CENTER, textColor=colors.HexColor("#425466")
))
styles.add(ParagraphStyle(
    name="Section", fontName="DejaVu-Bold", fontSize=16,
    leading=19, textColor=colors.HexColor("#163A5F"),
    spaceBefore=9, spaceAfter=6, keepWithNext=True
))
styles.add(ParagraphStyle(
    name="SubSection", fontName="DejaVu-Bold", fontSize=11,
    leading=14, textColor=colors.HexColor("#24618A"),
    spaceBefore=5, spaceAfter=3, keepWithNext=True
))
styles.add(ParagraphStyle(
    name="BodyCustom", fontName="DejaVu", fontSize=9,
    leading=12, alignment=TA_LEFT, spaceAfter=4
))
styles.add(ParagraphStyle(
    name="SmallCustom", fontName="DejaVu", fontSize=8,
    leading=10, spaceAfter=2
))
styles.add(ParagraphStyle(
    name="CaptionCustom", fontName="DejaVu", fontSize=8,
    leading=12, alignment=TA_CENTER, textColor=colors.HexColor("#475569")
))
styles.add(ParagraphStyle(
    name="TOCItem", fontName="DejaVu", fontSize=10,
    leading=14, leftIndent=8
))
styles.add(ParagraphStyle(
    name="CodeCustom", fontName="DejaVu", fontSize=8,
    leading=12, leftIndent=8, rightIndent=8,
    backColor=colors.HexColor("#F1F5F9"), borderPadding=8
))

story = []

def P(text, style="BodyCustom"):
    story.append(Paragraph(text, styles[style]))

def H(text):
    P(text, "Section")

def SH(text):
    P(text, "SubSection")

def bullet(text):
    P("&#8226;&nbsp; " + text)

def table(data, widths=None):
    converted = []
    for row in data:
        converted.append([
            Paragraph(str(cell), styles["SmallCustom"]) for cell in row
        ])
    t = Table(converted, colWidths=widths, repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DCEAF4")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#163A5F")),
        ("FONTNAME", (0, 0), (-1, -1), "DejaVu"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(t)
    story.append(Spacer(1, 8))

def footer(canvas, doc):
    canvas.saveState()
    w, h = A4
    canvas.setStrokeColor(colors.HexColor("#CBD5E1"))
    canvas.line(2*cm, 1.55*cm, w-2*cm, 1.55*cm)
    canvas.setFont("DejaVu", 7)
    canvas.setFillColor(colors.HexColor("#64748B"))
    canvas.drawString(2*cm, 1.15*cm, "BriefReady | Round 3 Project Progress Report")
    canvas.drawRightString(w-2*cm, 1.15*cm, f"Page {doc.page}")
    canvas.restoreState()

# Cover
story.append(Spacer(1, 3.2*cm))
P("BRIEFREADY", "CoverTitle")
P("Turn vague project requests into structured project briefs.", "CoverSub")
story.append(Spacer(1, 1.4*cm))
P("ROUND 3 PROJECT PROGRESS REPORT", "CoverSub")
story.append(Spacer(1, 1.1*cm))
P("<b>CodeWarriors India 2026</b>", "CoverSub")
story.append(Spacer(1, 2.2*cm))
P("A Python-based, rule-driven project requirement analysis tool", "CoverSub")
story.append(Spacer(1, 2.5*cm))
P("Prepared by: Anjali Borhade", "CoverSub")
P("Team: TrioCodeWarriors", "CoverSub")
P("Members: Anjali Jitendra Borhade | Harshada Hanumant Shinde | Anjali Vitthal Sapkal", "CoverSub")
P("Project Repository: github.com/anjaleeborhade3/BriefReady", "CoverSub")
P("Application: briefready-anjali.streamlit.app", "CoverSub")
P("Report date: 28 December 2026", "CoverSub")
story.append(PageBreak())

# Contents
H("Contents")
contents = [
    "1. Project Overview",
    "2. Problem Statement",
    "3. Implemented Solution",
    "4. End-to-End Workflow",
    "5. Implemented Features",
    "6. Technology Stack",
    "7. System Architecture",
    "8. Sample Demonstration",
    "9. Progress Compared with Original Plan",
    "10. Testing and Verification",
    "10.1 Detailed Testing Strategy",
    "10.2 Requirement Classification Methodology",
    "10.3 Conflict Detection Methodology",
    "10.4 Evidence Traceability and Clarification",
    "10.5 Question Prioritisation and Deliverables",
    "10.6 Project Brief and Export Design",
    "10.7 Module-Level Implementation Details",
    "10.8 Sample Case Study and Expected Decisions",
    "11. Application Screenshots",
    "12. Installation and Execution Guide",
    "13. Implemented Round 3 Improvements and Remaining Work",
    "14. Current Limitations and Future Scope",
    "15. Conclusion",
]
for item in contents:
    P(item, "TOCItem")
story.append(PageBreak())

# 1
H("1. Project Overview")
P(
    "BriefReady is a Python-based project requirement analysis application. "
    "It helps convert an informal or incomplete client project request into "
    "a more structured project brief. The application analyses the supplied "
    "text, identifies requirements and missing information, highlights "
    "supported conflicts, and prepares clarification questions."
)
P(
    "The current implementation uses a modular, rule-based processing engine "
    "with a Streamlit user interface. It is intended to support an early "
    "project discovery and requirement clarification workflow."
)
table([
    ["Project Detail", "Description"],
    ["Project Name", "BriefReady"],
    ["Category", "Project requirement analysis"],
    ["Implementation", "Python rule-based engine and Streamlit UI"],
    ["Input", "Natural-language project request"],
    ["Output", "Requirement analysis, clarification questions and project brief"],
    ["Testing", f"{args.test_count} automated tests passed in the recorded local run"],
])
SH("Project Team")
table([
    ["Team Member", "Primary Responsibility"],
    ["Anjali Jitendra Borhade", "Team Lead, backend logic, planning and integration."],
    ["Harshada Hanumant Shinde", "Frontend and user-interface development."],
    ["Anjali Vitthal Sapkal", "Testing, verification and documentation."],
])

# 2
H("2. Problem Statement")
P(
    "Clients often describe software projects using short, informal messages. "
    "These messages may omit important details or contain contradictory "
    "requirements. For example, a client may provide two different budgets, "
    "two deadlines, or inconsistent statements about whether login is needed."
)
P(
    "If these gaps are not identified early, the project team may make "
    "incorrect assumptions, estimate work inaccurately, or begin development "
    "without a shared understanding of the expected outcome."
)
P("BriefReady addresses the initial analysis challenge by helping identify:")
bullet("Requirements that are clearly stated.")
bullet("Unclear or incomplete information.")
bullet("Conflicting values that need client confirmation.")
bullet("Questions that should be resolved before project planning.")

# 3
H("3. Implemented Solution")
P(
    "BriefReady accepts a client's project request and processes it through "
    "a collection of focused Python modules. It detects project details and "
    "features, classifies the available information, checks selected fields "
    "for conflicts, and generates a structured analysis."
)
P(
    "The user can review and edit the generated project brief. The analysis "
    "and brief can also be exported in PDF, JSON and Markdown formats. The current "
    "system is rule-driven; it does not claim to use an external AI model."
)

# 4
H("4. End-to-End Workflow")
flow = [
    ["Step", "Description"],
    ["1. Input", "User pastes the client's project request."],
    ["2. Extraction", "The engine extracts supported project details and statements."],
    ["3. Classification", "Information is grouped into confirmed, unclear and missing categories."],
    ["4. Conflict analysis", "Supported fields are checked for contradictory values."],
    ["5. Clarification", "Questions are generated to help resolve important gaps."],
    ["6. Brief generation", "A structured draft project brief is prepared."],
    ["7. Review and export", "The user reviews, edits and exports the result."],
]
table(flow, [3.2*cm, 13.2*cm])

# 5
H("5. Implemented Features")
features = [
    ("Project type identification", "Identifies a likely project category from the supplied request."),
    ("Requirement and feature detection", "Extracts supported details such as pages, login, payment and technology."),
    ("Requirement classification", "Separates confirmed, unclear and genuinely missing information."),
    ("Client clarification status", "Flags conflicting fields as needing client clarification."),
    ("Conflict detection", "Checks selected fields including login, payment, responsive design, budget, deadline, page count and technology."),
    ("Evidence traceability", "Connects detected information and conflicts to supporting request evidence."),
    ("Clarification questions", "Generates questions for information that requires client confirmation."),
    ("Question prioritisation", "Highlights important questions and reduces duplicate questions."),
    ("Suggested deliverables", "Provides a checklist of relevant project deliverables."),
    ("Editable project brief", "Allows the generated brief to be reviewed and edited."),
    ("Export options", "Supports PDF project report, JSON analysis and Markdown brief exports."),
    ("Reusable project templates", "Provides Website, E-commerce Website and Mobile Application starter templates."),
    ("Conflict resolution", "Allows users to resolve detected conflicts through explicit decisions."),
    ("State synchronization", "Synchronizes deliverable checklist state across page navigation and conflict resolution."),
    ("Streamlit interface", "Provides the user-facing interface for entering and reviewing requests."),
]
for name, desc in features:
    P(f"<b>{name}:</b> {desc}")

# 6
H("6. Technology Stack")
table([
    ["Technology", "Purpose"],
    ["Python", "Core application and rule-engine implementation"],
    ["Streamlit", "Interactive user interface"],
    ["Regular expressions", "Pattern-based extraction and detection"],
    ["Pytest", "Automated testing"],
    ["JSON", "Structured analysis export"],
    ["Markdown", "Readable project brief export"],
    ["ReportLab", "PDF project report generation"],
    ["PDF", "Downloadable project analysis report"],
    ["Git and GitHub", "Source code version control and repository hosting"],
])
P(
    "The application is organised into separate Python modules so that "
    "extraction, classification, conflict analysis, question generation, "
    "brief generation and exports can be maintained independently."
)

# 7
H("7. System Architecture")
P("The following diagram summarises the current high-level processing structure:")
diagram = """User
  |
  v
Streamlit Interface (app.py)
  |
  v
Backend Orchestration (engine/backend.py)
  |
  +--> Extractor
  +--> Classifier
  +--> Conflict Detector
  +--> Evidence Traceability
  +--> Clarification Questions
  +--> Deliverables
  +--> Project Brief Generator
  +--> PDF / JSON / Markdown Exports
  |
  v
Analysis Results and Editable Brief"""
story.append(Preformatted(diagram, styles["CodeCustom"]))
P("Core module responsibilities:")
table([
    ["Module", "Responsibility"],
    ["app.py", "Streamlit interface and user interaction."],
    ["engine/backend.py", "Coordinates the analysis workflow."],
    ["engine/extractor.py", "Extracts supported information from the request."],
    ["engine/classifier.py", "Classifies information by its status."],
    ["engine/conflicts.py", "Detects supported requirement conflicts."],
    ["engine/evidence.py", "Maintains evidence traceability."],
    ["engine/questions.py", "Creates clarification questions."],
    ["engine/deliverables.py", "Suggests project deliverables."],
    ["engine/brief.py", "Builds the structured project brief."],
    ["engine/exports.py", "Builds JSON and Markdown exports."],
    ["engine/pdf_export.py", "Generates downloadable PDF project reports using ReportLab."],
])

# 8
H("8. Sample Demonstration")
P("<b>Example input supplied for demonstration:</b>")
P(
    "Build a website for students. The website should allow students to "
    "browse courses and access study materials. Budget is ₹20,000. "
    "Budget is ₹30,000. Deadline is 25 December 2026. The website should "
    "have 5 pages. Login is required. Login is not required. Use Python "
    "or PHP for the backend."
)
P("<b>Expected analysis areas:</b>")
bullet("Project type and student-focused website features.")
bullet("Budget values requiring client confirmation.")
bullet("Contradictory login requirements.")
bullet("Backend technology choice requiring clarification.")
bullet("Questions to confirm the final budget, login decision and technology.")
P(
    "This is an illustrative input scenario describing the types of issues "
    "the application is designed to analyse. The actual output depends on "
    "the implemented detection rules and the request text."
)

# 9
H("9. Progress Compared with Original Plan")
P(
    "The original plan described a workflow for extracting requirements, "
    "identifying ambiguity and conflicts, generating a draft brief, and "
    "allowing the user to review and export the result. These core workflow "
    "objectives have been implemented in the current application."
)
table([
    ["Original plan area", "Current implementation"],
    ["Requirement analysis", "Implemented through modular Python rules."],
    ["Ambiguity and conflict review", "Implemented for selected supported fields."],
    ["Evidence traceability", "Implemented for detected evidence."],
    ["Decision-gap mapping", "Represented through missing and clarification statuses."],
    ["Clarification questions", "Implemented with prioritisation and duplicate reduction."],
    ["Deliverables checklist", "Implemented."],
    ["Editable draft brief", "Implemented in the Streamlit interface."],
    ["Copy/export workflow", "PDF, JSON and Markdown export implemented."],
])
P(
    "<b>Architecture change:</b> The initial plan proposed an HTML/CSS/JavaScript "
    "frontend with a Python/FastAPI backend and Pydantic validation. The current "
    "working implementation instead uses Streamlit with a modular Python "
    "rule-based engine. This is documented as an implementation change rather "
    "than being presented as the original architecture."
)

# 10
H("10. Testing and Verification")
P(
    "Automated tests were executed locally using pytest. The latest recorded "
    f"test run completed with {args.test_count} passed tests. A Git whitespace and patch "
    "validation check using git diff --check also completed without reported "
    "issues."
)
table([
    ["Verification area", "Recorded status"],
    ["Automated test suite", f"{args.test_count} passed"],
    ["Git diff whitespace check", "Clean"],
    ["Interface and exports", "Covered by local automated tests"],
    ["Local Git references", f"HEAD: {HEAD_REF}; cached origin/main: {TRACKING_REF}"],
    ["Cloud deployment", "Live workflows and exports verified after reboot."],
])
P(
    "Commit references describe the local checkout and its cached remote-tracking reference. "
    "These references alone do not establish the current remote state or the deployed version."
)



# 10.1
H("10.1 Detailed Testing Strategy")
P(
    "Testing was performed to check the behaviour of the requirement-analysis "
    "engine under normal inputs, incomplete requests, contradictory statements "
    "and selected edge cases. The automated test suite uses pytest and checks "
    "the output of individual functions as well as the integrated analysis "
    "result returned by the backend."
)
P(
    "The test approach focuses not only on whether a requirement can be "
    "detected, but also on whether it is placed in the correct status. "
    "For example, a genuinely absent budget should remain in the missing "
    "category, while two different budget values should be treated as a "
    "conflict requiring client clarification."
)
SH("Testing categories")
table([
    ["Category", "What is verified", "Representative scenario"],
    ["Input validation", "Handling of empty or invalid requests.", "An empty request should raise a validation error."],
    ["Requirement extraction", "Detection of supported statements.", "Website description, budget and page count."],
    ["Vague information", "Identification of unclear expressions.", "Terms such as modern and as soon as possible."],
    ["Missing information", "Identification of absent fields.", "A request without a budget."],
    ["Conflict detection", "Identification of contradictory values.", "Two different budget amounts."],
    ["Feature detection", "Detection of supported project features.", "Course browsing and study materials."],
    ["Evidence traceability", "Association of extracted values with source evidence.", "A confirmed deadline should have supporting evidence."],
    ["Question generation", "Priority and duplicate handling.", "A conflict question should not be duplicated by a generic question."],
    ["Deliverable generation", "Project-specific checklist creation.", "A responsive website should include responsive layout verification."],
    ["Export validation", "Correct JSON and Markdown output.", "JSON round-trip and Markdown structure checks."],
    ["Edge-case handling", "Prevention of incorrect detections.", "A negative login statement should not create a login feature."],
])
SH("Examples of tested behaviour")
bullet("An empty request is rejected instead of being analysed as a valid project.")
bullet("An explicit page count and budget can be recognised as confirmed information.")
bullet("Vague expressions are identified separately from exact project details.")
bullet("The word ASAP is not treated as a specific calendar deadline.")
bullet("A negative login requirement is not incorrectly detected as a positive login feature.")
bullet("Repeated identical budget or page-count values should not create a false conflict.")
bullet("Different values for supported fields should be marked for client clarification.")
bullet("Conflicting login and payment statements should not be treated as confirmed features.")
bullet("Mobile application requests should not automatically be treated as websites requiring a page count.")
bullet("JSON exports should preserve the original request and analysis structure.")
bullet("Markdown exports should contain project details and deliverable checkboxes.")
P(
    f"The recorded local test execution completed with {args.test_count} passed tests. "
    "This is a test execution result and should not be interpreted as a "
    "measured code-coverage percentage or proof that every possible natural "
    "language expression is supported."
)

# 10.2
H("10.2 Requirement Classification Methodology")
P(
    "A central responsibility of BriefReady is to distinguish between "
    "information that is confirmed, information that is unclear, information "
    "that is absent, and information that cannot be accepted until a conflict "
    "is resolved. These statuses help prevent the system from treating every "
    "unknown value in the same way."
)
table([
    ["Status", "Meaning", "Example"],
    ["Confirmed", "A supported requirement has been explicitly identified.", "The website should have 5 pages."],
    ["Unclear", "A vague expression is present and needs a more precise definition.", "The website should look modern."],
    ["Missing", "A relevant detail is not present in the supplied request.", "No budget is mentioned."],
    ["Needs Client Clarification", "Contradictory statements exist for a supported field.", "Budget is ₹20,000 and budget is ₹30,000."],
])
SH("Classification sequence")
table([
    ["Stage", "Processing activity"],
    ["1. Conflict check", "The request is checked for supported contradictions."],
    ["2. Confirmed information", "Extracted statements involved in a detected conflict are excluded from confirmed requirements."],
    ["3. Exact details", "Supported details such as an explicit deadline can be added to confirmed information."],
    ["4. Unclear information", "Configured vague terms are identified."],
    ["5. Missing fields", "Applicable fields without sufficient information are identified."],
    ["6. Clarification status", "Conflict topics are recorded separately from genuinely missing fields."],
    ["7. Feature filtering", "Features affected by supported login, payment or responsive-design conflicts are not confirmed."],
])
P(
    "This separation is important because a missing value and a conflicting "
    "value require different actions. A missing budget requires the client "
    "to provide a budget. A conflicting budget requires the client to select "
    "which of the already stated values is correct."
)
SH("Project type and feature recognition")
P(
    "The classifier uses configured regular-expression patterns to identify "
    "project categories and selected features. Project categories include "
    "E-commerce Website, Mobile Application, Web Application, Website and "
    "Digital Platform. Feature recognition includes course browsing, study "
    "materials access, product search, payment integration, shopping cart, "
    "order tracking, responsive design, user login and admin dashboard."
)
P(
    "The project type is inferred from supported wording and pattern order. "
    "It is therefore a rule-based classification result, not a general "
    "understanding of every possible project description."
)

# 10.3
H("10.3 Conflict Detection Methodology")
P(
    "Conflict detection checks selected requirement fields for contradictory "
    "statements. The purpose is to prevent the application from silently "
    "choosing one of two incompatible instructions."
)
table([
    ["Conflict field", "Detection approach", "Illustrative example"],
    ["Login", "Compares supported positive and negative login statements.", "Login is required / Login is not required."],
    ["Payment", "Compares supported payment-positive and payment-negative statements.", "Payment integration is required / Payment is not required."],
    ["Responsive design", "Checks for positive and negative responsive requirements.", "The website must be responsive / The website need not be responsive."],
    ["Budget", "Compares different amounts extracted from supported budget-related sentences.", "Budget is ₹20,000 / Budget is ₹30,000."],
    ["Deadline", "Compares different date strings in supported deadline-related statements.", "Deadline is 25 December / Deadline is 30 December."],
    ["Page count", "Compares different page-count values.", "The website should have 5 pages / 8 pages."],
    ["Technology", "Compares explicit supported technology choices in recognised phrases.", "Use Python / Use PHP."],
])
SH("Conflict result structure")
P(
    "A detected conflict is represented with a topic, the statements associated "
    "with that topic, and a status indicating that client clarification is "
    "required. This gives later processing stages a consistent structure to "
    "use when generating questions and building the project brief."
)
P(
    "For example, if two different budget amounts are detected, the analysis "
    "records the Budget topic and its conflicting statements. The project "
    "brief then represents the budget as requiring clarification instead of "
    "silently presenting one amount as final."
)
SH("False-positive prevention")
bullet("Repeated identical budget values are tested to ensure they do not become a false conflict.")
bullet("Repeated identical page counts are tested separately.")
bullet("Negative login wording is tested to ensure it is not treated as a positive login feature.")
bullet("Duplicate conflict statements are checked in the payment-conflict test scenarios.")
P(
    "The current implementation uses selected regular-expression patterns "
    "and simple value comparisons. It does not perform full semantic "
    "interpretation, advanced date normalisation or unrestricted contradiction "
    "reasoning. Statements outside the supported patterns may need manual review."
)

# 10.4
H("10.4 Evidence Traceability and Clarification")
P(
    "Evidence traceability connects the analysis result to information found "
    "in the original client request. This makes the generated result easier "
    "to review because a user can inspect the source statement associated "
    "with a detected requirement or conflict."
)
table([
    ["Evidence status", "Purpose"],
    ["Confirmed", "Represents a statement identified as a confirmed requirement."],
    ["Conflict", "Represents a statement involved in a detected contradiction."],
    ["Structured", "Represents a derived project type or feature with its supporting source."],
    ["Unclear", "Represents a vague expression identified in the request."],
    ["Missing", "Represents a field for which no source statement is available."],
])
P(
    "For missing fields, the evidence record can have a null source because "
    "there is no corresponding statement in the request. For conflicting "
    "fields, the system can retain the individual statements and associate "
    "them with the relevant conflict topic."
)
SH("Why traceability matters")
bullet("It helps reviewers verify whether a detected detail came from the request.")
bullet("It makes contradictory statements visible instead of hiding them.")
bullet("It helps distinguish a derived feature from a directly quoted requirement.")
bullet("It provides context for client clarification questions.")
bullet("It supports review of the generated project brief before planning begins.")

# 10.5
H("10.5 Question Prioritisation and Deliverables")
SH("Clarification question generation")
P(
    "The question-generation module prepares questions using conflict topics, "
    "missing fields and configured vague expressions. Questions are intended "
    "to help a project team obtain the information needed to prepare a more "
    "reliable brief."
)
table([
    ["Question source", "Question behaviour"],
    ["Detected conflict", "Creates a question asking which conflicting requirement should be followed."],
    ["Missing budget", "Asks the client to specify the project budget."],
    ["Missing deadline", "Asks the client to provide a target deadline."],
    ["Missing technology", "Asks which technology or stack should be used."],
    ["Missing page count", "Asks for the expected number of website pages when applicable."],
    ["Vague expression", "Asks the client to explain what the expression means in practical terms."],
])
P(
    "Conflict questions are assigned High priority. Missing-field questions "
    "also use configured priority levels, with important planning fields "
    "such as budget, deadline, technology and page count receiving High "
    "priority. Other configured questions can receive Medium priority. "
    "The final list is ordered so higher-priority questions appear first."
)
P(
    "Duplicate reduction uses a case-insensitive set of question text to "
    "avoid presenting the same clarification question repeatedly. The "
    "question generator also avoids adding an unnecessary vague-deadline "
    "question when a deadline is already missing or involved in a conflict."
)
SH("Suggested deliverables")
P(
    "The deliverables module starts with a baseline checklist containing "
    "a project requirements document, UI/UX design and wireframes, "
    "application development, functional testing and final project "
    "documentation. It then adds items based on the detected project type "
    "and supported features."
)
table([
    ["Detected project condition", "Example suggested deliverables"],
    ["Website or web application", "Website pages and navigation; browser compatibility testing."],
    ["Responsive design", "Responsive layout verification."],
    ["Mobile application", "Mobile screen designs; device compatibility testing; mobile application build."],
    ["User login", "Authentication and access-control implementation."],
    ["Payment integration", "Payment integration and transaction-flow testing."],
    ["Product search", "Product search functionality."],
    ["Shopping cart", "Shopping cart functionality."],
    ["Order tracking", "Order tracking functionality."],
    ["Admin dashboard", "Admin dashboard functionality."],
])
P(
    "These are suggested planning items generated from recognised project "
    "details. They are not automatically approved contractual deliverables "
    "and should be reviewed against the final client agreement."
)

# 10.6
H("10.6 Project Brief and Export Design")
SH("Structured project brief")
P(
    "The project brief module combines the analysis result with selected "
    "details extracted from the original request. The generated structure "
    "contains project type, project overview, budget, target audience, "
    "deadline, page count, technology, login requirement, features and "
    "fields that need client clarification."
)
P(
    "Where a supported conflict exists for budget, deadline, page count or "
    "technology, the corresponding brief field is marked as requiring "
    "clarification. Login status can be represented as Required, Not required, "
    "Not specified or Needs clarification depending on the detected information."
)
SH("Markdown rendering")
P(
    "The Markdown renderer creates a readable document with a Project Brief "
    "heading, Project Overview, Project Details, a Needs Client Clarification "
    "section when applicable, and a Deliverables checklist. Deliverable "
    "checkboxes allow the exported document to be used as a review checklist."
)
SH("JSON export")
P(
    "The JSON export serialises the structured analysis result with readable "
    "indentation and Unicode preservation. The export function validates "
    "that the supplied input is a dictionary and disallows non-standard "
    "NaN values. This format is useful when another program needs to inspect "
    "the analysis fields."
)
SH("Markdown export")
P(
    "The Markdown export checks that the result contains a valid project "
    "brief and a deliverables list before rendering the document. This "
    "validation helps avoid generating a brief from an incomplete or "
    "incorrectly structured result."
)
SH("PDF export")
P(
    "The PDF export module generates a downloadable project report "
    "containing the analysis, conflicts, evidence, clarification "
    "questions, edited project brief and suggested deliverables. "
    "Completed/Pending deliverable status is included in the report. "
    "PDF generation is implemented in engine/pdf_export.py using "
    "ReportLab."
)
table([
    ["Export format", "Main use"],
    ["PDF", "Downloadable project report and deliverable status."],
    ["JSON", "Structured machine-readable analysis data."],
    ["Markdown", "Readable project brief and deliverables checklist."],
])

# 10.7
H("10.7 Module-Level Implementation Details")
P(
    "The project separates responsibilities across modules. This structure "
    "makes the processing pipeline easier to understand and allows individual "
    "parts to be tested independently."
)
table([
    ["Module", "Implementation responsibility"],
    ["engine/backend.py", "Validates the request, coordinates classification and supporting modules, and assembles the final result."],
    ["engine/extractor.py", "Splits request text into sentences, finds configured vague terms and extracts supported requirement statements."],
    ["engine/classifier.py", "Identifies project type and features, classifies confirmed, unclear and missing information, and incorporates conflict topics."],
    ["engine/conflicts.py", "Checks selected fields for contradictory statements and creates structured conflict records."],
    ["engine/evidence.py", "Builds evidence records for confirmed, conflicting, structured, unclear and missing information."],
    ["engine/questions.py", "Generates clarification questions, assigns priorities and removes duplicates."],
    ["engine/deliverables.py", "Builds a baseline and project-specific suggested deliverables list."],
    ["engine/brief.py", "Builds the structured brief and renders it as Markdown."],
    ["engine/exports.py", "Validates and serialises JSON and Markdown export data."],
    ["engine/pdf_export.py", "Generates PDF reports from analysis results, edited brief values and deliverable statuses."],
    ["app.py", "Provides the Streamlit interface for entering requests and reviewing analysis results."],
])
SH("Backend orchestration")
P(
    "The backend acts as the central coordination point. It validates that "
    "the incoming request is a non-empty string, invokes the classification "
    "workflow, obtains conflict information, and prepares evidence, "
    "clarification questions, prioritised questions and suggested deliverables. "
    "It then builds the project brief and returns these items as a combined "
    "analysis result."
)
P(
    "This separation keeps the user interface from needing to implement "
    "every extraction and classification rule itself. The processing "
    "responsibilities remain inside the engine modules."
)

# 10.8
H("10.8 Sample Case Study and Expected Decisions")
P(
    "The following case study illustrates how a request containing both "
    "useful project details and contradictory information can be processed. "
    "It is an explanatory scenario and does not claim that every possible "
    "sentence variation will be recognised."
)
P("<b>Sample client request:</b>")
P(
    "Build a website for students. "
    "The website should allow students to browse courses and access study materials. "
    "Budget is ₹20,000. Budget is ₹30,000. "
    "Deadline is 25 December 2026. "
    "The website should have 5 pages. "
    "Login is required. Login is not required. "
    "Use Python or PHP for the backend."
)
SH("Analysis interpretation")
table([
    ["Request detail", "Interpretation"],
    ["Build a website for students", "Website project with a student audience."],
    ["Browse courses", "Course Browsing feature."],
    ["Access study materials", "Study Materials Access feature."],
    ["Budget ₹20,000 and ₹30,000", "Budget conflict; client confirmation required."],
    ["Deadline 25 December 2026", "Explicit deadline information."],
    ["5 pages", "Page count information."],
    ["Login required and not required", "Login conflict; client confirmation required."],
    ["Use Python or PHP", "Technology choice requires client clarification."],
])
SH("Expected review decisions")
bullet("The project team should confirm which budget amount is correct.")
bullet("The client should decide whether user login is required.")
bullet("The confirmed deadline and page count can be reviewed in the generated brief.")
bullet("Course browsing and study-material access can be reviewed as detected features.")
bullet("Suggested deliverables should be checked against the client's final approved scope.")
P(
    "This case study demonstrates why conflict handling is important. "
    "A project brief should not present a disputed budget or login decision "
    "as if it were already confirmed. The clarification workflow makes "
    "these unresolved decisions visible before project planning proceeds."
)


# 11 screenshots
H("11. Application Screenshots")
P(
    "The following screenshots show the implemented application interface "
    "and its major analysis and project-brief features."
)
screenshots = [
    ("01_main_interface.png", "Figure 1. Main Interface"),
    ("02_project_brief.png", "Figure 2. Generated Project Brief"),
    ("03_markdown_preview.png", "Figure 3. Markdown Preview"),
    ("04_deliverables.png", "Figure 4. Suggested Project Deliverables"),
    ("05_editable_brief.png", "Figure 5. Editable Project Brief"),
    ("06_clarification_questions.png", "Figure 6. Client Clarification Questions"),
    ("07_evidence_traceability.png", "Figure 7. Evidence Traceability"),
    ("08_conflict_detection.png", "Figure 8. Conflict Detection"),
]
for filename, caption in screenshots:
    path = SCREENSHOTS / filename
    if not path.is_file():
        raise FileNotFoundError(f"Missing screenshot: {path}")
    with PILImage.open(path) as im:
        iw, ih = im.size
    max_w, max_h = 16.5*cm, 16.0*cm
    scale = min(max_w / iw, max_h / ih)
    img = Image(str(path), width=iw*scale, height=ih*scale)
    story.append(PageBreak())
    story.append(Spacer(1, 0.4*cm))
    story.append(KeepTogether([
        img,
        Spacer(1, 8),
        Paragraph(escape(caption), styles["CaptionCustom"])
    ]))

# 12
story.append(PageBreak())
H("12. Installation and Execution Guide")
P("Prerequisites:")
bullet("Python 3 installed.")
bullet("Git, if cloning the repository.")
P("Clone the repository and enter the project directory:")
story.append(Preformatted(
    "git clone https://github.com/anjaleeborhade3/BriefReady.git\n"
    "cd BriefReady",
    styles["CodeCustom"]
))
P("Create and activate a virtual environment:")
story.append(Preformatted(
    "python3 -m venv .venv\n"
    "source .venv/bin/activate",
    styles["CodeCustom"]
))
P("Install the project dependencies:")
story.append(Preformatted(
    "pip install -r requirements.txt",
    styles["CodeCustom"]
))
P("Start the Streamlit application:")
story.append(Preformatted(
    "streamlit run app.py",
    styles["CodeCustom"]
))
P(
    "The application should then be available at the local address shown "
    "in the Streamlit terminal output."
)

# 13
H("13. Implemented Round 3 Improvements and Remaining Work")
P(
    "The following Round 3 improvements are implemented and covered by "
    "the project's local automated tests. Remaining development directions "
    "are listed separately and are not presented as completed."
)

SH("13.1 Reusable Project Templates")
bullet("Website starter template.")
bullet("E-commerce Website starter template.")
bullet("Mobile Application starter template.")
bullet("Template selection and unknown-template validation are covered by tests.")

SH("13.2 Conflict Resolution and State Synchronization")
bullet("Users can resolve detected conflicts through explicit decisions.")
bullet("Selected decisions update the editable project brief.")
bullet("Unresolved conflicts remain available for user confirmation.")
bullet("Deliverable checkbox state is synchronized across page navigation.")
bullet("Matching completed deliverable status is preserved during conflict resolution.")

SH("13.3 PDF Export")
bullet("The application generates a downloadable PDF project report.")
bullet("The PDF includes analysis, conflicts, evidence, clarification questions, "
       "the editable brief and suggested deliverables.")
bullet("Edited brief values and Completed/Pending deliverable status are included.")

SH("13.4 Remaining Round 3 Work")
bullet("Expand requirement extraction for additional sentence structures and categories.")
bullet("Extend conflict detection to more project fields and indirect contradictions.")
bullet("Explore Hindi and Marathi language support; this is not claimed as implemented.")
bullet("Improve contextual understanding while preserving evidence traceability.")
# 14
H("14. Current Limitations and Future Scope")
bullet("The current engine is rule-based and depends on the patterns and categories implemented.")
bullet("Conflict detection covers selected fields rather than every possible contradiction.")
bullet("Complex context, implied meaning and domain-specific language may require additional rules or a more advanced language-processing approach.")
bullet("The current implementation uses Streamlit instead of the originally proposed separate frontend and API architecture.")
bullet(f"Application commit: {HEAD_FULL}. Local origin/main reference: {TRACKING_REF}.")
bullet("After reboot on 28 December 2026, the public app loaded. A sample brief, conflict decisions, navigation, edits, checklist and downloaded JSON, Markdown and PDF were verified. Live exports matched local results.")
P(
    "Future work can focus on expanding rule coverage, improving extraction "
    "accuracy, expanding existing templates with more categories, strengthening validation, and "
    "evaluating an optional advanced language-processing layer."
)

# 15
H("15. Conclusion")
P(
    "BriefReady demonstrates a structured approach to analysing informal "
    "project requests before development begins. The current application "
    "identifies supported requirements, highlights selected conflicts and "
    "information gaps, generates clarification questions, and prepares an "
    "editable project brief with export options."
)
P(
    "The project has a modular Python implementation, a Streamlit interface, "
    f"and a local automated test result of {args.test_count} passed tests. The remaining Round 3 "
    "directions provide a path toward stronger requirement understanding, "
    "more advanced ambiguity detection, and further expansion of the implemented project templates."
)
P(
    "<b>Project repository:</b> "
    '<link href="https://github.com/anjaleeborhade3/BriefReady" '
    'color="#24618A">GitHub - BriefReady</link>'
)
P(
    "<b>Application:</b> "
    '<link href="https://briefready-anjali.streamlit.app/" '
    'color="#24618A">BriefReady Live Application</link>'
)

doc = SimpleDocTemplate(
    str(OUTPUT),
    pagesize=A4,
    rightMargin=2*cm,
    leftMargin=2*cm,
    topMargin=1.8*cm,
    bottomMargin=2*cm,
    title="BriefReady - Round 3 Project Progress Report",
    author="Anjali Borhade",
    subject="CodeWarriors India 2026",
)

with OUTPUT.open("xb") as output_stream:
    doc.filename = output_stream
    doc.build(story, onFirstPage=footer, onLaterPages=footer)

print("PDF CREATED SUCCESSFULLY")
print(f"File: {OUTPUT}")
print(f"Size: {OUTPUT.stat().st_size:,} bytes")
print("Screenshots embedded: 8")
