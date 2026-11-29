"""Rebuild the submission PDF with ReportLab from the project root."""

from pathlib import Path
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
FONT = ROOT / "frontend/assets/fonts"
for name, file in [
    ("Display", "PlayfairDisplay.ttf"),
    ("Body", "Inter.ttf"),
    ("Mono", "JetBrainsMono.ttf"),
]:
    pdfmetrics.registerFont(TTFont(name, str(FONT / file)))
OUT = ROOT / "output/pdf/AshaSathi-pitch.pdf"
OUT.parent.mkdir(parents=True, exist_ok=True)
W, H = 900, 506
c = Canvas(str(OUT), pagesize=(W, H), pageCompression=1)
c.setTitle("AshaSathi | Build for Bharat")
c.setAuthor("S Sidharth")
paper = "#FAF7F2"
ink = "#0B0B0B"
muted = "#5C5247"
cream = "#EDE6D6"
olive = "#5E7153"
sand = "#D9CFBA"


def rect(x, y, w, h, color):
    c.setFillColor(HexColor(color))
    c.rect(x, H - y - h, w, h, fill=1, stroke=0)


def text(x, y, copy, size=17, width=760, font="Body", color=ink, leading=None):
    c.setFont(font, size)
    c.setFillColor(HexColor(color))
    for para in copy.split("\n"):
        for line in simpleSplit(para, font, size, width):
            c.drawString(x, H - y - size, line)
            y += leading or size * 1.45
    return y


def page(n, background=paper, foreground=muted):
    rect(0, 0, W, H, background)
    text(44, 22, "AshaSathi", 18, 200, "Display", foreground)
    text(809, 27, f"{n:02} / 06", 10, 80, "Mono", foreground)


def end():
    c.showPage()


page(1)
text(48, 115, "AshaSathi", 62, 510, "Display")
text(50, 205, "One voice. Every language. Better care.", 23, 450, "Display")
text(
    50,
    288,
    "A field notebook that turns a spoken household visit into a worker-approved English report and a follow-up.",
    20,
    460,
)
text(
    50,
    451,
    "Wispr Flow × Scaler  /  Build for Bharat  /  Round 2",
    12,
    600,
    "Body",
    muted,
)
c.drawImage(
    str(ROOT / "docs/media/home-mobile.png"),
    610,
    25,
    width=196,
    height=424,
    mask="auto",
)
end()
page(2)
text(44, 77, "After a household visit", 42, 790, "Display")
text(
    44,
    158,
    "A worker has to keep the family’s words, the visit record and the return time together.",
    26,
    750,
    "Display",
)
rect(44, 289, 4, 130, olive)
text(
    65,
    286,
    "“The family said the child has had fever since yesterday. They haven’t visited the health centre. I’ll go again tomorrow.”",
    22,
    718,
    "Body",
)
text(65, 415, "Fictional example, paraphrased from Malayalam", 13, 700, "Body", muted)
end()
page(3)
text(44, 75, "Who would use it first?", 42, 800, "Display")
rect(44, 163, 336, 245, cream)
text(63, 192, "10.40 lakh+", 45, 310, "Display")
text(65, 272, "ASHA workers in India", 20, 280)
text(
    65,
    327,
    "National workforce reported by PIB in September 2026.",
    15,
    285,
    "Body",
    muted,
)
text(416, 170, "First users", 23, 400, "Display")
text(
    416,
    215,
    "A Malayalam-speaking worker in Kerala records a visit. A colleague can read a Hindi view while the English source stays available.",
    18,
    410,
)
text(
    416,
    350,
    "The proposed pilot starts with five volunteers and one facilitator.",
    16,
    415,
    "Body",
    muted,
)
source = "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2312619"
text(
    44,
    455,
    "Source: Press Information Bureau, 20 September 2026 · The Last-Mile Architects of Rural Transformation",
    12,
    815,
    "Body",
    muted,
)
c.linkURL(source, (41, 26, 838, 56), relative=0)
end()
page(4, ink, cream)
text(44, 65, "From a conversation to a return visit", 36, 820, "Display", paper)
steps = [
    (
        "Describe the visit",
        "The worker speaks Malayalam. The assistant resolves the fictional household and asks for the missing time.",
    ),
    (
        "Correct and approve",
        "She changes 9 AM to 10 AM. The assistant reads back the revised facts and waits for approval.",
    ),
    (
        "Return to the record",
        "The English report and reminder are saved together. She can ask for Hindi or retrieve tomorrow’s schedule.",
    ),
]
for i, (label, body) in enumerate(steps):
    y = 154 + i * 101
    text(44, y, f"0{i + 1}", 17, 60, "Mono", sand)
    text(105, y - 4, label, 21, 280, "Display", paper)
    text(398, y, body, 16, 454, "Body", cream)
end()
page(5)
text(44, 67, "Dependencies and cost", 40, 810, "Display")
rows = [
    (
        "Voice and language",
        "Sarvam transcribes short recordings, extracts visit fields, translates text and speaks the readback. Wispr Flow can dictate into the Quick Report field.",
    ),
    (
        "Approval and storage",
        "Flutter sends reviewed turns to FastAPI. LangGraph proposes actions. MongoDB stores the approved report and its reminder in one document.",
    ),
    (
        "Cost and outages",
        "Measure provider cost per approved visit. Cap pilot spending. On a failure the worker can retry with the draft intact. Judges can run a labelled sample without keys.",
    ),
]
for i, (label, body) in enumerate(rows):
    y = 157 + i * 104
    rect(44, y - 10, 812, 1, sand)
    text(44, y + 4, label, 20, 235, "Display")
    text(303, y + 4, body, 16, 540)
end()
page(6)
text(44, 70, "A Kerala pilot built around correction", 37, 825, "Display")
rows = [
    (
        "Recruit",
        "Invite one local facilitator and five volunteers to rehearse fictional visits on their own phones.",
    ),
    (
        "Observe",
        "Time each approved report. Count corrections and failed turns. Reopen the notebook and ask for the next visit.",
    ),
    (
        "Review and expand",
        "Have bilingual reviewers check names, negation, dates and attribution. Fix recurring errors before inviting a second team.",
    ),
]
for i, (label, body) in enumerate(rows):
    y = 157 + i * 80
    text(44, y, label, 20, 230, "Display")
    text(293, y, body, 16, 551)
rect(44, 409, 812, 61, cream)
text(
    59,
    423,
    "Real household use would require program approval and a privacy, security and clinical workflow review.",
    15,
    788,
)
end()
c.save()
print(OUT)
