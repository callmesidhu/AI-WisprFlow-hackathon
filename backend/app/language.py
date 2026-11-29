import re

from .errors import Problem
from .provider import provider
from .sample import FEVER, ROUTINE


def words(locale, en, ml, hi):
    return {"en-IN": en, "ml-IN": ml, "hi-IN": hi}[locale]


PHRASES = {
    FEVER: (
        "കുട്ടിക്ക് ഇന്നലെ മുതൽ പനിയുണ്ടെന്ന് വീട്ടുകാർ പറഞ്ഞു.",
        "परिवार ने बताया कि बच्चे को कल से बुखार है।",
    ),
    ROUTINE: (
        "പതിവ് സന്ദർശനം നടത്തിയെന്ന് പ്രവർത്തക അറിയിച്ചു.",
        "कार्यकर्ता ने नियमित मुलाकात की जानकारी दी।",
    ),
    "Follow-up household visit": ("തുടർ ഗൃഹസന്ദർശനം", "अनुवर्ती गृह भ्रमण"),
}


def translate_text(text, locale, mode):
    if locale == "en-IN":
        return text
    if mode == "sample":
        if text not in PHRASES:
            raise Problem(
                422,
                "SAMPLE_TRANSLATION_UNAVAILABLE",
                "This phrase is outside the sample dictionary.",
            )
        return words(locale, text, *PHRASES[text])
    result = provider.call(
        "/translate",
        json={
            "model": "sarvam-translate:v1",
            "input": text,
            "source_language_code": "en-IN",
            "target_language_code": locale,
        },
    )
    value = result.get("translated_text")
    if not isinstance(value, str) or not value.strip():
        raise Problem(
            502,
            "TRANSLATION_UNAVAILABLE",
            "Translation unavailable. The English source is available.",
        )
    return preserve_unspecified_child(text, value) if locale == "hi-IN" else value


def preserve_unspecified_child(source, translated):
    if not re.search(r"\bchild\b", source, re.IGNORECASE) or re.search(
        r"\b(?:girl|boy|daughter|son|female|male|sister|brother|she|her|he|him|his)\b",
        source,
        re.IGNORECASE,
    ):
        return translated
    # Hindi बच्चे is the generic oblique form. The provider sometimes picks बच्ची,
    # which explicitly introduces a girl where the source only says child.
    translated = re.sub(
        r"बच्ची(?=\s+(?:को|से|के|की|का|में|ने|पर)(?:\s|[।,.]|$))", "बच्चे", translated
    )
    return translated.replace("बच्ची", "बच्चा")


def clinical_lines(data, locale, mode):
    lines = [
        translate_text(o["text_en"], locale, mode) for o in data.get("observations", [])
    ]
    centre = data.get("health_centre_visited")
    if centre is not None:
        lines.append(
            words(
                locale,
                "Health centre visited.",
                "ആരോഗ്യകേന്ദ്രത്തിൽ പോയി.",
                "स्वास्थ्य केंद्र गए।",
            )
            if centre
            else words(
                locale,
                "Health centre not visited.",
                "ആരോഗ്യകേന്ദ്രത്തിൽ പോയിട്ടില്ല.",
                "स्वास्थ्य केंद्र नहीं गए।",
            )
        )
    return lines
