"""Build the text-selectable AshaSathi submission deck with ReportLab."""

from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "frontend/assets/fonts"
for name, file in [
    ("Display", "PlayfairDisplay.ttf"),
    ("Body", "Inter.ttf"),
    ("Mono", "JetBrainsMono.ttf"),
]:
    pdfmetrics.registerFont(TTFont(name, str(FONTS / file)))

OUT = ROOT / "output/pdf/AshaSathi-pitch.pdf"
OUT.parent.mkdir(parents=True, exist_ok=True)
W, H = 900, 506
PAGES = 8
PAPER, INK, MUTED = "#FAF7F2", "#0B0B0B", "#5C5247"
CREAM, OLIVE, SAND = "#EDE6D6", "#5E7153", "#D9CFBA"
PIB = "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2312619"
EVENT = "https://hackos.scaler.com/wispr/"
REPO = "https://github.com/callmesidhu/AI-WisprFlow-hackathon"

c = Canvas(str(OUT), pagesize=(W, H), pageCompression=1)
c.setTitle("AshaSathi - India Runs on Voice")
c.setAuthor("S Sidharth")
c.setCreator("AshaSathi")
c.setSubject("Wispr Flow × Scaler Build for Bharat, Round 2")


def rect(x, y, width, height, color):
    c.setFillColor(HexColor(color))
    c.rect(x, H - y - height, width, height, fill=1, stroke=0)


def text(x, y, copy, size=18, width=784, font="Body", color=INK):
    c.setFont(font, size)
    c.setFillColor(HexColor(color))
    for paragraph in copy.split("\n"):
        for line in simpleSplit(paragraph, font, size, width):
            c.drawString(x, H - y - size, line)
            y += size * 1.37
    return y


def link(x, y, label, url, color=MUTED, size=12):
    text(x, y, label, size, color=color)
    width = pdfmetrics.stringWidth(label, "Body", size)
    c.linkURL(url, (x, H - y - size - 4, x + width, H - y + 2))


def page(number, dark=False):
    c.bookmarkPage(f"slide-{number}")
    rect(0, 0, W, H, INK if dark else PAPER)
    color = SAND if dark else MUTED
    if number > 1:
        text(54, 29, "AshaSathi", 15, 200, "Display", color)
    text(793, 32, f"{number:02} / {PAGES:02}", 11, 70, "Mono", color)


def title(copy, dark=False):
    return text(54, 73, copy, 37, 792, "Display", PAPER if dark else INK)


def rows(items, start=149, gap=92, dark=False):
    for index, (label, body) in enumerate(items):
        y = start + index * gap
        rect(54, y, 792, 1, MUTED if dark else SAND)
        text(54, y + 14, label, 21, 225, "Display", PAPER if dark else INK)
        end = text(300, y + 18, body, 17, 546, color=CREAM if dark else INK)
        if end > y + gap + 1:
            raise ValueError(f"Row exceeds reserved space on slide {c.getPageNumber()}: {label}")


def end():
    c.showPage()


page(1, dark=True)
text(54, 93, "AshaSathi", 70, 555, "Display", PAPER)
text(56, 196, "A voice-first notebook\nfor ASHA workers", 32, 530, "Display", PAPER)
text(
    56, 315,
    "Speak after a household visit. Review an English report and save the follow-up you agreed to.",
    19, 465, color=CREAM,
)
link(56, 434, "Wispr Flow × Scaler   /   India Runs on Voice   /   Build for Bharat", EVENT, SAND)
text(56, 456, "Round 2 working prototype", 11, 390, "Mono", SAND)
rect(609, 52, 238, 402, CREAM)
c.drawImage(
    str(ROOT / "docs/media/home-mobile.png"),
    637, 60, width=182, height=386, preserveAspectRatio=True, anchor="c", mask="auto",
)
end()

page(2)
title("The work after a household visit")
text(
    54, 149,
    "An Accredited Social Health Activist (ASHA) hears the family’s account, records the visit and remembers when to return.",
    23, 756, "Display",
)
rows([
    ("Reporting friction", "The conversation may happen in Malayalam. A report or handover may need English, and typing on a small phone adds effort."),
    ("Follow-up friction", "A paper note, message or separate calendar can leave the visit details and return time in different places."),
], start=247, gap=76)
rect(54, 415, 792, 49, CREAM)
text(68, 427, "We’ll test whether a short spoken review makes a visit easier to document and find later.", 16, 765)
end()

page(3, dark=True)
title("What the worker does on her phone", dark=True)
rows([
    ("Speak or type", "She describes the visit in Malayalam. AshaSathi detects the language, asks for the missing return time and can read the reply aloud."),
    ("Correct and approve", "She changes 9 AM to 10 AM. AshaSathi shows the revised details and waits for her approval before saving."),
    ("Find it tomorrow", "The English report and follow-up stay linked. She can ask what’s due, view the report in Hindi, or export it to PDF or CSV."),
], start=152, gap=92, dark=True)
text(
    54, 451, "English, Malayalam and Hindi are supported in the prototype. Typing and mute are available.",
    13, 788, color=SAND,
)
end()

page(4)
title("First users and first buyers")
rect(54, 153, 335, 235, CREAM)
text(71, 173, "10.40 lakh+", 48, 301, "Display")
text(73, 250, "ASHA workers across India", 19, 293)
text(73, 301, "National workforce context\nAs of 31 December 2025", 15, 292, color=MUTED)
text(426, 160, "Use it", 24, 405, "Display")
text(426, 201, "Malayalam-speaking ASHA workers in one Kerala team. A facilitator can help with onboarding and review.", 18, 408)
text(426, 285, "Sponsor it", 24, 405, "Display")
text(426, 326, "A community-health NGO or implementing partner with a reporting workflow and a field-team budget.", 18, 408)
link(54, 444, "Source  ·  Press Information Bureau, 20 September 2026  ·  National workforce count", PIB)
end()

page(5)
title("A program pays if the workflow saves time")
rows([
    ("Offer", "Start with a fixed-price pilot that covers onboarding, support and a capped volume of voice use. Keep access free for frontline workers."),
    ("Why a buyer renews", "Compare time to an approved report and the share of scheduled follow-ups workers can retrieve on demand against the team’s current workflow."),
    ("Pricing and cost", "Track provider cost per approved visit, onboarding time and support costs. If the pilot earns a renewal, test pricing per active team."),
], start=151, gap=96)
text(54, 453, "Proposed commercial model. Willingness to pay and costs still need field validation.", 13, 792, color=MUTED)
end()

page(6)
title("Dependencies, costs and fallbacks")
rows([
    ("Live voice", "Sarvam handles transcription, translation and spoken replies. Wispr Flow can dictate into the editable Quick Report field."),
    ("App and storage", "Gemini interprets messages, with Sarvam as a fallback. Flutter runs the interface. FastAPI and LangGraph handle reviewed actions, and MongoDB saves them."),
    ("Cost or outage", "Cap upstream calls. If speech fails, type when the conversation service is available. If live providers are down, use the labelled, key-free guided demo."),
], start=150, gap=100)
text(54, 455, "Live voice requires internet and provider access. The public demo uses synthetic household data.", 13, 792, color=MUTED)
end()

page(7)
title("A Kerala pilot in three steps")
rows([
    ("Week 1 · Recruit", "Invite five Malayalam-speaking ASHA workers and one facilitator through a local health NGO. Rehearse scripted cases with synthetic records."),
    ("Weeks 2–3 · Test", "Compare time to an approved report against the current workflow. Verify names, dates and statements like ‘hasn’t visited,’ then test follow-up retrieval."),
    ("Week 4 · Decide", "Proposed targets: 20% lower median reporting time and accurate critical fields in all ten final practice reports. Expand if a partner sponsors the next team."),
], start=150, gap=94)
text(54, 449, "Before using real records, agree on data handling and complete a program, privacy and security review.", 13, 792, color=MUTED)
end()

page(8, dark=True)
title("Working prototype, next field test", dark=True)
rows([
    ("Verified in the build", "Browser tests exercised Malayalam speech and spoken replies. The guided workflow corrected a return time, saved a report, and reopened the persistent follow-up."),
    ("What to prove next", "Run the workflow with workers on their own phones. Measure speech accuracy in field conditions, time to approval and cost per approved visit."),
], start=154, gap=103, dark=True)
rect(54, 374, 792, 51, CREAM)
text(69, 387, "We’re looking for one Kerala implementation partner and an ASHA facilitator.", 17, 750)
link(54, 450, "Prototype source and setup on GitHub", REPO, SAND)
end()

c.save()
print(OUT)
