# AshaSathi

A voice-first field notebook for fictional ASHA household visits. A worker can describe a visit in Malayalam, answer a clarification, correct the proposed return time and approve an English record. AshaSathi can read the report in Hindi and retrieve the scheduled visit after a refresh.

## Start the prototype

From a fresh clone with Docker and the Compose plugin, run:

```sh
docker compose up
```

Open **[AshaSathi on localhost:3000](http://localhost:3000)** when the web service is healthy. The route-based landing page links into the field notebook, reports, follow-ups and settings. The initial build downloads Flutter, the renderer, Python packages and container images. A browser on localhost or HTTPS is required for the microphone.

**Try the sample visit** from the landing page needs no key or environment file. Choose the sample turns to record Anjali's visit, answer 9 AM, correct it to 10 AM and approve it. Open the saved report, choose Hindi and check Follow-ups. Sample interpretation and translations are scripted. Saving, searching, reloading and retrieving the reminder use the real backend and MongoDB.

**Talk to AshaSathi** uses live Sarvam services. Set `SARVAM_API_KEY` in a local `.env` using `.env.example` as a guide, then run the same Compose command again. Microphone language detection and matching replies are enabled by default for English, Malayalam, and Hindi. Settings lets you fix either language and control spoken replies. Each recording stops after 28 seconds. **Quick report** accepts an editable microphone transcript, typing, paste or external dictation from Wispr Flow.

Ask a question or describe a visit in your own words. Saved visit reports include **Download CSV** and **Print / Save PDF**. To use Gemini for conversation, set the optional `GEMINI_API_KEY` and `GEMINI_MODEL` from `.env.example`. Sarvam supplies speech and can also run the conversation model.

## During evaluation

- Use fictional household information only. The first visit opens a private synthetic notebook. Retain the same browser cookies to reopen it.
- Live provider failures appear inline. The app never silently substitutes a sample for a live response.
- The report and first reminder share one atomic MongoDB insert. An explicit new approval is required for corrections or schedule edits. Notifications are in-app due indicators.
- The named volume survives container restarts. Settings offers a confirmed reset for this notebook. Port 3000 serves the Flutter application. FastAPI and MongoDB stay on the internal network.
- English, Malayalam and Hindi UI resources, fonts and the web renderer ship with the application.

## Development checks

Create a Python environment and install the pinned development dependencies:

```sh
python -m venv .venv
```

On Windows PowerShell:

```powershell
.venv\Scripts\python.exe -m pip install -r backend\requirements-dev.txt
docker compose up -d mongo
cd backend
..\.venv\Scripts\python.exe -m pytest -q
..\.venv\Scripts\ruff.exe check app tests
cd ..\frontend
flutter pub get
flutter test
flutter analyze
flutter build web --release
```

On macOS/Linux:

```sh
.venv/bin/python -m pip install -r backend/requirements-dev.txt
docker compose up -d mongo
cd backend
../.venv/bin/python -m pytest -q
../.venv/bin/ruff check app tests
cd ../frontend
flutter pub get
flutter test
flutter analyze
flutter build web --release
```

Backend tests use a unique temporary database on the local MongoDB service and remove it after the run. The optional key-free Compose smoke test exercises the saved visit through a MongoDB restart. In PowerShell, use a throwaway port and blank provider key:

```powershell
$env:SARVAM_API_KEY = ''
$env:WEB_PORT = '3001'
docker compose -p ashasathi-smoke --env-file .env.example up --build -d
.venv\Scripts\python.exe scripts\smoke_check.py --url http://localhost:3001 --restart --compose-project ashasathi-smoke
docker compose -p ashasathi-smoke down -v
```

On macOS/Linux, prefix the `docker compose up` command with `SARVAM_API_KEY= WEB_PORT=3001` and use `.venv/bin/python` for the smoke script. Run this only against a fresh or disposable Compose project; it creates synthetic records, and `down -v` deletes that project's database volume.

## Submission materials

[Pitch deck (PDF)](output/pdf/AshaSathi-pitch.pdf) · [Human recording script](docs/DEMO_SCRIPT.md) · [Implementation status](docs/IMPLEMENTATION_STATUS.md) · [Verification evidence](docs/TEST_RESULTS.md)

## Engineering notes

[Architecture](docs/ARCHITECTURE.md) · [API](docs/API.md) · [Provider contracts](docs/PROVIDERS.md) · [Privacy and limitations](docs/PRIVACY_AND_LIMITATIONS.md) · [Third-party notices](docs/THIRD_PARTY_NOTICES.md)

The stack is Flutter Web 3.41.4, Nginx, Python 3.12, FastAPI, Pydantic, LangGraph and MongoDB. The original competition brief and design specification are in [plan.md](plan.md).

## Android phone

[Download the installable APK](https://raw.githubusercontent.com/callmesidhu/AI-WisprFlow-hackathon/main/output/android/AshaSathi.apk) and follow the [same-Wi-Fi setup](docs/ANDROID.md).
