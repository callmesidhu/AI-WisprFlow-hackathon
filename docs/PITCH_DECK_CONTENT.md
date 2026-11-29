# AshaSathi
One voice. Every language. Better care.

## The visit is over. The paperwork is still ahead.
A worker leaves a fictional household with three things to carry forward. The family reported a child's fever. They have yet to visit the health centre. The worker plans to return tomorrow. A note in one language and a reminder in another app leave room for a missed detail.

## Start with Malayalam-speaking ASHA workers
A worker in Kerala can describe a visit in Malayalam and keep the report in English. A Hindi-speaking colleague can read a translated view of the same confirmed record. India has over 10.40 lakh ASHAs according to the Press Information Bureau on 20 September 2026. That is the national workforce context. Our first proposed pilot is one local team.

Source: [PIB, The Last-Mile Architects of Rural Transformation](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2312619)

## The worker decides what gets saved
Speak the visit. AshaSathi asks what time to return. Correct nine to ten and listen to the updated proposal in Malayalam. Approve once. The English report and follow-up share a single MongoDB record. Ask for Hindi or ask whose home to visit tomorrow. Both answers come from that record.

## What each visit depends on
Flutter captures short audio turns. Sarvam supplies transcription, structured inference, translation and speech synthesis. LangGraph validates the proposal and FastAPI enforces approval before MongoDB saves it. Wispr Flow can supply external dictation into the editable Quick Report field.
Cloud cost follows audio seconds, model tokens and translated or synthesized characters. During a pilot we would meter cost per approved visit and set a spending cap. A failure leaves the draft available for retry. Missing credentials leave a labelled sample available for evaluation.

## Proposed launch
Invite one ASHA facilitator and five Malayalam-speaking volunteers to rehearse fictional visits. Observe correction rate, time to approved report and whether workers retrieve the correct follow-up after reopening the app. Ask bilingual reviewers to check names, negation, dates and attribution. Expand to a second team only after correcting recurrent errors. Using real households would require program approval and privacy, security and clinical workflow review.
