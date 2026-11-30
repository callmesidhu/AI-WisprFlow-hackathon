# Implementation status

Updated 29 November 2026 after repository and Compose verification.

## P0 status

| Area | Status | Evidence / limitation |
|---|---|---|
| Mobile-first Flutter field notebook | Implemented | Landing page is `/`; the working notebook is `/home`; reports, report detail, follow-ups, settings, quick report and conversations have explicit GoRouter paths. This landing-first routing is an intentional adaptation to the owner's request. |
| Voice and dictation | Implemented, hardware check outstanding | Browser microphone capture sends bounded mono 16 kHz WAV to the backend. Quick Report remains an editable transcript field suitable for external dictation/paste. Real device, accent and speaker quality need human evaluation. |
| Conversation, clarification and confirmation | Implemented | LangGraph routes bounded interpretation, validation, read-only retrieval and help. Writes require a server proposal and a current revision/proposal ID; corrections invalidate old proposals. |
| Persistence and follow-ups | Implemented | MongoDB stores worker-scoped synthetic households, sessions and visit/follow-up aggregates. Create, reschedule and complete operations use the confirmation gate. Backend tests cover idempotency, stale revisions and scheduling approval. |
| Translation and spoken output | Implemented through provider adapters and labelled sample | English is canonical; translated views do not overwrite records. Live provider capability reporting means configured, not guaranteed provider availability. No live provider call was made during this verification. |
| Key-free startup and sample journey | Verified | An isolated Compose project started with an empty `SARVAM_API_KEY`; the key-free smoke journey saved the sample visit, translated it, restarted its Mongo/API services and re-read the same report/follow-up. |
| Accessibility and UI | Implemented | English, Hindi and Malayalam UI resources; native script fonts; larger Inter typography; reduced-motion handling; responsive landing tests at 390px/1440px and 200% text scaling. |
| Reproducible checks and docs | Implemented | Pinned development requirements, tests, Ruff, README commands, API/provider/privacy docs, demo script, and this status report. |

## P1 / P2 and known limitations

- In-app due/overdue follow-up status is implemented. No browser push, background alarm, calendar integration or `.ics` export is claimed.
- No offline draft persistence, print/PDF report export, public HTTPS deployment, native Android package, supervisor analytics, official integration or production identity system.
- Only English, Malayalam and Hindi are exposed. A provider key does not prove a modality is currently available or language quality is suitable; no unsupported language is presented as tested.
- The live provider key is present in the pre-existing local Compose service's capability response. Its value was not read, logged or used for provider requests during this verification. External provider cost/availability and bilingual quality remain owner validation tasks.
- All stored example households and observations must remain fictional. The cookie is a demo sandbox, not a production health-record identity system. Unsent text can be lost when a tab closes; microphone use requires localhost or HTTPS.
- The root route is a public landing page and the notebook Home is `/home`; this differs from the original `/` Home route in `plan.md` by explicit product direction.

## Verification run

- `..\.venv\Scripts\python.exe -m pytest -q` from `backend/` — **23 passed**; two upstream AnyIO/LangGraph deprecation warnings.
- `..\.venv\Scripts\ruff.exe check app tests` from `backend/` — **passed**.
- `flutter test` from `frontend/` — **6 passed**, including responsive landing layout and 200% text scaling.
- `flutter analyze` from `frontend/` — **no issues**.
- `flutter build web --release` from `frontend/` — **passed**.
- `..\.venv\Scripts\python.exe scripts\browser_check.py --url http://localhost:3001` — **passed** in Chrome: landing CTA, sample flow, report reload, Follow-ups route and no page errors.
- `.venv\Scripts\python.exe scripts\smoke_check.py --url http://localhost:3001 --restart --compose-project ashasathi-verify` against an isolated, key-free Compose project — **passed**, including saved data after service restart.
- `docker compose` built the API and Flutter/Nginx web image from the existing dependency locks. The frontend build emits Flutter's benign Material/Cupertino icon-font and wasm dry-run notices.

## Provider and release gates

- `.env.example` contains placeholders only. `SARVAM_API_KEY` belongs in the backend environment; it must never be copied into a Flutter bundle or committed.
- Live Sarvam was exercised through Chrome with six generated Malayalam recordings delivered through a virtual microphone. Clarification, the 9-to-10 correction, explicit approval, the confirmed English record, Hindi output, playback response and persisted schedule retrieval passed. The test checked the visit day independently of symptom onset.
- A fresh public GitHub clone built with no .env or keys and a separate Mongo volume. Port 3013 isolated this check from the configured app on 3000. The smoke test passed after restarting Mongo and FastAPI.
- Android APK v1 was signed, installed on an Android 16 emulator, and opened the real notebook over the PC network address. The APK is linked from README. A physical Android device, native microphone and speaker quality still need the owner’s check.
- Desktop Wispr Flow was running. Pasting into the real Quick report field and submitting it to FastAPI passed. Actual human dictation and bilingual fidelity remain unverified. One live translation used a gendered Hindi noun for an unspecified child. Review translated wording before showing it.
- Original work and the installable APK are pushed to public GitHub. The supplied key was absent from all scanned Git objects. Rotate that key after testing because it appeared in chat.
- The owner is recording the human demo later. YouTube upload and the single competition submission are pending. No public hosting was requested for the LAN deployment.

The final Android installer uses native AudioRecord behind the same Flutter record/stop controls. Android recording and empty-turn recovery were verified in the emulator.

30 November follow-up: live conversations now detect the end of a turn from microphone input, send automatically, and listen again after the spoken reply. The live level indicator and reply size animate with reduced-motion support. Quick Report keeps editable transcripts, and live conversation offers Type instead and Pause conversation. The revised APK exposes native microphone levels. Full six-turn automatic Chrome integration passed.

30 November follow-up: microphone language defaults to automatic detection per turn for English, Malayalam and Hindi. Replies follow the detected language unless a fixed reply language is selected or the worker explicitly requests a translation. The interface language stays independent. Tab content fades in while the header and navigation stay fixed, with transitions disabled when reduced motion is requested.

30 November follow-up: conversation shows recent turns inline, distinct microphone and reply states, and structured review fields. Corrections highlight the fields that changed and show the previous schedule. Confirm, discard, and type controls can interrupt listening. A lost response can retry the same turn, and translation no longer introduces the specific incorrect female-child wording seen in the Hindi demo. New extraction checks retry incomplete visit interpretations and ground explicit tomorrow requests in Kolkata time.

30 November branding update: APK 1.1 ships the AshaSathi launcher mark and a native splash. The web app serves dedicated favicon, home-screen, and splash assets. A temporary HTTPS preview runs a separate key-free demo with its own MongoDB volume. The preview hostname depends on the current tunnel process.

30 November deadline update: Live conversation handles open questions, current weather for a confirmed city, new household visits, and follow-ups in natural language. The configured Gemini adapter is preferred for conversational extraction and answer text, with Sarvam as a fallback and for speech. Reminder details survive short clarification answers. Saved reports export to CSV or a Unicode browser print view for PDF. The public preview remains a separate key-free sample instance.

30 November voice preview update. The temporary HTTPS instance now reads the existing server-side Sarvam and Gemini settings and keeps its separate demonstration database. It caps upstream calls, and the guided sample remains available when live replies reach that cap. The conversation shows a spoken-replies switch, enables speech by default for new users, and preserves an existing mute preference. Typing mode shows a message prompt. The sample visit also appears as an editable suggestion when live features are configured. A clean Compose launch still offers the guided sample without keys.
