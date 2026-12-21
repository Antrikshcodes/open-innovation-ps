# SiteGuard AI

**See the Risk. Prevent the Incident.**

A local PPE monitoring console for Apple silicon. Select a webcam or upload site footage, inspect annotated samples, and review potential helmet and safety vest incidents with their evidence. The dashboard starts empty. All observations come from the local API.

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

## Demo walkthrough

1. In **Cameras**, select **Add camera**, name the location, scan, grant access and save. Alternatively, use the default webcam directly in **Live monitoring**.
2. Start monitoring. The camera sends JPEGs with one request in flight. A live control remains visible across pages. Stop when finished.
3. For a recorded demo, choose **Upload video** on Overview. Select an MP4, MOV, WebM, MKV or AVI up to 200 MB and 4K. MP4 with H.264 is recommended. Monitor progress, latest annotated frame, worker tracks, class confidences and incident count. Use consenting, staged footage with a clear view of each worker.
4. Inspect a report under **Incidents**. Review the annotated image, source, video offset and confidence. Mark reviewed, dismiss or reopen. **Analytics** filters by the last 7, 14, 30 or 90 UTC days.
5. A missed PPE detection alone never opens an incident. Explicit negative evidence must persist across three sampled observations. No alert is not proof of safety. Use this prototype for human review.

## Implementation

| Directory | Responsibility |
| --- | --- |
| frontend/app | Next.js App Router pages, TypeScript, Tailwind CSS and responsive styling |
| frontend/components | shadcn-style Radix primitives, navigation, Recharts and webcam/upload controls |
| backend/app/api | FastAPI, Pydantic validation and WebSocket lifecycle |
| backend/app/detection | Ultralytics YOLOv8n, PyTorch MPS/CPU, person association, tracking, annotation and alert logic |
| backend/app/services | OpenCV sampling, bounded jobs and active sessions |
| backend/app/storage | SQLite repository, evidence files and daily aggregations |
| backend/tests | API, media, tracker and browser checks |

Read the [model card and thresholds](docs/MODEL.md) and [endpoint guide](docs/API.md) before evaluating the detector. The model card labels the checkpoint MIT. Review the separate Ultralytics licensing terms before public or commercial deployment.

## Configuration and troubleshooting

- The root `.env.example` lists settings. Default sampling is two frames per second. Use `SITEGUARD_DEVICE=cpu` if MPS gives problems or lower `SITEGUARD_SAMPLE_FPS` to 1 for less load. Restart the API after changing settings. Use one Uvicorn worker to keep a single model and session registry.
- Browser camera permission requires localhost or HTTPS. Check browser permissions and macOS Privacy & Security → Camera. Close other camera applications if the device is busy. Re-register a device if its browser ID changes.
- If the model is missing or its digest is invalid, rerun the installer. It downloads the pinned file and checks its SHA-256. Replacing the model requires reviewing class names and updating the code and digest.
- Keep the default loopback binding. This local MVP has no login, access controls or automatic retention policy. Uploaded originals are temporary. Evidence JPEGs, camera IDs, filenames and reports persist in `backend/data`. Protect the directory and delete evidence according to your site's policy. A forced shutdown can leave temporary uploads behind.
- The frontend reads `NEXT_PUBLIC_API_URL` from `frontend/.env.local` at build time if overridden. Add custom local frontend origins to `SITEGUARD_ORIGINS` on the API. Use a consistent browser origin for saved camera IDs.

## Verify changes

```bash
cd backend
source .venv/bin/activate
python -m pytest -q
cd ../frontend
npm run lint
npm run typecheck
npm run build
npm start
```

The test suite uses isolated databases, generated frames and controlled detections. Its checkpoint smoke test runs only when the pinned weights are installed. The [verification workflow](.github/workflows/verify.yml) installs CPU PyTorch, downloads the checkpoint, runs those checks and exercises browser navigation, virtual camera streaming, uploads and incident review against a disposable database.

## Next phase

Validate on labelled construction footage, calibrate thresholds and compare tracking approaches. Add authenticated site roles, retention policies, private Supabase storage and longer-lived job recovery. This phase supports browser webcams and sampled previews. RTSP ingestion, calibrated site-specific accuracy and full annotated video export remain future work.
