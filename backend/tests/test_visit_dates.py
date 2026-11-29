from datetime import timedelta

import pytest

from app.calendar import today
from app.models import Extraction
from app.visit_dates import ground_visit


@pytest.mark.parametrize(
    "text",
    [
        "ഇന്ന് അഞ്ജലിയുടെ വീട്ടിൽ പോയി. കുട്ടിക്ക് ഇന്നലെ മുതൽ പനിയുണ്ട്.",
        "आज अंजलि के घर गई। बच्चे को कल से बुखार है।",
        "I visited Anjali today. Her family reported fever since yesterday.",
        "I visited Anjali today and the family reported a fever since yesterday.",
    ],
)
def test_onset_is_not_visit_date(text):
    wrong = Extraction(intent="record_visit", visit_day=today() - timedelta(days=1))
    assert ground_visit(wrong, text).visit_day == today()
