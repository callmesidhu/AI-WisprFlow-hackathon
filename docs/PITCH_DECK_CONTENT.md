# AshaSathi pitch deck

The [submission PDF](../output/pdf/AshaSathi-pitch.pdf) is the eight-slide Round 2 deck for Wispr Flow × Scaler's Build for Bharat hackathon. Rebuild it with `python scripts/build_pitch.py` and ReportLab.

## Problem and experience

An ASHA worker may hear the household's account in Malayalam, need an English record, and have to keep a return date in a separate place. In AshaSathi she speaks or types, answers a clarifying question, and approves the corrected report and follow-up. The prototype supports English, Malayalam and Hindi, spoken replies, an editable Quick Report and PDF or CSV export.

## User and buyer

The first users are one Malayalam-speaking Kerala team and its facilitator. A community-health NGO or implementing partner is the proposed buyer. The proposed fixed-price pilot includes onboarding, support and capped voice use. Workers get access free of charge. Renewal and active-team pricing would depend on measurable savings and the cost per approved visit. India's workforce of more than 10.40 lakh ASHAs is national context, as of 31 December 2025. [Press Information Bureau backgrounder, 20 September 2026](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2312619)

## Dependencies

Sarvam supplies speech and translation. Gemini interprets the conversation, with Sarvam as a fallback. Wispr Flow can dictate into the editable field. Flutter, FastAPI, LangGraph and MongoDB run the notebook and save approved actions. The prototype supports typing when conversation services are available and includes a key-free guided demo. Live voice needs internet and working providers.

## Proposed four-week pilot

Recruit five ASHA workers and one facilitator through a Kerala health NGO. Compare the existing workflow and AshaSathi using synthetic visits. Measure time to approval, check critical fields, and test whether workers can retrieve scheduled follow-ups. Proposed expansion targets are 20% lower median reporting time and accuracy on critical fields in ten final practice reports, along with a sponsor for the next team. Real records require program, privacy and security review and agreed data-handling rules.
