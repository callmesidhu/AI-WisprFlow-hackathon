# Architecture

Flutter Web runs in the browser. Nginx serves the compiled app and its bundled renderer and forwards same-origin requests under `/api/v1`. FastAPI uses synchronous PyMongo calls in its endpoint thread pool. MongoDB stores confirmed records in a named Docker volume.

## One turn
1. On an explicit tap, an AudioWorklet collects mono samples from the selected browser microphone. Stop or the 28-second timer releases the stream. The backend validates the WAV and asks Saaras for a transcript.
2. Quick report allows editing before sending. Conversation submits the recognized turn. Both call the same versioned turn endpoint.
3. LangGraph routes bounded structured extraction to draft validation, database retrieval or help. The live extractor receives the reference date, compact draft, previous question and scoped directory. A narrow clock parser handles explicit morning/evening corrections. A visit-clause check separates a relative visit day from symptom onset.
4. Validation resolves a household, clarifies missing information, and creates a server-owned proposal tied to the session revision. Each correction replaces the proposal. Speech confirmation uses an explicit local approval vocabulary. The accessible confirmation control calls the same decision service.
5. Compare-and-set changes the session from awaiting confirmation to committing. The approval stores the initial follow-up inside the visit aggregate. Its operation ID uniquely identifies this write. Repeating an interrupted approval resumes the same operation. Schedule edits also require the target record revision.
6. A read queries the worker's actual record. Translations leave the source fields intact. The browser can reload the conversation or report URL. In-app due groups are calculated in Asia/Kolkata.

## Data and isolation
A random HttpOnly cookie identifies a synthetic notebook. The database keeps its digest. The worker ID comes from that cookie on every private endpoint. The live graph never receives arbitrary database commands. Visit and standalone follow-up aggregates share a collection. Only visit-kind records appear in Reports. Both kinds appear in Follow-ups when a task exists.

Conversation sessions expire after two days of inactivity, proposals after 15 minutes. Up to 12 recent messages are stored per conversation. Approved reports remain available in the volume until the owner resets the fictional notebook. No server audio files are retained. Native development and container startup use the same application modules.
