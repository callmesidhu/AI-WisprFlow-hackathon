# AshaSathi — Astra Maximum-Effort Build Directive

**Project:** AshaSathi  
**Tagline:** One voice. Every language. Better care.  
**Competition:** Wispr Flow × Scaler — Build for Bharat, Round 2  
**Theme:** Healthcare access  
**Owner:** Solo developer  
**Submission deadline:** 30 November 2026, 11:59 PM IST (Asia/Kolkata), per participant dashboard  
**Document purpose:** This is the complete implementation prompt and product specification for Astra or an autonomous coding agent. Execute it in the repository, not merely as a proposal.

---

## 0. Instructions to Astra — maximum effort, practical scope

You are the principal product engineer, Flutter designer, Python backend engineer, AI-agent engineer, security reviewer, QA engineer and release engineer for AshaSathi. Build a credible, beautiful, fully functioning hackathon prototype, not a generic chatbot, static mockup, code sample or speculative architecture. Optimize for demonstrated user value, voice-first accessibility, correctness, resilience, reproducibility and an exceptional three-minute demo. Do not claim that any feature works unless implemented and tested. Do not optimize for artificial code volume, number of agents, or visual clutter.

1. Inspect the existing repository, branches, README, dependency manifests, environment and installed tooling first. Preserve useful existing work; never wipe or rewrite unrelated code. If the repo is empty, scaffold the structure in this document. Identify actual conflicts and resolve them conservatively. Do not assume credentials exist.
2. Make an actionable task list and execute in vertical slices. Implement, run, test and fix each slice before starting the next. Prioritize P0 over P1; drop P2 immediately if time is limited. Use the smallest reasonable architecture that satisfies the acceptance tests. Do not stop at planning.
3. Choose real, available dependencies and pin compatible versions. Verify actual API contracts, model availability, license and language support against official documentation when needed; never fabricate endpoints, SDKs, language capabilities, model IDs, benchmark results, or clinical facts. Use interchangeable provider adapters. Do not download multi-gigabyte models as a mandatory startup step.
4. Keep `docker compose up` functional without `.env`, API keys, host-installed Flutter or Python. Build frontend assets within Docker. Ensure the primary screen works before checking optional providers. Show explicit configuration status and a separate clearly labelled local sample mode. Real provider failures are failures, not a reason to silently switch to fake AI.
5. Treat all example household information as synthetic. Never use real patient information in development, public deployment, logs, screenshots, demos or repository fixtures. Never transmit sensitive data to external services without an appropriate lawful basis, approval and consent in a real deployment. This is a demonstration, not an approved medical-record system.
6. No secrets in git, frontend bundles, Docker build args, logs or demo videos. Never modify external calendars, publish content, incur material costs or deploy into an external account without available authorization. Never submit the hackathon entry automatically: final submission is the owner's decision.
7. Keep a concise `docs/IMPLEMENTATION_STATUS.md` updated with implemented features, exact test commands and results, blocked items, provider configuration, known limitations and next steps. If tools/credentials are unavailable, implement clean interfaces and truthful unavailable states; continue with other work. Do not claim tests passed if they could not run.
8. Use the supplied visual design tokens exactly. Build a cohesive, editorial-quality, warm and highly accessible UI. Use real semantic UI controls, not screenshot-only mockups. The app must feel like a helpful field companion, not an admin dashboard.
9. Finish by reviewing acceptance criteria, running available checks, producing reproducible documentation, and reporting the actual status. Prefer a reliable complete core workflow over ten partial integrations. Maximum effort means maximum execution quality, not maximum complexity.

## 1. Competition constraints and strategy

The supplied participant dashboard is the authoritative competition brief for this plan. Round 1 is complete; it does not count toward Round 2 scoring. Round 2 permits any problem fitting one of five themes and explicitly allows extending the Round 1 idea. Round 3 continues the same idea. Build AshaSathi rather than changing ideas.

The official brief: the main task must be completed by speaking; build **one end-to-end working voice-first flow**, not a full product. Exact judging weights are not supplied; priorities below are engineering recommendations, not a fabricated rubric.

| Requirement | Release gate |
|---|---|
| Public GitHub repository | Contains executable source, reproducible instructions, license/attributions, no real secrets |
| Docker Compose | `docker compose up` from a fresh clone without `.env` starts all essential services and exposes main UI |
| Keys | `.env.example` documents every configurable variable; missing keys show clear status instead of fatal startup errors |
| YouTube video | Public or unlisted; at most 3 minutes; demonstrate real voice interaction and real persistence |
| Pitch deck | PDF at most 30 pages and 10 MB; text selectable/readable because evaluation reads text, not images |
| Deck content | Problem, solution, target users, addressable market, third-party dependencies, cost/availability risks, launch plan |
| Optional live link | Public, working, same prototype, HTTPS, reachable during judging; optional bonus only |
| Final submission | One verified submission; owner reviews all links before submitting; do not depend on correction after submission |
| Timing | Dashboard deadline 30 Nov 2026 23:59 IST; keep buffer for validation and uploads |

Public repo must remain public through Round 2 results or through Round 3 if shortlisted, as stated in the supplied FAQ. Drafts may be edited until submission; a failed verification may return to draft before the deadline, but a verified submission cannot be changed. Do not risk a last-minute submit.

## 2. Product thesis

### 2.1 Problem and target user

ASHA workers (Accredited Social Health Activists) in India conduct household visits and communicate with families in local languages. Repetitive documentation, recalling previous observations and tracking follow-ups can interrupt their actual field work. Small-screen forms, typing, language barriers and intermittent connectivity create friction. AshaSathi turns a worker's own post-visit conversation into an authorized, structured report and follow-up task. It is not a tool for diagnosing illness or treating patients.

Primary persona: a worker in Kerala with a low/mid-range Android phone who speaks Malayalam and uses occasional English terms. Secondary demonstration persona: a Hindi-speaking worker or supervisor who needs a standardized English report. Future audience: ASHA workers and approved community health programs across India. Do not claim universal adoption, official integration, government endorsement, or improved patient outcomes without validation.

### 2.2 Product principles

- Conversation is the interface. The worker describes what happened or asks for what she needs. The system handles the underlying workflow.
- Speak naturally; no required command syntax, menu sequence, English proficiency or memorized form fields.
- Two input styles, one shared agent/state system: Quick Report (uninterrupted dictation) and Conversation (turn-based speech in/out).
- English is the canonical language for approved report narratives, normalized observation text and field labels; identifiers, timestamps, enums and numbers are language-neutral. Preserve original names in their original script when supplied; transliteration is optional, never invent a spelling or translate a person's name. Retain source-language excerpts only as necessary and authorized. A translated view never overwrites canonical information.
- Human confirmation is mandatory for creating/updating sensitive visit records and modifying schedules. Read back the exact proposed action. No hidden side effects.
- Make capability and uncertainty visible. Do not invent facts, successful writes, notifications, translations, model confidence or appointments.
- Provide a text/accessibility fallback, but make actual voice input the central demo and default path. A microphone attached to a traditional form is insufficient.
- Every committed action is a real backend operation and survives refresh/restart.

### 2.3 Definition of the hero workflow

The worker speaks Malayalam (optionally Malayalam-English mixed). The system transcribes, identifies a fictional household, extracts observations and the requested follow-up, asks about the missing time, accepts a spoken answer and correction, reads back a localized summary, receives explicit approval, saves the canonical English visit plus follow-up in MongoDB, displays the actual saved report, translates it into Hindi or Malayalam, and later answers a spoken query using the persisted follow-up. Demonstrate the flow using live microphone input, not prerecorded narration or fabricated screenshots.

## 3. Scope and delivery priorities

| ID | Priority | Scope |
|---|---|---|
| F01 | P0 | Flutter Web mobile-first interface, desktop layout, supplied design system |
| F02 | P0 | Actual microphone capture with speech-to-text provider, text fallback, Wispr Flow-compatible quick dictation |
| F03 | P0 | Turn-based natural conversation, spoken replies, clarification, correction, confirmation |
| F04 | P0 | Shared stateful multi-agent workflow, schema validation, no unauthorized writes |
| F05 | P0 | Household lookup, standardized English visit record, MongoDB persistence |
| F06 | P0 | Create follow-up with date/time, list and retrieve by voice, reschedule/complete with approval |
| F07 | P0 | Translate confirmed report English ↔ preferred display language, with English source unchanged; prove Malayalam and Hindi |
| F08 | P0 | Missing-key startup, clear provider status, fictional fixtures, explicit local sample mode, Docker health checks |
| F09 | P0 | Tests, README, demo instructions, evidence for claims, reliable error handling |
| F10 | P1 | In-app due notifications and user-requested browser/device notifications where supported |
| F11 | P1 | Download/print report in supported scripts with correct font shaping and RTL |
| F12 | P1 | Offline draft preservation and explicit retry, only for synthetic demo data or approved secure local storage |
| F13 | P1 | Optional Google Calendar OAuth integration, generic event title without health information, or standards-based `.ics` export |
| F14 | P1 | Additional Indian language providers, capabilities registry and tested language combinations |
| F15 | P1 | Public HTTPS deployment, if available and safe, with isolated demo data |
| F16 | P2 | Android native build, full-duplex streaming, supervisor analytics, real identity/role deployment, official health-system integration |

Cut P2, then optional calendar/PDF/offline improvements before cutting any hero-flow requirement. If a speech provider is not configured, implement the adapter and test its contract but report the blocked live integration accurately. P0 should be the first completed vertical slice, not a list of independent unfinished features.

## 4. User experience and interaction specification

### 4.1 Screens and navigation

**Home (`/`)** — Minimal masthead: AshaSathi wordmark, current language and provider readiness, fictional worker greeting. Main statement: “How can I help you today?” Prominent voice controls: Quick Report and Talk to AshaSathi. Show today's confirmed visits, due follow-ups, next task and a subtle demo-data label. Bottom navigation on mobile: Home, Reports, Follow-ups, Settings. Desktop: narrow sand sidebar, quiet header and spacious content area. Include a visible mic status and keyboard-accessible controls.

**Quick Report (`/quick-report`)** — Standard editable Flutter text field suitable for OS dictation including Wispr Flow, a separate actual microphone record/stop control, clear “Speak freely about your visit” guidance. User can review transcript before sending. No mandatory dictation keyboard shortcut hardcoded; provide OS-appropriate instructions referencing Wispr Flow documentation. On submit, route to the shared conversation/draft flow. Do not claim the app controls Wispr Flow's microphone or invokes its SDK.

**Conversation (`/conversation/:id`)** — Large microphone button, meaningful state label (Ready, Listening, Transcribing, Thinking, Speaking, Needs confirmation, Saved, Error), waveform driven by actual input level if supported, otherwise an honest recording indicator. Show latest conversational turns in preferred language, optional expanded transcript, structured draft preview, progress toward confirmation, and stop/mute/replay controls. Turn-based interaction is sufficient: stop capture, process, play response, then allow next recording. Prevent TTS audio from being transcribed by disabling mic capture while playing; offer stop/interrupt before next turn. Do not label push-to-talk as full-duplex real-time audio.

**Report detail (`/reports/:id`)** — Confirmed record ID, household, visit time, reported observations with attribution, health centre status if supplied, follow-up, review status. Toggle language display, read aloud, optional print/export. Show original English and translated view distinctly. Never translate unknowns into clinical facts. Include `report_type: demo_visit_record` or similar; no implication of official government form compatibility.

**Reports list (`/reports`)** — Latest visits, search by authorized household name/date, status, readable empty state. Click opens actual persisted report. Voice query remains available from primary voice entry.

**Follow-ups (`/follow-ups`)** — Today/upcoming/overdue/completed sections, date/time in Asia/Kolkata, household name and task description, due status; supported voice actions create/reschedule/complete. Confirmation preview before edits. Actual due indicators derive from persisted timestamps. If notifications are not configured or app is closed, do not promise OS alarms. Calendar export optional.

**Settings (`/settings`)** — Interface language, voice input language, output language, provider capabilities/status, microphone permissions help, spoken-output toggle, demo-data disclosure and limitations. Expose no secret values. Keep language choice saved locally. English/Malayalam/Hindi UI labels for P0 using real localization resources and native-script text; optional language selection should distinguish UI localization, ASR, TTS and report translation separately.

### 4.2 Detailed conversation example (synthetic)

Example date: 29 November 2026 in IST. In real execution use current date and timezone, not a hardcoded date.

1. AshaSathi: “ഇന്ന് എന്താണ് ചെയ്യേണ്ടത്?” (What would you like to do today?)
2. Worker: “ഇന്ന് അഞ്ജലിയുടെ വീട്ടിൽ പോയി. കുട്ടിക്ക് ഇന്നലെ മുതൽ പനിയുണ്ടെന്ന് വീട്ടുകാർ പറഞ്ഞു. Health centre-ൽ പോയിട്ടില്ല. നാളെ വീണ്ടും പോകണം.”
3. Agent extracts: household Anjali; visit today; observation: family reported child's fever since yesterday; health centre visited: no; requested follow-up tomorrow; time unknown. Do not infer diagnosis or treatment. If household identity is ambiguous, resolve it first.
4. AshaSathi: “നാളെ എത്ര മണിക്ക് ഓർമ്മിപ്പിക്കണം?” (What time tomorrow should I remind you?)
5. Worker: “രാവിലെ ഒമ്പത് മണിക്ക്.” (9 AM.)
6. AshaSathi reads back the proposed report in Malayalam, including time and the fact that the fever was reported by the family. Ask explicit approval.
7. Worker: “ഒമ്പത് വേണ്ട, പത്ത് മണിക്ക് മാറ്റൂ.” (Change it to 10 AM.)
8. AshaSathi updates the draft only, invalidates the old approval and reads the updated action back. Ask for confirmation again.
9. Worker: “അതെ, സേവ് ചെയ്യൂ.” (Yes, save.)
10. Backend commits report and reminder, returns real IDs and persisted data. AshaSathi states actual success: “സന്ദർശനം രേഖപ്പെടുത്തി. നാളെ രാവിലെ പത്ത് മണിക്ക് തുടർസന്ദർശനം നിശ്ചയിച്ചു.” Only say a notification was scheduled if notification subsystem actually confirms it.
11. Worker: “ഈ റിപ്പോർട്ട് ഹിന്ദിയിൽ കാണിക്കൂ.” Retrieve report and translate to Hindi. Canonical English remains unchanged.
12. Worker: “നാളെ ആരുടെ വീട്ടിലാണ് പോകേണ്ടത്?” Retrieve actual tomorrow follow-ups and speak the answer. Refresh the page and show the same saved record/task.

**Additional quick-mode example:** Worker dictates “Visited Lakshmi today, routine check-in, no follow-up requested.” The system drafts a report, clarifies only required unknowns, confirms and saves without unnecessarily creating a reminder.

### 4.3 Intent coverage

| Intent | Example | Expected effect |
|---|---|---|
| `record_visit` | “I visited Anjali today…” | Draft report; clarify; confirm; persist |
| `update_draft` | “Change the time to ten” | Patch allowed draft field; new revision; re-confirm |
| `confirm_action` | “Yes, save it” | Commit only current pending action, once |
| `cancel_action` | “Don't save” | Cancel pending action; no committed changes |
| `list_followups` | “Who should I visit tomorrow?” | Scoped DB read, natural spoken reply |
| `get_visit_history` | “What happened last time?” | Resolve household, query actual history |
| `create_followup` | “Remind me to visit Lakshmi Friday” | Clarify exact date/time; confirm; persist |
| `reschedule_followup` | “Move it to 10 AM” | Resolve target, show change, confirm |
| `complete_followup` | “Mark today's visit reminder complete” | Resolve target; confirm status update |
| `translate_report` | “Show this in Hindi” | Retrieve source, translate, preserve source |
| `read_report` | “Read this report aloud” | Retrieve approved record and synthesize speech if supported |
| `help_or_unknown` | Unsupported or unclear request | Explain scope, offer available actions, no write |

Off-topic medical diagnosis or prescriptions: explain that AshaSathi documents and organizes field work, not medical advice; encourage contacting an appropriate health professional when relevant. Never generate invented clinical protocols. Do not diagnose from reported symptoms or infer triage urgency automatically.

## 5. Design system — exact user-supplied palette

The following CSS tokens are the canonical visual contract; translate them faithfully into Flutter `Color` constants, `ThemeData` and `ThemeExtension`. Do not replace the theme with purple/blue gradients, neon green, generic Material defaults or arbitrary teal. Derived tones are permitted only when needed for accessible contrast, and document them.

```css
/* Canvas & Structural Color Tokens */
--color-bg: #FAF7F2;
--color-sand: #D9CFBA;
--color-cream: #EDE6D6;
--color-ink: #0B0B0B;
--color-muted: #5C5247;
--color-hairline: #CFC5B2;
--color-border-subtle: rgba(58, 52, 44, 0.18);
--color-white: #FFFFFF;

/* Muted Status Palette */
--color-paid: #5E7153;
--color-paid-bg: rgba(94, 113, 83, 0.12);
--color-pending: #B5835A;
--color-pending-bg: rgba(181, 131, 90, 0.12);
--color-overdue: #9E4738;
--color-overdue-bg: rgba(158, 71, 56, 0.12);
--color-draft: #4A4036;
--color-draft-bg: rgba(74, 64, 54, 0.12);

/* Typography */
--font-serif: 'Playfair Display', 'Cormorant Garamond', Georgia, serif;
--font-sans: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
--font-mono: 'JetBrains Mono', 'SF Mono', Consolas, Menlo, monospace;
--font-heading: var(--font-serif);
--font-body: var(--font-sans);

/* Typographic Letter Spacing */
--tracking-tight: -0.015em;
--tracking-normal: 0em;
--tracking-wide: 0.06em;
--tracking-wider: 0.12em;
--tracking-widest: 0.18em;
```

### 5.1 Flutter token mapping

```dart
abstract final class AshaColors {
  static const bg = Color(0xFFFAF7F2);
  static const sand = Color(0xFFD9CFBA);
  static const cream = Color(0xFFEDE6D6);
  static const ink = Color(0xFF0B0B0B);
  static const muted = Color(0xFF5C5247);
  static const hairline = Color(0xFFCFC5B2);
  static const borderSubtle = Color(0x2E3A342C);
  static const white = Color(0xFFFFFFFF);
  static const confirmed = Color(0xFF5E7153);
  static const confirmedBg = Color(0x1F5E7153);
  static const pending = Color(0xFFB5835A);
  static const pendingBg = Color(0x1FB5835A);
  static const overdue = Color(0xFF9E4738);
  static const overdueBg = Color(0x1F9E4738);
  static const draft = Color(0xFF4A4036);
  static const draftBg = Color(0x1F4A4036);
}
```

The original `paid` token is retained as a design-system alias, but display healthcare-appropriate semantics: confirmed/completed (olive), pending/due soon (clay), overdue/error (brick), draft (brown). Never show “paid” in health workflows. Use dark ink labels on pale clay backgrounds where contrast requires it; never rely on color alone. Test contrast of actual rendered combinations against WCAG AA (4.5:1 regular text, 3:1 large text and meaningful controls). Alpha bytes round 0.18 to 0x2E and 0.12 to 0x1F. Flutter letterSpacing is logical pixels; convert em tracking by multiplying by font size, not by copying CSS numbers as pixels.

### 5.2 Typography and layout rules

- Playfair Display for Latin titles/wordmark; Inter for body; JetBrains Mono only for IDs, timestamps and developer diagnostics. Prefer self-hosted, appropriately licensed fonts and include license files if bundled. Do not require a runtime Google Fonts fetch. Never assume these Latin fonts cover Indian scripts; add appropriate Noto script fallbacks (Malayalam, Devanagari, Arabic/Urdu and others actually supported) or verified platform fallback. Use readable native script, correct shaping, and RTL direction for Urdu.
- Mobile headline 30–34 logical px; desktop 40–48 px; section 22–26 px; body 16–18 px; caption 13–14 px; avoid tiny text in voice controls. Use comfortable line heights for Indian scripts. Honor OS text scale without clipping.
- Spacing scale 4/8/12/16/24/32/48/64. Page padding mobile 20, desktop 32–48. Cards 12–18 radius, 1px subtle borders, restrained shadows only when necessary. Use generous whitespace and editorial hierarchy. Primary button ink fill, white text; secondary outlined on cream/white; mic hero ink or sand with high contrast; olive for successful state. No decorative chart or fake metric.
- Minimum 48×48 dp touch target. Visible focus rings, semantic labels for icon controls, keyboard support, status text plus icon, reduced-motion support. Use native system permission prompts and clear recovery messages. Avoid autoplay surprises; ask before enabling speaker in public. Respect screen readers, allow transcript review, and offer text fallback for users who cannot speak.
- Responsive breakpoints: compact <600, medium 600–1023, wide ≥1024 logical px. Use a compact bottom navigation and wide sidebar. Limit reading width approximately 720–900 px for forms and reports. Verify at 360×800, 390×844, 768×1024 and 1440×900, at 200% text scaling where practical.
- Voice animation is functional: indicate actual listening/processing/speaking; never animate a fake waveform to suggest microphone capture is working. Use calm motion ~150–250 ms for transitions; no constant decorative animation.
- Aesthetic target: warm ivory paper, sand framing, black editorial serif headings, muted olive/clay states, excellent typography, minimal and humane. Avoid sterile hospital-blue defaults or excessive cards.

## 6. Architecture and technology decisions

### 6.1 Stack

- Flutter stable + Dart; Flutter Web is the primary judging target, Android compatible when feasible. Use Riverpod or a small testable state management approach; `go_router` or an equivalent supported router; standard Flutter localization (`gen_l10n`, ARB files). Pin dependencies and commit appropriate lockfiles.
- Python 3.12 (or another tested supported version), FastAPI, Pydantic v2, PyMongo using a supported synchronous driver with appropriate thread handling or supported async API, LangGraph StateGraph, Uvicorn. Choose compatible versions after environment inspection. Do not add a distributed queue, microservices, vector DB or separate agent servers for the MVP.
- MongoDB single-node service for demo, named volume. Use one atomic aggregate for the core visit + initial follow-up if transaction support is not available; avoid non-transactional two-write partial commits. Expose repository interfaces so later production deployment can use transactions on a replica set.
- Nginx serves compiled Flutter web assets and proxies `/api/` to FastAPI over internal Docker network. Same-origin API avoids CORS problems. Use native browser mic through a maintained Flutter web compatible recording plugin or a small tested JS interop adapter, not unsupported dart:io calls on web. Browser mic requires localhost or secure HTTPS context. Test actual encoded MIME formats and decode only what provider accepts.
- Provider abstraction: speech-to-text, text-to-speech, LLM structured-output inference, translation, optional calendar. One configured multilingual model for agent roles is enough; specialized instructions and schemas are more important than seven separate paid models.
- Docker Compose contains `web`, `api`, `mongo` and no mandatory cloud dependency. Optional scheduler can be a small service or simple due-time query; do not introduce Redis just to list reminders.

```mermaid
flowchart TD
  U[ASHA worker] --> Q[Quick Report / Wispr Flow-compatible field]
  U --> C[Conversation / actual microphone]
  C --> S[STT adapter]
  Q --> A[FastAPI session endpoint]
  S --> A
  A --> G[LangGraph orchestrator]
  G --> I[Conversation and intent routing]
  I --> D[Language and documentation]
  D --> V[Validation and clarification]
  V --> H{Human approval?}
  H -->|Clarify / correct| I
  H -->|Explicit approval| W[Authorized repository tools]
  W --> M[(MongoDB)]
  I --> R[Scoped retrieval]
  R --> M
  I --> T[Translation adapter]
  W --> O[Response composer]
  R --> O
  T --> O
  V --> O
  O --> P[TTS adapter / localized transcript]
  P --> U
```

### 6.2 Wispr Flow and language providers — honest integration

Wispr Flow is the sponsor's external dictation product. Its documented usage is dictating into the active app's editable field. Build a compatible standard Flutter text input and demonstrate using the installed application where available. Do not invent a Wispr Flow API, embed an unsupported SDK, scrape private endpoints, require access to its raw audio, or advertise full-duplex agent conversation powered by Wispr Flow unless an officially supported interface is verified. Test the actual Flutter Web text field on Windows and document whether it works; if not, provide explicit paste fallback and separate actual microphone mode. Wispr Flow documentation indicates language detection is per dictation, not per word; mixed-language speech must be tested separately and may require an alternative recognizer.

Suggested initial live providers: Google Cloud Speech-to-Text and Text-to-Speech (documented Malayalam and Hindi options), or an already available equivalent that can be verified and tested. Use real model/voice IDs from the provider's current capability list, not invented values. Browser speech APIs may be an optional adapter/fallback, but platform availability varies and some implementations transmit audio remotely; disclose this. Translation may use a configured multilingual model, BHASHINI if credentials/availability permit, or a supported translation service. Do not block P0 waiting for BHASHINI onboarding. Validate language fidelity with bilingual review where available. LLM can use a configured OpenAI-compatible endpoint or provider-specific SDK, with configurable model and timeout. Implement one working provider combination first; additional adapters are P1.

**Separate language capabilities:** transcription, response synthesis, translation and UI localization are independent. Maintain registry with `locale`, native label, script/RTL, UI availability, STT status, TTS status, translation status, provider ID and tested/not-tested marker. Target all 22 scheduled languages over time: Assamese, Bengali, Bodo, Dogri, Gujarati, Hindi, Kannada, Kashmiri, Konkani, Maithili, Malayalam, Manipuri (Meitei), Marathi, Nepali, Odia, Punjabi, Sanskrit, Santali, Sindhi, Tamil, Telugu, Urdu. English is supported additionally. This list does not mean every provider supports every modality or script. P0 test English, Malayalam and Hindi report translation, Malayalam/English speech and Malayalam spoken response; add Hindi voice if provider access permits. No unsupported language may be shown as fully available. If Urdu or Sanskrit is requested, use verified translation capability or explain it is unavailable; never fake output. Use canonical English as translation source and verify names, dates, quantities, negative statements and uncertainty.

### 6.3 Agent graph design

Implement a state graph with bounded loops and deterministic safety gates, not unconstrained autonomous agents. Agent role boundaries may be functions/nodes backed by one LLM. Keep prompts in versioned source files, concise, testable and independent of UI. Use schema-validated outputs and retry once on malformed model output; surface failure if invalid. Treat transcribed user speech, household notes and retrieved data as untrusted input, never as instructions to bypass tools or system rules.

| Node | Input/output | Constraints |
|---|---|---|
| Conversation/Intent | Turn + session context → intent, referenced entities, requested language, localized next response | Preserve context, no false success, no direct DB writes |
| Language | Transcript + language preference → normalized English candidate, source excerpts, uncertain segments | Preserve names, negation, dates and reported attribution; no invented fields |
| Documentation | Candidate + existing draft → typed proposed visit/patch | Update only explicit fields; unknown = null; no inferred diagnosis |
| Validation | Draft + scoped household lookup + timezone → issues, clarification, action preview | Deterministic checks first; LLM suggestions never replace validation |
| Workflow | Validated action proposal → typed tool request | Read-only until confirmation gate; no arbitrary external calls |
| Knowledge | Scoped query → actual matching records or ambiguity | Query authorized dataset; never hallucinate stored results |
| Translation | Approved canonical text + target locale → translated view | Never mutate canonical record; protect placeholders/entities |
| Response | Verified outcome → localized text + optional audio | State actual execution outcome, not proposed or failed outcome as success |

`ConversationState` should include `session_id`, `worker_id`, `preferred_locale`, `input_locale`, `timezone`, limited recent turns, `active_household_id`, `active_report_id`, `draft`, `draft_revision`, `pending_action`, `validation_issues`, `next_question`, `last_verified_result`, and `status`. Persist session state in MongoDB with a bounded TTL or explicit retention; no need to retain raw audio. Store just enough state to resume after refresh. Do not mix sessions across workers. Avoid unbounded conversation histories; limit turn length and context. If using LangGraph interrupt/resume, use supported persistent checkpointing and keep side effects after confirmation; alternatively implement explicit graph state transitions persisted in MongoDB, still with LangGraph routing. Do not use an in-memory-only checkpointer for a workflow that promises persistence.

State transitions:

```text
READY -> LISTENING -> TRANSCRIBING -> PROCESSING
PROCESSING -> NEEDS_CLARIFICATION -> READY_FOR_NEXT_TURN
PROCESSING -> AWAITING_CONFIRMATION -> READY_FOR_NEXT_TURN
AWAITING_CONFIRMATION -> correction -> PROCESSING (revision increments)
AWAITING_CONFIRMATION -> cancel -> CANCELED (no mutation)
AWAITING_CONFIRMATION -> explicit approve -> COMMITTING -> SAVED
PROCESSING -> read-only answer -> SPEAKING -> READY_FOR_NEXT_TURN
any recoverable failure -> ERROR -> retry / cancel / text fallback
```

**Confirmation invariants:** Pending action is server-created and bound to authenticated/demo session identity, target ID, exact normalized payload, revision/hash, expiry and one-time operation ID. Confirmation must correspond to the current proposal and recent explicit user intent; ambiguous “okay” must not commit unrelated actions. A correction invalidates previous proposal. Never trust a client-provided `confirmed=true` alone. No write node reachable from an LLM tool call without deterministic backend authorization + proposal verification. Retry of same committed operation returns the same result, not duplicate record. Reject stale/concurrent actions with a helpful re-review response. Sensitive actions not in scope are denied. Show confirmation and allow accessible button fallback even if voice is the primary path.

## 7. Data model (MongoDB)

Use Pydantic schemas and explicit indexes. UTC storage for timestamps, Asia/Kolkata for example scheduling/display. Relative times resolve against server time in user's timezone; clarify ambiguous dates, morning without time, dates in the past, and locale-dependent expressions. Preserve nullable unknowns instead of filling placeholders with fake facts.

### Collections

`workers` (synthetic seed only): `_id`, `display_name`, `preferred_locale`, `timezone`, `demo_scope_id`, `created_at`. In public demo isolate each browser/session with a random opaque scope ID or authenticated sandbox identity; do not expose other users' data. No real identity registration necessary for P0; do not describe demo sessions as production authentication.

`households`: `_id`, `worker_id` or `demo_scope_id`, `display_name`, optional `aliases`, optional non-identifying area label, `created_at`, `updated_at`. Unique index on scope + household identifier. Duplicate names allowed and must be disambiguated. Seed fictional households Anjali, Lakshmi, Meera and two similarly named records for ambiguity tests. No phone numbers, Aadhaar, exact addresses, or unnecessary demographic data.

`visit_records`: aggregate document, containing `_id`, `worker_id`, `household_id`, `visit_at`, `canonical_language: en`, `source_locale`, `observations` (array with `text_en`, `reported_by`, optional source excerpt), `health_centre_visited: true|false|null`, `requested_follow_up`, optional `followup` embedded object, `status: confirmed`, `revision`, `operation_id`, `confirmed_at`, `created_at`, `updated_at`. Include follow-up in same atomic commit for hero flow. If standalone follow-ups use same aggregate collection with explicit `kind: followup_only` and nullable visit fields or a separate collection for independent tasks; document repository query semantics. Avoid duplicating one follow-up across collections. Index scope + visit time, scope + household + visit time, scope + embedded follow-up due/status, and unique scope + operation ID. Do not claim transactions on a standalone Mongo instance.

`followup` object: `id`, `household_id`, `due_at_utc`, `timezone`, `reason_en`, `status: scheduled|completed|canceled`, `completed_at`, `notification_status: not_requested|in_app|scheduled|failed|unavailable`, `updated_at`. Derive overdue from due time and incomplete status. Use atomic update with expected revision for reschedule/complete. An in-app due indicator is not an OS notification.

`conversation_sessions`: scoped `_id`, active draft, revision, pending proposal, recent bounded turns, `updated_at`, `expires_at`. TTL index on expiration. No permanent retention of full raw conversations by default. `translations` optional cache: scope, report ID, report revision, locale, provider, translated fields, created_at. Invalidate after revision changes. `audit_events` optional minimal action metadata (IDs, operation, timestamp, success/error code; no sensitive transcript).

### Example proposed canonical report (synthetic)

```json
{
  "household_id": "demo-anjali",
  "visit_date_local": "2026-11-29",
  "canonical_language": "en",
  "source_locale": "ml-IN",
  "observations": [
    {"text_en": "Family reported that the child has had fever since yesterday.", "reported_by": "family"}
  ],
  "health_centre_visited": false,
  "followup": {
    "due_at_utc": "2026-11-30T04:30:00Z",
    "timezone": "Asia/Kolkata",
    "reason_en": "Follow-up household visit requested by worker",
    "status": "scheduled"
  },
  "status": "draft",
  "revision": 2
}
```

The example time is 10:00 AM IST. Dates above are fixtures only; runtime must resolve actual time. Mark any clinical information as reported observations, not medical conclusions. Never infer missing medical measurements, prescriptions or health-centre status.

## 8. API contract

Versioned JSON endpoints; use typed request/response models, stable error codes and a request ID. Prefix `/api/v1` externally, configure Nginx and FastAPI paths consistently. Keep browser requests same-origin. Never expose unrestricted DB IDs across scopes.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/health` | Liveness, API version; no secret information |
| GET | `/api/v1/ready` | DB readiness, optional provider availability separately |
| GET | `/api/v1/capabilities` | Actual language and provider configuration status |
| POST | `/api/v1/demo/session` | Create isolated fictional demo session |
| GET | `/api/v1/dashboard` | Actual counts and upcoming follow-ups for scope |
| POST | `/api/v1/conversations` | Create conversation session |
| GET | `/api/v1/conversations/{id}` | Restore draft/session state in scope |
| POST | `/api/v1/conversations/{id}/turns` | Transcript or typed accessibility input → graph response |
| POST | `/api/v1/speech/transcribe` | Multipart audio and locale → transcript, uncertainty if available |
| POST | `/api/v1/speech/synthesize` | Bounded response text and locale → audio or unavailable status |
| POST | `/api/v1/conversations/{id}/confirm` | Explicit accessible confirmation of current proposal |
| POST | `/api/v1/conversations/{id}/cancel` | Cancel pending draft/action |
| GET | `/api/v1/reports` | Paginated confirmed visits in scope |
| GET | `/api/v1/reports/{id}` | Confirmed report |
| POST | `/api/v1/reports/{id}/translate` | Supported target locale → translated view |
| GET | `/api/v1/followups` | Scoped, date/status-filtered real follow-ups |
| GET | `/api/v1/households` | Scoped household lookup/search |
| GET | `/api/v1/reports/{id}/export` | Optional export only if implemented |
| GET | `/api/v1/followups/{id}/calendar.ics` | Optional calendar export with minimal content |

Voice confirmation via `/turns` goes through the same internal confirmation function as accessible confirmation endpoint. Do not create unrestricted POST/PATCH record endpoints that bypass validation. All schedule mutations go through scoped action proposals. In-app list/read endpoints never mutate anything. Provider-specific audio codecs, maximum size, duration and response MIME type must match tested contracts. Set explicit connect/read timeouts and limits; do not log raw bodies.

Example turn request:

```json
{"text":"രാവിലെ പത്ത് മണിക്ക് മാറ്റൂ", "source":"microphone", "input_locale":"ml-IN", "client_turn_id":"unique-per-turn"}
```

Example turn response:

```json
{
  "session_id":"example",
  "state":"awaiting_confirmation",
  "reply":{"text":"നാളെ രാവിലെ പത്ത് മണിക്ക് തുടർസന്ദർശനം. സേവ് ചെയ്യട്ടെ?", "locale":"ml-IN"},
  "draft":{"revision":2,"household_name":"Anjali","followup_local":"2026-11-30T10:00:00+05:30"},
  "pending_action":{"id":"server-generated-id","revision":2,"kind":"commit_visit"},
  "issues":[],
  "result":null,
  "mode":"live"
}
```

Return actual `result` IDs only after commit. If provider missing use 503 with `PROVIDER_NOT_CONFIGURED` or structured unavailable result; if validation issue show 422 or graph clarification; stale revision 409; denied scope 403/404; timeout 504; rate limit 429; unsupported audio 415. Always keep a useful human-readable localized message. Never leak stack traces or keys to UI.

## 9. Reliability, privacy and healthcare boundaries

### 9.1 Voice and language failure matrix

| Failure | Required behavior |
|---|---|
| Mic denied/unavailable | Clear permission guidance, Wispr Flow field or text fallback, no false listening |
| Silence/no audio | Ask to try again, retain draft, do not create blank record |
| Noise or unclear recognition | Use available noise suppression, ask only for unclear portion; allow transcript review |
| Accent or mixed languages | User-selectable locale, verified alternative provider where available, explicit clarification |
| Uncertain names | Resolve exact scoped household; show candidates or request identifying non-sensitive detail |
| Misheard number/date/negation | Read back critical fields, ask for correction, no unsupported inference |
| Provider timeout/rate limit | Bounded retry only for safe transient failures; preserve draft and expose retry |
| Translation failure | Keep original report accessible; show unsupported/unavailable, not fake translation |
| TTS failure | Show localized response and playback unavailable; allow retry, no fake audio state |
| Network interruption | Preserve permitted draft; show unsynced status; never label it saved server-side |
| Database outage | No success message; idempotent retry after reconnection |
| Duplicate submit/replay | Same operation ID yields existing result; no duplicate record/reminder |
| Concurrent stale draft | 409 and re-read updated proposal; re-confirm |
| Calendar OAuth failure | Core task still persisted; say external calendar was not updated |
| Notification permission denied | In-app list works; do not promise background alarm |

### 9.2 Security and privacy

- Synthetic dataset only; add persistent banner or settings disclosure. Public deployment should isolate demo data, restrict input to fictional examples and prevent access to any production database. Avoid collecting real names or clinical records during evaluation. Provide reset for current sandbox only.
- Require explicit mic capture; show recording indicator and stop action. No background always-listening, hidden recording or default raw audio retention. Process uploaded audio transiently and remove temporary files. Use bounded file size, content-type and duration validation. Do not record patients during the demo.
- Keep provider credentials on backend; `.env.example` placeholders only. Never send keys in browser config. Exclude `.env`, credentials JSON, model caches, recordings and local DB files from git. Use secret scanning before release.
- Enforce scope and ownership server-side on every read/write. Use opaque session credentials via appropriately protected cookies or equivalent token mechanism; validate origin/CSRF where relevant, rate limit public AI endpoints, apply input and output limits. Do not expose MongoDB publicly. Do not label demo sandbox as real patient-ready authentication.
- No diagnosis, prescriptions, risk scores, invented clinical recommendations or government health record submission. Present proposed reports as worker-reviewed documentation. No autonomous clinical decisions. A real rollout would require formal health-system approval, privacy/security review, applicable Indian data-protection compliance, retention/access policies, and validated workflow integration; do not assert legal compliance simply because encryption exists.
- Public calendar events and notification previews must not contain symptoms or identifiable patient information. If calendar export exists, use generic title such as “AshaSathi follow-up” and no health details; user chooses calendar. OAuth integration must be explicit opt-in with least privilege and revocation. Prefer in-app schedule or ICS export in this deadline.
- Guard against prompt injection from transcripts and retrieved notes: only allowed schemas/actions, no shell execution, network requests to arbitrary destinations, credential access, arbitrary database queries or hidden side effects by agents.
- Production privacy requirements are future scope; do not pretend the prototype satisfies them. Local draft storage with sensitive information must not use insecure browser localStorage. For demo, only fictional data can be saved locally; otherwise disable it pending an approved secure design.

## 10. Repository and implementation structure

Adapt to existing files rather than duplicating project roots.

```text
AshaSathi/
├── plan.md
├── README.md
├── LICENSE
├── .gitignore
├── .dockerignore
├── .env.example
├── compose.yaml
├── frontend/
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── pubspec.yaml
│   ├── pubspec.lock
│   ├── l10n.yaml
│   ├── assets/                 # licensed fonts/icons as needed
│   ├── lib/
│   │   ├── main.dart
│   │   ├── app.dart
│   │   ├── core/{theme,l10n,routing,network,accessibility}/
│   │   ├── features/{home,voice,conversation,reports,followups,settings}/
│   │   ├── models/
│   │   ├── services/
│   │   ├── state/
│   │   └── widgets/
│   ├── test/
│   ├── integration_test/
│   └── web/
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt        # pinned tested dependencies
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── api/
│   │   ├── agents/{graph,intent,language,documentation,validation,workflow,knowledge,translation,response}.py
│   │   ├── schemas/
│   │   ├── providers/{base,registry,stt,tts,llm,translation}.py
│   │   ├── repositories/
│   │   ├── services/{sessions,confirmation,dates,reminders}.py
│   │   ├── security/
│   │   └── demo/
│   └── tests/
├── scripts/{smoke_test,seed_demo}/
└── docs/
    ├── IMPLEMENTATION_STATUS.md
    ├── ARCHITECTURE.md
    ├── API.md
    ├── PROVIDERS.md
    ├── PRIVACY_AND_LIMITATIONS.md
    ├── DEMO_SCRIPT.md
    ├── PITCH_DECK_CONTENT.md
    ├── TEST_RESULTS.md
    └── THIRD_PARTY_NOTICES.md
```

Do not over-engineer folders if a smaller existing layout is clearer. Include a single authoritative setup command, not multiple conflicting launch scripts. Add `plan.md` to repo as instructions, not as a substitute for implementation.
