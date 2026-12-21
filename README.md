# SiteGuard AI

**See the Risk. Prevent the Incident.**

A safety monitoring console for Apple silicon, with local SQLite or optional Supabase persistence. Select a webcam or upload site footage, inspect annotated samples, and review potential helmet and safety vest incidents with their evidence. The dashboard starts empty. All observations come from the local API.

[Phase 3 results and commits](docs/PHASE-3.md) · [Three-minute demo](docs/DEMO.md) · [Architecture](docs/ARCHITECTURE.md) · [Development](docs/DEVELOPMENT.md) · [API](docs/API.md) · [Model card](docs/MODEL.md)

## Why SiteGuard

A supervisor reviewing long recordings must find the few frames that deserve attention and record the follow-up. SiteGuard samples a webcam or recording, tracks workers within the session and groups repeated observations into reviewable episodes. Each detected incident links to annotated evidence, a source, a timestamp and a review history. Low-confidence or conflicting PPE evidence stays uncertain.

## Screenshots

![SiteGuard safety overview showing the empty monitoring station, camera status, review queue and trends](docs/screens/overview-1440.png)

[Mobile overview at 390 px](docs/screens/overview-390.png) · Captured with Playwright before any camera or incident was added.

## Features

Use **Restricted zones** to draw a polygon on a local clip, captured webcam frame or normalized grid. Choose the matching camera profile, enable it and set severity. The editor supports moving vertices and manual coordinate entry. Boundaries are included. An overlap alone does not trigger entry.

**Live monitoring** displays temporary worker and supported machine tracks. Adjust the projected box gap before starting. The same rules run for webcams and uploaded videos. A potential proximity event requires three consecutive samples. The display never infers metres or absolute danger from a single camera. Notifications and active sessions follow the operator across pages.

**Incidents** supports acknowledgment, review notes, resolution, dismissal, reopening and filtering by zone, session and worker. **Analytics** shows helmet, vest, zone and potential proximity counts by day or week. **Reports** downloads PDF or CSV for selected periods and profiles. **Safety assistant** has eight local preset questions. Add an optional OpenAI key to classify typed questions into bounded database queries. The backend computes the answers and links to records.

- [Architecture and decision rules](docs/ARCHITECTURE.md)
- [Supabase, Storage and LLM setup](docs/CLOUD.md)
- [Demo instructions](docs/DEMO.md)
- [API contracts](docs/API.md)

## Run on macOS

Use Node.js 22 or 24, Git and [uv](https://docs.astral.sh/uv/). The Python 3.12 environment below keeps PyTorch and OpenCV separate from your system Python. From an existing checkout, skip the clone and enter the repository root.

**One-terminal setup**

```bash
git clone https://github.com/Antrikshcodes/open-innovation-ps.git
cd open-innovation-ps
bash scripts/setup.sh
bash scripts/start.sh
```

Keep the terminal open and visit [the dashboard](http://127.0.0.1:3000). Use Ctrl+C to stop both services. On later runs, only the start command is needed.

### Manual setup

**Terminal 1 · API**

```bash
git clone https://github.com/Antrikshcodes/open-innovation-ps.git
cd open-innovation-ps
cp -n .env.example .env
cd backend
uv venv --python 3.12
source .venv/bin/activate
uv pip install -r requirements.txt
python download_model.py
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

**Terminal 2 · Dashboard** (from the repository root)

```bash
cd frontend
npm ci
npm run dev
```

Open [SiteGuard](http://127.0.0.1:3000) and choose **Settings → Load and verify model**. The API and dashboard work without weights, but detection remains unavailable. See [API health](http://127.0.0.1:8000/health) and [interactive API documentation](http://127.0.0.1:8000/docs). No Supabase account, keys or cloud inference service are required. Initial package and model downloads require internet.

## Hackathon quick start

After setup, use a consenting, authorized clip in a safe training environment. Replace the path below with your clip, or substitute `--synthetic` for the path to prepare the optional noncommercial [Simuletic test reel](docs/DEMO.md). The reel consists of repeated synthetic stills. It exercises real inference and should never be presented as site footage.

```bash
bash scripts/rehearse.sh "/absolute/path/to/approved.mp4"
bash scripts/start.sh --demo
```

Run `bash scripts/check.sh` in another terminal. Demo mode selects the OpenCV CPU runtime, local queries and a new isolated directory each time. It needs no credentials. Use the [timed script and zone coordinates](docs/DEMO.md). Prepare and build before going offline.

## Demo walkthrough

1. In **Cameras**, select **Add camera**, name the location, scan, grant access and save. Alternatively, use the default webcam directly in **Live monitoring**.
2. Start monitoring. The camera sends JPEGs with one request in flight. A live control remains visible across pages. Stop when finished.
3. For a recorded demo, choose **Upload video** on Overview. Select an MP4, MOV, WebM, MKV or AVI up to 200 MiB, 30 minutes and 4K. MP4 with H.264 is recommended. Monitor progress, latest annotated frame, worker tracks, class confidences and incident count. Use consenting, staged footage with a clear view of each worker.
4. Inspect a report under **Incidents**. Review the annotated image, source, video offset and confidence. Mark reviewed, dismiss or reopen. **Analytics** filters by the last 7, 14, 30 or 90 UTC days.
5. A missed PPE detection alone never opens an incident. Explicit negative evidence must persist across three sampled observations. No alert is not proof of safety. Use this prototype for human review.

## Architecture and technology

Next.js communicates with one FastAPI worker over HTTP and WebSockets. Both webcam and file paths feed the same sampling, YOLO detection, tracking and incident logic. The repository stores evidence and review history. Analytics, exports and assistant responses query those records. See the [architecture diagram and data flow](docs/ARCHITECTURE.md).

| Directory | Responsibility |
| --- | --- |
| frontend/app | Next.js App Router pages, TypeScript, Tailwind CSS and responsive styling |
| frontend/components | shadcn-style Radix primitives, navigation, Recharts and webcam/upload controls |
| backend/app/api | FastAPI, Pydantic validation and WebSocket lifecycle |
| backend/app/detection | BuildVision YOLOv8s, optional YOLOv8n person fallback, PyTorch MPS/CPU and OpenCV ONNX, person association, tracking, annotation and alert logic |
| backend/app/services | OpenCV sampling, bounded jobs and active sessions |
| backend/app/storage | SQLite and PostgreSQL repositories, Supabase Auth, evidence and RLS |
| backend/tests | API, media, tracker and browser checks |

Read the [model card and thresholds](docs/MODEL.md) and [endpoint guide](docs/API.md) before evaluating the detector. BuildVision v0.3 is marked AGPL-3.0. Review model and Ultralytics licensing terms before distribution. The setup script downloads the pinned files and checks their digests. Rerun setup after upgrading from an earlier checkpoint.

## Optional services

Use the [Supabase and assistant guide](docs/CLOUD.md) to apply the three migrations, configure an operator and enable private JPEG storage. Select `SITEGUARD_STORAGE=supabase` only after populating all required backend settings. For free-text classification set `OPENAI_API_KEY` on the backend and restart. Suggested questions remain local. Keep every credential out of frontend code.

## Configuration and troubleshooting

- If PyTorch cannot initialize, set `SITEGUARD_ENGINE=opencv` and restart. This uses ONNX on CPU. Use Settings to inspect the loaded engine and the PPE thresholds. An installed checkpoint alone does not establish that inference works.

- The root `.env.example` lists settings. Default sampling is two frames per second. Use `SITEGUARD_DEVICE=cpu` if MPS gives problems or lower `SITEGUARD_SAMPLE_FPS` to 1 for less load. Restart the API after changing settings. Use one Uvicorn worker to keep a single model and session registry.
- Browser camera permission requires localhost or HTTPS. Check browser permissions and macOS Privacy & Security → Camera. Close other camera applications if the device is busy. Re-register a device if its browser ID changes.
- If the model is missing or its digest is invalid, rerun the installer. It downloads the pinned file and checks its SHA-256. Replacing the model requires reviewing class names and updating the code and digest.
- Keep the default loopback binding. Local mode has no login. Optional Supabase mode uses password sign-in and private evidence. Neither mode has an automatic retention policy. Uploaded originals are temporary. Evidence JPEGs, camera IDs, filenames and reports persist in `backend/data`. Protect the directory and delete evidence according to your site's policy. A forced shutdown can leave temporary uploads behind.
- The frontend reads `NEXT_PUBLIC_API_URL` from `frontend/.env.local` at build time if overridden. Add custom local frontend origins to `SITEGUARD_ORIGINS` on the API. Use a consistent browser origin for saved camera IDs.

## Verify changes

```bash
cd backend
source .venv/bin/activate
python -m pytest -q
cd ../frontend
npm test
npm run lint
npm run typecheck
npm run build
npm start
```

The test suite uses isolated databases, generated frames and controlled detections. Its checkpoint smoke test runs only when the pinned weights are installed. The [verification workflow](.github/workflows/verify.yml) installs CPU PyTorch, downloads the checkpoint, runs those checks and exercises browser navigation, virtual camera streaming, uploads and incident review against a disposable database.

The CI workflow also creates a disposable PostgreSQL cluster to check all three migrations and application row isolation. The test uses stand-ins for Supabase-specific Auth and Storage schema objects. Auth and Storage HTTP calls and LLM intent responses use controlled test transports. Live provider access requires project configuration.

See the [development guide](docs/DEVELOPMENT.md) for the full verification sequence, audit commands and test boundaries.

## Known limits and roadmap

This version runs one API process on a trusted workstation. Cloud mode is restricted to a single configured operator. Camera profiles refer to browser devices, with no RTSP support. The latest annotated samples and incident evidence are available. There is no full-length rendered video download. Default sampling can miss brief events. Tracking IDs can switch or expire. Use matched camera framing for every zone.

Next, benchmark CPU and MPS with labelled, consented construction videos. Establish false-alert and recall targets, validate the two cloud integrations in a staging project, and add team roles, evidence retention, camera calibration and durable job recovery before broader use.
