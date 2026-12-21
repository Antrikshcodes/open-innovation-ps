# Development and verification

Use the [native setup](../README.md) on the target Mac with Python 3.12, Node 22 or 24 and uv. Run one API process. OpenCV, model state and browser camera permission stay on the workstation. Docker is optional and no container service is necessary.

## Local gates

From the project root, after setup and before starting the frontend development server, run the following.

```bash
(cd backend && .venv/bin/python -m pytest -q)
(cd frontend && npm ci && npm test && npm run format:check && npm run lint && npm run typecheck && npm run build)
(cd frontend && npm audit)
uvx pip-audit --path backend/.venv/lib/python3.12/site-packages
git diff --check
git status --short
```

The standalone model tests use installed weights. The real WebSocket test also requires the [synthetic test reel](DEMO.md). Without these resources, pytest explicitly skips relevant checks. The PostgreSQL test needs a disposable cluster, never a production DSN. Use the included Linux workflow to test all four SQL migrations. Keep local credentials in the ignored environment file and never use a real site database for browser testing.

## Verification workflow

[Verify SiteGuard](../.github/workflows/verify.yml) covers the following areas.

| Gate | Coverage |
| --- | --- |
| Python | Storage, review history, filtering, auth, geometry, tracking, ambiguous detections, duplicate suppression, concurrency, decoding, sessions, reports and assistant intent validation |
| Inference | Direct PyTorch preflight on CPU and real OpenCV worker, helmet and vest detections streamed over a test socket. Controlled fixtures exercise sustained negative labels and proximity rules |
| Postgres | Two simulated users, tenant separation, data access and aggregate checks on disposable PostgreSQL |
| UI | Nine rendering, timeline, grouped shortcut and error-handling tests, ESLint, strict TypeScript and a production webpack build |
| Chromium | Responsive overview, menu, virtual camera start/stop, video upload, detector-generated zone evidence, status changes, persisted preference, zone edits and deletion, CSV, PDF, cited answer, resolution, camera removal, reset, guided synthetic analysis, JPEG decode, focus and timeline review |

Workflow dispatch also requests a hosted macOS CPU run. Hosted runners can queue. No workflow tests a physical webcam or proves MPS usage. Browser artifacts include empty overview screenshots and timeline and monitor views with the media areas masked. The workflow exercises a local test account configuration. The synthetic media attribution and restrictions apply to the reel, which stays outside Git.

## Stage readiness

Use [the judge checklist](demo-readiness-checklist.md) and `bash scripts/start.sh --pitch` for combined startup. With a synthetic rehearsal already running and empty, use `bash scripts/check.sh --pitch` to repeat the checks. The check uses the fixed loopback addresses of the demo, verifies the local sample digest and checks for prior activity or configured profiles before requesting a model load. It fails if the API reports a different workspace, storage mode or detector runtime. The check never creates a zone, uploads a clip or resets the workspace. Test its failure paths with `(cd backend && .venv/bin/python -m pytest -q tests/test_pitch_check.py)`.

The [Chromium test](../backend/tests/browser_smoke.py) runs the real guided analysis after reset. It selects a marker with simultaneous alerts and verifies that **Next alert** changes worker while keeping that marker selected. It saves a note, checks the reviewed state and selects the open queue.

## Browser rehearsal

The browser check starts at `http://127.0.0.1:3100` and requires an empty demo API at port 8100. It refuses normal mode. Run against a fresh rehearsal with the sample prepared. Use the workflow for Playwright installation and virtual camera flags. This is a destructive test of the disposable demo workspace, including the reset control. It never needs real worker footage.

## Security and operating assumptions

- Local mode is for a trusted single-user Mac. Bind both services to loopback. Do not use a public tunnel. An origin check is not authentication for local programs. Never upload untrusted media or expose the decoder to the internet.
- Keep the dashboard and API on the same hostname. CORS uses an explicit allowlist. The frontend denies embedding and restricts camera use. Responses with private evidence are uncached. Validate real operator sign-in, logout, private storage permissions and evidence removal on a staging project before using cloud mode.
- The model installer checks digests. Private evidence remains on disk or in a private bucket after review. A force quit can leave temporary uploads. Protect the working directory and apply appropriate retention and deletion procedures. Keep console logs and screenshots free of real site details.
- Authorization in Supabase mode is scoped to one configured operator. Use a restricted database role, TLS and RLS as described in [Cloud](CLOUD.md). The language model receives only a typed question and a bounded classification schema. Free text can still contain private information. Never paste identifying material.
- The new local indexes apply automatically. For a previously migrated Supabase project apply only the missing migrations in numeric order. Avoid rerunning initial table creation.
- Time measurement in `preflight.py` covers sampled-frame processing after decode and model load, including inference, tracking, annotation and repository updates. It excludes transfer and browser presentation. Benchmark using the intended camera framing before adjusting thresholds. Count repeated samples separately from distinct events.

## Before taking the stage

Complete the [three-minute rehearsal](DEMO.md) with the actual laptop and browser. Test permission denial, a disconnected camera and a fresh launch without connectivity after all downloads. Keep the authorized clip and demo label visible. Close other applications using the webcam. If GPU performance is unknown use the tested CPU path.
