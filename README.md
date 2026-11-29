# AshaSathi

A voice-first field notebook for fictional ASHA household visits. A worker can describe a visit in Malayalam, answer a clarification, correct the proposed return time and approve an English record. AshaSathi can read the report in Hindi and retrieve the scheduled visit after a refresh.

## Start the prototype

From a fresh clone with Docker and the Compose plugin, run:

```sh
docker compose up
```

Open **[AshaSathi on localhost:3000](http://localhost:3000)** when the web service is healthy. The initial build downloads Flutter, the renderer, Python packages and container images. A browser on localhost or HTTPS is required for the microphone.

**Try the sample visit** on Home needs no key or environment file. Choose the sample turns to record Anjali's visit, answer 9 AM, correct it to 10 AM and approve it. Open the saved report, choose Hindi and check Follow-ups. Sample interpretation and translations are scripted. Saving, searching, reloading and retrieving the reminder use the real backend and MongoDB.

**Talk to AshaSathi** uses live Sarvam services. Set `SARVAM_API_KEY` in a local `.env` using `.env.example` as a guide, then run the same Compose command again. In Settings select the microphone and reply languages independently. Enable spoken replies to hear the readback. Each recording stops after 28 seconds. **Quick report** accepts an editable microphone transcript, typing, paste or external dictation from Wispr Flow.

## During evaluation

- Use fictional household information only. The first visit opens a private synthetic notebook. Retain the same browser cookies to reopen it.
- Live provider failures appear inline. The app never silently substitutes a sample for a live response.
- The report and first reminder share one atomic MongoDB insert. An explicit new approval is required for corrections or schedule edits. Notifications are in-app due indicators.
- The named volume survives container restarts. Settings offers a confirmed reset for this notebook. Port 3000 serves the Flutter application. FastAPI and MongoDB stay on the internal network.
- English, Malayalam and Hindi UI resources, fonts and the web renderer ship with the application.

## Submission materials

[Pitch deck (PDF)](output/pdf/AshaSathi-pitch.pdf) · [Human recording script](docs/DEMO_SCRIPT.md) · [Implementation status](docs/IMPLEMENTATION_STATUS.md) · [Verification evidence](docs/TEST_RESULTS.md)

## Engineering notes

[Architecture](docs/ARCHITECTURE.md) · [API](docs/API.md) · [Provider contracts](docs/PROVIDERS.md) · [Privacy and limitations](docs/PRIVACY_AND_LIMITATIONS.md) · [Third-party notices](docs/THIRD_PARTY_NOTICES.md)

The stack is Flutter Web 3.41.4, Nginx, Python 3.12, FastAPI, Pydantic, LangGraph and MongoDB. The original competition brief and design specification are in [plan.md](plan.md).
