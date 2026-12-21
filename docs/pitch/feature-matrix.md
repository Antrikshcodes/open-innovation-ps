# What judges can verify

Audit of the [Phase 4 baseline](https://github.com/Antrikshcodes/open-innovation-ps/tree/5f8e32f173e9b0b177d7ade83979865ef79726e7). Paths below start at the repository root. **Fully implemented** means the described workflow exists end to end within its stated scope. A **prototype** uses a working heuristic whose field performance remains unknown. **Partially implemented** marks a working subset or a missing external verification. **Planned** refers to the roadmap. **Not implemented** means no operator path exists.

| Feature | Status | Evidence in code | Demo ready? |
| --- | --- | --- | --- |
| Browser console and ten routes | Fully implemented | `frontend/components/shell.tsx`, `frontend/app`, `frontend/lib/api.ts` use Next.js App Router, TypeScript, hooks, periodic reads and active events | Yes, desktop and mobile |
| Backend and API validation | Fully implemented | `backend/app/main.py`, `backend/app/api/routes.py`, `backend/app/schemas.py` implement FastAPI, Pydantic, origin and size checks | Yes, inspect health and /docs |
| Checkpoint loading | Fully implemented | `backend/app/detection/model.py`, `backend/download_model.py` check pinned files, serialize prediction and reuse the detector | Yes, OpenCV DNN on CPU |
| Worker detection | Fully implemented | `backend/app/detection/model.py`, `backend/app/detection/onnx.py`, `backend/tests/test_onnx.py` cover person detections and real model output | Yes, sample framing matters |
| Worker tracking | Prototype | `backend/app/detection/tracking.py` and `backend/tests/test_risk.py` cover one-to-one overlap and velocity prediction, with five missed samples of grace | Show session IDs. Expect possible switches |
| Helmet detection and alert | Fully implemented | `backend/app/detection/tracking.py`, `backend/app/detection/pipeline.py`, `backend/tests/test_system.py` require an explicit negative class and three consecutive samples | Show real positives. Negative path tested with fixtures |
| Vest detection and alert | Fully implemented | The same tracker applies torso bounds to safety vest and no-safety-vest classes. See `backend/tests/test_onnx.py` and `backend/tests/test_system.py` | Show positives. No promised violation |
| Occlusion and ambiguous assignments | Partially implemented | `backend/app/detection/tracking.py` clears incomplete streaks and rejects competing or shared matches | Show uncertainty. No robust re-identification |
| Video analysis | Fully implemented | `backend/app/services/media.py`, `frontend/components/monitor.tsx` validate, sample, report progress, reconnect and cancel | Yes, guided reel or approved upload |
| Webcam streaming | Fully implemented | `frontend/components/monitor.tsx`, `backend/app/api/routes.py`, `backend/tests/browser_smoke.py` use permission, binary JPEG and WebSocket replies | Virtual camera verified. Check physical permission locally |
| Registration and live status | Fully implemented | `frontend/app/cameras/page.tsx`, `backend/app/services/events.py`, `frontend/components/live.tsx` | Yes, browser devices only |
| Restricted zones | Fully implemented | `frontend/app/zones/page.tsx`, `backend/app/detection/geometry.py`, `backend/app/detection/risk.py`, `backend/tests/test_zones.py` | Yes, bottom center or box center inside a polygon, including its edge |
| Machinery proximity | Prototype | `backend/app/detection/risk.py` and `backend/tests/test_risk.py` measure a two-dimensional image gap for three consecutive samples | Explain controlled tests. No guaranteed event |
| Annotated evidence | Fully implemented | `backend/app/detection/overlay.py`, `backend/tests/test_overlay.py` draw IDs, scores, gear, anchors and proximity cues | Yes, select a JPEG |
| Risk timeline | Fully implemented | `backend/app/storage/repository.py`, `frontend/app/timeline/page.tsx`, `frontend/components/spotlight.tsx`, `backend/tests/test_timeline.py` | Yes, grouped moments, worker focus and Open filter |
| Incident processing | Fully implemented | `frontend/components/incident-detail.tsx`, `frontend/app/incidents/page.tsx`, `backend/tests/test_system.py` cover filters, notes, acknowledgement, dismissal, resolution and history | Yes, review one item |
| Analytics and reports | Fully implemented | `backend/app/services/analytics.py`, `backend/app/api/reports.py`, `frontend/components/charts.tsx`, `backend/tests/test_analytics.py` | Yes, UTC periods, assessed observations, PDF and CSV |
| Safety assistant presets | Fully implemented | `frontend/app/assistant/page.tsx` exposes eight questions. `backend/app/services/assistant.py` computes answers from records | Yes, local prompt and evidence links |
| Typed assistant questions | Partially implemented | `backend/tests/test_assistant.py` exercises the optional OpenAI intent router with controlled responses | No live provider test. Disabled in demo |
| SQLite and JPEG files | Fully implemented | `backend/app/storage/repository.py`, `backend/tests/test_system.py` cover local persistence and migration | Yes, trusted single operator, no local login |
| Supabase Auth, PostgreSQL and Storage | Partially implemented | `backend/app/storage/cloud.py`, `backend/app/storage/postgres.py`, `supabase/migrations`, `backend/tests/test_postgres.py`, `backend/tests/test_cloud.py` | SQL isolation tested. Hosted integration needs a staging project |
| Local launch and demo isolation | Fully implemented | `scripts/start.sh`, `backend/app/services/demo.py`, `backend/tests/test_demo.py` | Yes, separate ports and fresh SQLite per reset |
| Physical distance and collision prediction | Not implemented | `backend/app/detection/geometry.py` computes projected rectangle gap only | No |
| Heatmaps, predictive risk scores and case assignment | Not implemented | `frontend/components/shell.tsx` and `backend/app/schemas.py` expose charts, severity and status only | No |
| Direct RTSP or network camera ingestion | Not implemented | `frontend/components/monitor.tsx` accepts browser devices and recordings | Use an approved export |
| Multi-site operations, retention policy and durable jobs | Planned | [Roadmap](../../README.md) and process-local `backend/app/services/media.py` | Discuss as pilot prerequisites |

## Reading the evidence

The [baseline results](../PHASE-4.md) distinguish the Mac OpenCV rehearsal from Linux PyTorch checks. The [browser test](../../backend/tests/browser_smoke.py) uses a virtual camera and actual inference on prepared media. Tests also inject controlled detections to exercise edge conditions. None of these establishes site-wide accuracy, injury prevention or return on investment.

See the [endpoint inventory](../API.md), [model card](../MODEL.md) and [architecture](../ARCHITECTURE.md).
