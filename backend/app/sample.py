"""Finite, labelled demonstration phrases. Unknown input never invents a visit."""

import re
from datetime import timedelta

from .calendar import today
from .models import Extraction

FEVER = "Family reported that the child has had fever since yesterday."
ROUTINE = "Worker reported a routine check-in."
EN_VISIT = "I visited Anjali today. The family reported the child has had fever since yesterday. They have not visited the health centre. Visit again tomorrow."
ML_VISIT = "ഇന്ന് അഞ്ജലിയുടെ വീട്ടിൽ പോയി. കുട്ടിക്ക് ഇന്നലെ മുതൽ പനിയുണ്ടെന്ന് വീട്ടുകാർ പറഞ്ഞു. ആരോഗ്യകേന്ദ്രത്തിൽ പോയിട്ടില്ല. നാളെ വീണ്ടും പോകണം."
HI_VISIT = "आज अंजलि के घर गई। परिवार ने बताया कि बच्चे को कल से बुखार है। स्वास्थ्य केंद्र नहीं गए हैं। कल फिर जाना है।"
SAMPLES = {
    "en-IN": [
        EN_VISIT,
        "Tomorrow at nine AM",
        "Change it to ten AM",
        "Yes, save it",
        "Show this in Hindi",
        "Who should I visit tomorrow?",
    ],
    "ml-IN": [
        ML_VISIT,
        "രാവിലെ ഒമ്പത് മണിക്ക്",
        "ഒമ്പത് വേണ്ട, രാവിലെ പത്ത് മണിക്ക് മാറ്റൂ",
        "അതെ, സേവ് ചെയ്യൂ",
        "ഈ റിപ്പോർട്ട് ഹിന്ദിയിൽ കാണിക്കൂ",
        "നാളെ ആരുടെ വീട്ടിലാണ് പോകേണ്ടത്?",
    ],
    "hi-IN": [
        HI_VISIT,
        "सुबह नौ बजे",
        "सुबह दस बजे कर दो",
        "हाँ, सहेजें",
        "इसे हिंदी में दिखाओ",
        "कल किसके घर जाना है?",
    ],
}


def norm(text):
    return re.sub(r"[.!?,।]+", "", text.casefold()).strip()


def sample_extract(text):
    key = norm(text)
    for phrases in SAMPLES.values():
        if key not in list(map(norm, phrases)):
            continue
        index = list(map(norm, phrases)).index(key)
        tomorrow = today() + timedelta(days=1)
        if index == 0:
            return Extraction(
                intent="record_visit",
                household="Anjali",
                visit_day=today(),
                observations=[{"text_en": FEVER, "reported_by": "family"}],
                health_centre_visited=False,
                requested_follow_up=True,
                due_day=tomorrow,
            )
        if index in [1, 2]:
            return Extraction(
                intent="update_draft", due_time="09:00" if index == 1 else "10:00"
            )
        if index == 4:
            return Extraction(intent="translate_report", target_locale="hi-IN")
        if index == 5:
            return Extraction(intent="list_followups", due_day=tomorrow)
    if key == norm("Visited Lakshmi today, routine check-in, no follow-up requested."):
        return Extraction(
            intent="record_visit",
            household="Lakshmi",
            visit_day=today(),
            observations=[{"text_en": ROUTINE, "reported_by": "worker"}],
            requested_follow_up=False,
        )
    return Extraction(intent="help")
