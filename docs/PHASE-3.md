# SiteGuard AI · Phase 3 verification and delivery

**Ready for a supervised, local video demonstration.** The test input is a labelled synthetic reel. Site accuracy, physical camera access on the presentation machine and live cloud accounts remain unverified. The application supports human review. Do not rely on it to determine whether a workplace is safe.

[Three-minute script](DEMO.md) · [Setup](../README.md) · [Model and licensing](MODEL.md) · [Developer checks](DEVELOPMENT.md) · [System diagram](ARCHITECTURE.md) · [API](API.md) · [Cloud guide](CLOUD.md)

## What changed

- Refined the nine-page console, including keyboard navigation and polygon editing, recoverable view errors, explicit loading states, historical analytics, evidence review feedback, report scope, assistant retry and camera removal impact.
- Moved to a construction-specific YOLOv8s checkpoint. Both runtime formats and the person-only PyTorch companion are digest pinned. The first checkpoint returned zero worker tracks on the construction reel. The new setup associated helmets and vests with workers without relaxing confidence thresholds. Alerts still need explicit evidence or a defined spatial event.
- Added a bounded active session policy, stalled frame timeout, upload status reattachment, unchanged-preview suppression, full-clip PPE counts and limits on video length, resolution and request sizes. An upload can continue while the operator visits another page.
- Hardened cloud configuration and login error handling. Added private-response and frontend browser headers, synchronized login throttling, bounded integer filters and camera removal protection. No service or LLM key is required locally.
- Added reproducible sample preparation, offline presentation mode, health checks, a clean workspace per launch, component tests, real inference tests, Chromium screenshots and deployment guidance.

## Verification evidence

| Check | Result |
| --- | --- |
| Local arm64 Mac | 67 pytest tests passed. One disposable PostgreSQL check skipped locally. The normal macOS sandbox aborted native torch import. The application now probes safely and uses the verified OpenCV CPU runtime in that environment. |
| Presentation launch | Prepared the synthetic video, built production Next.js and started both loopback services. A fresh demo run had no prior incidents or zones. Health, model load, real multipart upload, progress through completion, job lookup, a training polygon, JPEG evidence, review, CSV, PDF and a local assistant summary worked. Both services shut down cleanly. |
| WebSocket | Repeated stream connection, recorded frame transfer, person detection, disconnection and restart on the Mac. No active session left. Separate controlled tests exercised simultaneous profiles, duplicate rejection, malformed payloads and alert suppression. |
| Frontend | Five component and utility tests passed. Formatting check, lint, strict TypeScript and production build passed. Local Chromium launch was blocked by system permissions. See the Linux browser job below. |
| Dependency and repository checks | npm audit reported zero findings after the lint dependency update. pip-audit reported no known vulnerabilities in the installed Python packages. Git integrity, whitespace, local Markdown links and a tracked-file size, media and credential-pattern scan passed. These checks are limited to the versions and patterns tested. |
| Provider limits | Auth and private Storage requests and language model responses used test transports. No operator credentials or external LLM key were provided. The separate hosted macOS job remained queued on earlier attempts and is available by manual workflow dispatch. No MPS speed claim. |

[GitHub Actions run 50852154544](https://github.com/Antrikshcodes/open-innovation-ps/actions/runs/50852154544) passed on application commit `2b0aea74187ade010c6907f1b26805889e3c77d0`. Later changes are documentation only. On Linux, 67 tests passed, one PostgreSQL test was skipped in the ordinary suite and passed separately against a disposable database. The production Chromium flow used virtual media and verified real ONNX-generated evidence, incident review and resolution, responsive navigation, preference persistence, zone and camera operations, analytics, exports and cited local answers. PyTorch CPU preflight reported 96 worker observations, 48 associated helmet detections and 60 vest detections. The difference from OpenCV is a reason to keep the same runtime throughout a demo.

## Measurements and interpretation

On the isolated CPU rehearsal with default thresholds, 48 sampled frames from eight repeated synthetic stills produced 96 worker observations. There were 48 attributed helmet detections and 54 attributed vest detections. The temporal policy assessed 24 samples as compliant, 72 uncertain and zero as sustained PPE violations. The displayed compliance rate therefore applies to 24 observations only. No count here measures unique people.

The documented training polygon yielded nine zone alerts. One review was saved and reflected in the assistant answer. The reel produced zero PPE or proximity incidents. Negative PPE and proximity episodes were covered with controlled model outputs. Repeated stills do not validate motion, a real boundary crossing or site safety. With the demo runtime, two preflight passes measured subsequent median frame pipeline times of 52.3 and 54.1 ms. These exclude model load, file decode, transport and rendering.

A separate temporary SQLite benchmark used 20,000 generated rows, 200 matches per filter, five repeats of 25 calls and a warm filesystem. Median lookup time per call for open status with a single returned row fell from 1.401 to 0.355 ms. A camera filter with 15 returned rows went from 1.525 to 0.353 ms. These are local measurements, not latency guarantees.

## Presentation commands

From the repository root, install once with `bash scripts/setup.sh`. For permitted noncommercial testing, prepare the credited synthetic reel with `bash scripts/rehearse.sh --synthetic`. To use authorized footage instead, pass the clip path in place of that flag. Start with `bash scripts/start.sh --demo`. In a second terminal, run `bash scripts/check.sh`. Follow the [timed walkthrough](DEMO.md). Regular development uses `bash scripts/start.sh`.

## Next field checks

Run the physical camera on the presentation machine and benchmark the preferred compute device. Evaluate real annotated site clips for missed alerts, false alarms, gear attribution and track stability. Validate provider credentials, storage policies, retention, role separation and recovery in staging before expanding access. Single-process queues are temporary. A crash may strand an upload. Monocular proximity is a projected image gap only.

## Phase 3 commit ledger

Full hashes in chronological order since [Phase 2](PHASE-2.md). The final documentation commit containing this ledger is identified in the delivery message and the [file history](https://github.com/Antrikshcodes/open-innovation-ps/commits/main/docs/PHASE-3.md).

| Commit | Change |
| --- | --- |
| [`0a57e2f1f14dc42d7aee4b042823ee20c4c77328`](https://github.com/Antrikshcodes/open-innovation-ps/commit/0a57e2f1f14dc42d7aee4b042823ee20c4c77328) | Fail closed on incomplete cloud setup and redact invalid login payloads |
| [`d79edefcd70b1e76fd553cc7dd4f172ac343579d`](https://github.com/Antrikshcodes/open-innovation-ps/commit/d79edefcd70b1e76fd553cc7dd4f172ac343579d) | Refresh lint dependency lockfile to clear the minimatch advisory |
| [`e3ea66c35176c5dd174009fedf2129d72adf55c0`](https://github.com/Antrikshcodes/open-innovation-ps/commit/e3ea66c35176c5dd174009fedf2129d72adf55c0) | Support proxy-configured HTTP clients and clarify explicit storage selection |
| [`659db4e32c37aafb9a2e60a5efb9946ec3d569a7`](https://github.com/Antrikshcodes/open-innovation-ps/commit/659db4e32c37aafb9a2e60a5efb9946ec3d569a7) | Bound write requests and query ranges and prevent caching of safety records |
| [`19f7deb4bd2c66eff88aa9e0e07bdf7776486c68`](https://github.com/Antrikshcodes/open-innovation-ps/commit/19f7deb4bd2c66eff88aa9e0e07bdf7776486c68) | Expose guarded confidence thresholds and clip predictions to frame bounds |
| [`b45ad25ed4ad6b20b14be3dbfc4ebb7c9ea0605c`](https://github.com/Antrikshcodes/open-innovation-ps/commit/b45ad25ed4ad6b20b14be3dbfc4ebb7c9ea0605c) | Serialize camera removal with sessions and protect disconnect cleanup |
| [`784a2bab0310a333f64130c90bf91e6b26dab9b4`](https://github.com/Antrikshcodes/open-innovation-ps/commit/784a2bab0310a333f64130c90bf91e6b26dab9b4) | Index incident filters and align historical KPI windows with exports |
| [`04cdc6dcc053c5a5edf70fa3e0d301801ab4e513`](https://github.com/Antrikshcodes/open-innovation-ps/commit/04cdc6dcc053c5a5edf70fa3e0d301801ab4e513) | Synchronize analytics date filters and show real model and review state on overview |
| [`625c06c94f5308496583364c82480c291aa50dcf`](https://github.com/Antrikshcodes/open-innovation-ps/commit/625c06c94f5308496583364c82480c291aa50dcf) | Refine navigation, keyboard focus and loading states and guard the console against framing |
| [`105ef0afb4dda67f5365680b88ed87ea8f7caf2b`](https://github.com/Antrikshcodes/open-innovation-ps/commit/105ef0afb4dda67f5365680b88ed87ea8f7caf2b) | Cancel obsolete requests, debounce incident filters and improve evidence review feedback |
| [`894e66e524fb6c2500279e478f28d997ac43803f`](https://github.com/Antrikshcodes/open-innovation-ps/commit/894e66e524fb6c2500279e478f28d997ac43803f) | Allow upload reattachment, skip duplicate previews and bound long or oversized videos |
| [`a4ed78a7b0714ab81d4836424af18b5437862d5a`](https://github.com/Antrikshcodes/open-innovation-ps/commit/a4ed78a7b0714ab81d4836424af18b5437862d5a) | Recover interrupted analysis polling and release stalled webcam streams |
| [`4d56ff9b819e2a69a74d71a79eb15813ead32299`](https://github.com/Antrikshcodes/open-innovation-ps/commit/4d56ff9b819e2a69a74d71a79eb15813ead32299) | Rehearse a local clip in temporary storage and require a real person detection in CI |
| [`0db519899f9de4f810126a81e3f34bd850154c90`](https://github.com/Antrikshcodes/open-innovation-ps/commit/0db519899f9de4f810126a81e3f34bd850154c90) | Start isolated offline demo workspaces and check both loopback services |
| [`31b1890238a1e9455063b43f8a0f37dced3a18c1`](https://github.com/Antrikshcodes/open-innovation-ps/commit/31b1890238a1e9455063b43f8a0f37dced3a18c1) | Guide the isolated demo from zone setup through analytics and enable keyboard vertex editing |
| [`88f94545bdc4f8fbbd9a21f768eebf75a67e0a14`](https://github.com/Antrikshcodes/open-innovation-ps/commit/88f94545bdc4f8fbbd9a21f768eebf75a67e0a14) | Show report scope and download status, retry assistant queries and clarify camera removal |
| [`38408a744ab1c76651e0638384757ca5528b135f`](https://github.com/Antrikshcodes/open-innovation-ps/commit/38408a744ab1c76651e0638384757ca5528b135f) | Exercise worker inference on an attributed synthetic construction test reel |
| [`4e3316b80548b66176be25a589ae96a3d184b0e6`](https://github.com/Antrikshcodes/open-innovation-ps/commit/4e3316b80548b66176be25a589ae96a3d184b0e6) | Review genuine inference evidence in browser QA and capture empty-state previews |
| [`42099cb3e09860c1a2f1bad08e910f21d981b192`](https://github.com/Antrikshcodes/open-innovation-ps/commit/42099cb3e09860c1a2f1bad08e910f21d981b192) | Recover missing worker tracks with verified person-only YOLO inference |
| [`1297f331900265a09b9e5b4f051c906308935c8d`](https://github.com/Antrikshcodes/open-innovation-ps/commit/1297f331900265a09b9e5b4f051c906308935c8d) | Test dashboard rendering, feedback controls, camera guidance and period selection |
| [`68f925512f956d04194494854a9661c4e9c46174`](https://github.com/Antrikshcodes/open-innovation-ps/commit/68f925512f956d04194494854a9661c4e9c46174) | Isolate fatal macOS PyTorch import failures from the API process |
| [`318f3d52d422441531215ee877e8937b5374dbae`](https://github.com/Antrikshcodes/open-innovation-ps/commit/318f3d52d422441531215ee877e8937b5374dbae) | Verify native CPU inference on macOS alongside the Linux browser and database suite |
| [`70e44bd9c205f48131e4646cf60e2fa28ad4d433`](https://github.com/Antrikshcodes/open-innovation-ps/commit/70e44bd9c205f48131e4646cf60e2fa28ad4d433) | Distinguish attributed PPE decisions from raw model boxes in preflight |
| [`7170d6c541a2a2a728c73c0d143ca0d825efc8c6`](https://github.com/Antrikshcodes/open-innovation-ps/commit/7170d6c541a2a2a728c73c0d143ca0d825efc8c6) | Include real desktop and mobile screenshots from the isolated browser walkthrough |
| [`cee05f5b7f988243416841cd74c9da9bebbc2eb7`](https://github.com/Antrikshcodes/open-innovation-ps/commit/cee05f5b7f988243416841cd74c9da9bebbc2eb7) | Decode BuildVision ONNX output with class-aware suppression and letterbox reversal |
| [`214d1b8cd3664301757d820eb15937f1e59708c4`](https://github.com/Antrikshcodes/open-innovation-ps/commit/214d1b8cd3664301757d820eb15937f1e59708c4) | Use BuildVision YOLOv8s with verified PyTorch and OpenCV CPU paths |
| [`e06a4ab6fa3826a300245d18ac6f6dbef4dbe36d`](https://github.com/Antrikshcodes/open-innovation-ps/commit/e06a4ab6fa3826a300245d18ac6f6dbef4dbe36d) | Show the active inference runtime and verified checkpoint in Settings |
| [`2908d9f45be76d5212039ddcc9be56bbef1c648b`](https://github.com/Antrikshcodes/open-innovation-ps/commit/2908d9f45be76d5212039ddcc9be56bbef1c648b) | Assert worker-associated helmet and vest labels and real zone evidence over WebSocket |
| [`4df60d02cd543f2b950ad8766bc8f1742c7bc1c5`](https://github.com/Antrikshcodes/open-innovation-ps/commit/4df60d02cd543f2b950ad8766bc8f1742c7bc1c5) | Count equipment observations across every sampled upload frame without retaining footage |
| [`6147de363ea2c19226da15bbfd6ac573f41df042`](https://github.com/Antrikshcodes/open-innovation-ps/commit/6147de363ea2c19226da15bbfd6ac573f41df042) | Show assessed sample coverage beside compliance and full-clip PPE counts |
| [`ffce42b748457ee1731fcaf435ed6fcc60c244cb`](https://github.com/Antrikshcodes/open-innovation-ps/commit/ffce42b748457ee1731fcaf435ed6fcc60c244cb) | Rehearse the production bundle and standardize demo inference on the tested OpenCV runtime |
| [`737a72437ab52ad1d1b766c7490e45482d56c7e5`](https://github.com/Antrikshcodes/open-innovation-ps/commit/737a72437ab52ad1d1b766c7490e45482d56c7e5) | Document model provenance, runtime differences, thresholds and index migration |
| [`bf5b09be32a334fd6921a0d8a8bf1f6990dae154`](https://github.com/Antrikshcodes/open-innovation-ps/commit/bf5b09be32a334fd6921a0d8a8bf1f6990dae154) | Map streaming boundaries, upload recovery and historical API semantics |
| [`2b0aea74187ade010c6907f1b26805889e3c77d0`](https://github.com/Antrikshcodes/open-innovation-ps/commit/2b0aea74187ade010c6907f1b26805889e3c77d0) | Clarify setup and incident labels and check the upload summary in Chromium |
| [`5ce4f579da27f3a8e3ec6ef5d33217987edcf86e`](https://github.com/Antrikshcodes/open-innovation-ps/commit/5ce4f579da27f3a8e3ec6ef5d33217987edcf86e) | Script a three-minute evidence walkthrough with attribution and non-destructive reset |
| [`7eae67b5a74baed6f356213b0a1e140faa1b7327`](https://github.com/Antrikshcodes/open-innovation-ps/commit/7eae67b5a74baed6f356213b0a1e140faa1b7327) | Record verification gates, operator boundaries and pre-stage checks |
| [`e53755cb54efc68174e9fbada3a059b823687581`](https://github.com/Antrikshcodes/open-innovation-ps/commit/e53755cb54efc68174e9fbada3a059b823687581) | Publish the illustrated quick start, architecture and hackathon guide |

## File inventory

| Path | Change |
| --- | --- |
| `.env.example` | Updated |
| `.github/workflows/verify.yml` | Updated |
| `.gitignore` | Updated |
| `README.md` | Updated |
| `backend/app/api/routes.py` | Updated |
| `backend/app/config.py` | Updated |
| `backend/app/detection/model.py` | Updated |
| `backend/app/detection/onnx.py` | New |
| `backend/app/detection/risk.py` | Updated |
| `backend/app/detection/tracking.py` | Updated |
| `backend/app/main.py` | Updated |
| `backend/app/services/analytics.py` | Updated |
| `backend/app/services/media.py` | Updated |
| `backend/app/storage/cloud.py` | Updated |
| `backend/app/storage/repository.py` | Updated |
| `backend/download_model.py` | Updated |
| `backend/preflight.py` | New |
| `backend/requirements.txt` | Updated |
| `backend/sample_clip.py` | New |
| `backend/tests/browser_smoke.py` | Updated |
| `backend/tests/test_analytics.py` | Updated |
| `backend/tests/test_cloud.py` | Updated |
| `backend/tests/test_onnx.py` | New |
| `backend/tests/test_preflight.py` | New |
| `backend/tests/test_privacy.py` | New |
| `backend/tests/test_system.py` | Updated |
| `docs/API.md` | Updated |
| `docs/ARCHITECTURE.md` | Updated |
| `docs/CLOUD.md` | Updated |
| `docs/DEMO.md` | Updated |
| `docs/DEVELOPMENT.md` | New |
| `docs/MODEL.md` | Updated |
| `docs/screens/overview-1440.png` | New |
| `docs/screens/overview-390.png` | New |
| `frontend/app/assistant/page.tsx` | Updated |
| `frontend/app/cameras/page.tsx` | Updated |
| `frontend/app/error.tsx` | New |
| `frontend/app/globals.css` | Updated |
| `frontend/app/incidents/page.tsx` | Updated |
| `frontend/app/loading.tsx` | New |
| `frontend/app/reports/page.tsx` | Updated |
| `frontend/app/settings/page.tsx` | Updated |
| `frontend/app/zones/page.tsx` | Updated |
| `frontend/components/auth.tsx` | Updated |
| `frontend/components/breakdown.tsx` | Updated |
| `frontend/components/charts.tsx` | Updated |
| `frontend/components/incident-detail.tsx` | Updated |
| `frontend/components/monitor.tsx` | Updated |
| `frontend/components/overview.tsx` | Updated |
| `frontend/components/shell.tsx` | Updated |
| `frontend/lib/api.ts` | Updated |
| `frontend/next.config.ts` | Updated |
| `frontend/package-lock.json` | Updated |
| `frontend/package.json` | Updated |
| `frontend/tests/console.test.tsx` | New |
| `scripts/check.sh` | New |
| `scripts/rehearse.sh` | New |
| `scripts/start.sh` | Updated |
| `supabase/migrations/003_lookup_indexes.sql` | New |
| `docs/PHASE-3.md` | New |
