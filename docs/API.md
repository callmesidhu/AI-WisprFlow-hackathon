# API

Open `/api/v1/health`, `/api/v1/ready` or `/api/v1/capabilities` on the web port to inspect public service state. All paths below have the prefix `/api/v1`.

| Request | Result |
|---|---|
| POST /demo/session | New fictional worker and HttpOnly scope cookie |
| POST /demo/reset | Delete the current notebook and issue a new empty one |
| GET /dashboard, /households | Daily counts, next task, fictional directory |
| POST /conversations | Start with mode `live` or `sample` and preferred locale |
| GET /conversations/{id} | Restore current draft, revision and bounded history |
| POST /conversations/{id}/turns | Interpret text with input locale, source, revision and client turn ID |
| POST /conversations/{id}/confirm, /cancel | Decision on the current revision and server proposal ID |
| POST /speech/transcribe | Multipart `file` (WAV) and `locale` |
| POST /speech/synthesize | JSON `text` and `locale`, returns audio/wav |
| GET /reports, /reports/{id} | Confirmed visits, searchable with q, day, offset and limit |
| POST /reports/{id}/translate | JSON locale, returns a translated view of that record |
| GET /followups | Tasks filtered by day, status, offset and limit |

Locale values are en-IN, ml-IN and hi-IN. Scheduling writes pass through the conversation proposal gate. A stale revision returns 409 and requires re-review. Provider errors include a stable code, explanatory text and request ID. Private records outside the cookie scope return 404.
