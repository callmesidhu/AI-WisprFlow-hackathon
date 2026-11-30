# Verification results

Verified 29 November 2026 on the repository working tree. These checks cover the deterministic sample workflow and build; they do not prove live Sarvam quality or physical microphone/speaker behavior.

## Automated checks

| Check | Command | Result |
|---|---|---|
| Backend workflow and safety tests | From `backend/`: `..\.venv\Scripts\python.exe -m pytest -q` | 23 passed. Two upstream deprecation warnings (Starlette/AnyIO and LangGraph checkpoint serializer). |
| Backend lint | From `backend/`: `..\.venv\Scripts\ruff.exe check app tests` | Passed. |
| Flutter widget tests | From `frontend/`: `flutter test` | 6 passed, including landing-page layout at 390×844 and 1440×900, 200% text scaling, wheel scrolling and typography. |
| Flutter static analysis | From `frontend/`: `flutter analyze` | No issues. |
| Flutter Web release | From `frontend/`: `flutter build web --release` | Passed. Flutter prints a harmless Material/Cupertino icon-font notice and wasm dry-run advisory. |
| Browser sample journey | `..\.venv\Scripts\python.exe scripts\browser_check.py --url http://localhost:3001` | Passed in Chrome: landing CTA, sample turns, saved report deep-link/reload and Follow-ups navigation; no page errors. Requires Playwright and Chrome. |

## Key-free Compose smoke

Started an isolated Compose project with `SARVAM_API_KEY` blank and a free local port, leaving the pre-existing `wfh` services untouched. `scripts/smoke_check.py` verified the web entry, API readiness, synthetic Malayalam sample visit, confirmation, Hindi translated view and saved follow-up. It restarted only the isolated project's MongoDB and API containers, then verified the same saved report and follow-up remained available.

Reproduce on a machine with Docker, Python `httpx` available and port 3001 free (PowerShell):

```powershell
$env:SARVAM_API_KEY = ''
$env:WEB_PORT = '3001'
docker compose -p ashasathi-verify --env-file .env.example up --build -d
.venv\Scripts\python.exe scripts/smoke_check.py --url http://localhost:3001 --restart --compose-project ashasathi-verify
docker compose -p ashasathi-verify down -v
```

`down -v` deletes the named synthetic test volume for this disposable project. Do not use it with a project containing data you want to keep.

## Not validated here

- No live provider request was made during this verification. A configured key is not proof of provider availability, successful language recognition or translation quality.
- No physical microphone, device speaker, accent/mixed-language test, public deployment, PDF/print, offline draft, push notification, or external calendar test was performed.
- The active pre-existing local stack was not restarted or reset. No `.env` value was read or exposed.


## Mobile release verification
The configured server answered /api/v1/ready through the Wi-Fi IPv4 address. A fresh public clone on an isolated port passed scripts/smoke_check.py --restart. The published APK downloaded from GitHub matched the signed local file byte-for-byte. Android SDK apksigner verified v2 and v3 signatures. Android 16 installed the package and rendered the Flutter notebook through its loopback origin. The emulator displayed Android's microphone permission prompt; hardware microphone and speaker sign-off requires the actual phone.

The six-turn browser_voice_check.py passed with generated Malayalam audio in Chrome, real Sarvam services and MongoDB. A desktop paste into Quick report made a successful live turn request. This verifies the editable-field path; testing the user's Wispr Flow dictation shortcut requires the user speaking.

Android capture refinement: WebView microphone acquisition failed in the emulator. The final APK uses native AudioRecord for 16 kHz mono WAV capture. The Android 16 run reached Stop recording with the OS microphone indicator active, then handled an empty spoken turn without creating a record. Chrome continues to use AudioWorklet. Human speech on the owner's physical handset remains the final hardware check.

## Automatic voice turns — 30 November 2026

Chrome and live Sarvam processed six virtual-microphone Malayalam turns. Each turn sent after silence without a second click, returned spoken audio, reopened the microphone after playback, and stopped listening on Pause. The test confirmed the 9 to 10 AM correction, saved report, Hindi reply, and persisted follow-up retrieval. It reused the saved conversation across page loads. Browser sample, Quick Report and typed fallback checks passed. The fallback was checked at 390 px with reduced motion enabled. Flutter analysis and all six Flutter tests passed. Docker reported all three services healthy after rebuilding. The revised signed APK installed and rendered on the Android emulator with microphone permission granted. A human speech run on a physical Android handset remains to be verified.

## Automatic language and tab transitions — 30 November 2026

In one live session, generated English, Hindi and Malayalam recordings were detected correctly and received replies in the matching language. Chrome clicked through all four tabs at 390 px and 1440 px, and again with reduced motion enabled at 390 px. Navigation stayed in place and no page errors occurred. The sample workflow, saved report reload, and reminder navigation passed. All 29 backend tests and six Flutter tests passed. Flutter analysis found no issues, and Docker reported all services healthy.

The six-turn Malayalam browser workflow also passed with automatic language selection, spoken replies, the Hindi translation request, and the saved reminder lookup.

## Conversation review and recovery — 30 November 2026

Chrome at 390 × 844 passed the sample visit, showed the original 09:00 and corrected 10:00 before approval, recovered from a deliberately dropped response using the same turn ID, and opened the saved report and reminder. The existing APK opened the updated home screen in Android 16 WebView over the Wi-Fi address. Flutter analysis found no issues and all six Flutter tests passed. The physical handset, background-noise, and bilingual review checks require a human test.

All 33 backend tests passed. The six-turn live API check accepted generated Malayalam audio, corrected the follow-up, saved the report, returned Hindi without the previously introduced gender, and retrieved the reminder. A separate 390 px browser check confirmed that Type instead pauses listening and focuses the text field.

The six-turn virtual microphone browser check also passed. Recorded HTTP durations in that run were 0.33–0.52 seconds for transcription, 0.01–1.47 seconds for the text reply, and 0.80–5.21 seconds for reply audio. These figures exclude microphone capture and silence detection. Hindi retained the generic child wording, and the saved 10:00 reminder was retrieved by voice.

## Branding and HTTPS preview — 30 November 2026

APK 1.1 passed Android SDK signature verification, installed on an Android 16 emulator, and displayed the native splash and branded setup screen. The GitHub APK matched the signed local file. The temporary HTTPS preview served every icon and its manifest, showed the branded web splash with reduced motion, dismissed it on the first Flutter frame, and completed the sample visit, report reload, and reminder lookup at phone width. The preview readiness check confirmed that live voice credentials are disabled.

## Deadline conversation checks — 30 November 2026

The live API walkthrough replied to a greeting, clarified the city, distinguished Kochi in Kerala and Japan, fetched Kerala weather, answered a tomorrow reminder query, accepted “For Arya” without losing the requested 09:00 time, and saved that reminder after “Yes”. A generated spoken visit to Arya’s home was transcribed, reviewed, and saved as a second record. The export intent offered the saved report. Chrome at phone width exercised Home → live microphone → contextual reply → playback with generated speech. The isolated HTTPS demo completed a sample visit, downloaded its CSV, and rendered a valid PDF using the browser print view. 35 backend and 9 Flutter tests passed. The physical handset itself was not connected for this run.

## Spoken replies and suggestions — 30 November 2026

The HTTPS preview returned live WAV audio from Sarvam. Chrome at 390 × 844 opened the editable sample without submitting it, showed the typing prompt, disabled empty sends, began playback after a typed turn, and kept the next turn text-only with spoken replies turned off. The key-free instance completed a guided visit, reloaded the saved report, and opened Follow-ups. All 35 backend tests and nine Flutter tests passed. Flutter analysis found no issues. The owner's phone was unavailable for a physical speaker check.

On the same HTTPS build, Chrome detected Malayalam from a virtual microphone, submitted after silence, played the Malayalam reply, and resumed listening until Pause was tapped.
