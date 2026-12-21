# SiteGuard architecture

A single FastAPI worker owns the YOLO predictor, live sessions, event buffer and bounded job queue. Next.js serves the operator console. HTTP endpoints share the same repository with both processing paths and the assistant. For setup see [README](../README.md).

## System and data flow

```mermaid
flowchart TD
    UI["Next.js operator console"] -->|JPEG over WebSocket| API["FastAPI and optional operator gate"]
    UI -->|Video upload| API
    API --> S["Session registry and OpenCV sampling"]
    S --> CV["Serialized YOLOv8s inference"]
    CV --> R["Worker tracks, equipment, zone and proximity rules"]
    R -->|Preview and events| UI
    R --> DB["Repository and evidence storage"]
    DB --> L["Local SQLite and JPEG files"]
    DB --> P["Optional PostgreSQL RLS and private Supabase bucket"]
    UI -->|Review, filter, export| API
    API --> Q["Analytics, reports and assistant facts"]
    Q --> DB
    Q -->|Optional question classification only| AI["OpenAI"]
```

The default engine checks PyTorch availability. Rehearsals use OpenCV DNN with the pinned ONNX export on CPU. See [model details](MODEL.md). The two paths share one decision pipeline. A bounded queue of two incoming WebSocket messages supplements the browser's one-frame-at-a-time protocol in the startup script. A recording can be reattached from the monitor page while the API process is running.

## One sampled frame

1. Browser video inputs send one JPEG at a time to `/ws/monitor`. Recorded uploads use the multipart endpoint. The server validates length, suffix, MIME and container signature, writes a temporary file and samples via OpenCV. A job attempts to remove the temporary upload on completion, cancellation or failure. The reserved video slot stays occupied through file cleanup and session finalization. Cleanup failures surface as failed jobs. The prepared demo reel is reusable.
2. The detector verifies the pinned file and class names before using the selected runtime. Inference targets 640 pixels. The camera capture cap and configurable sampling rate reduce work on a 16 GB Mac. The API emits an annotated JPEG, worker and machinery boxes, per-item labels and cumulative incident count.
3. Workers are matched one-to-one using overlap with both measured and short-term velocity-predicted boxes. A track survives five missed samples. No face matching or persistent identity is used. Explicit negative PPE labels require unique assignment to a plausible body region and three consecutive sampled detections. Sustained positive evidence re-arms a PPE alert.
4. Zones use normalized [0,1] coordinates. The server validates 3–32 distinct points and rejects zero-area, overlapping or self-crossing edges. It tests the bottom center or box center using an inclusive ray crossing rule. The first observed inside point opens an episode, even when the worker is already inside at startup. A confirmed outside point re-arms it. Temporary loss does not imply exit. Scaling works across resolution changes. Re-draw after camera movement, crop, orientation change or a change in field of view.
5. The checkpoint supports excavators, dump trucks and wheel loaders. It has no dedicated forklift or crane class. Machine tracks require matching labels and box intersection over union of at least 0.30. Worker–machine pairs use the shortest axis-aligned rectangle gap divided by the frame diagonal. A zero gap includes touching or overlapping boxes. The configurable threshold is 0–20%, initially 2.5%. Three consecutive in-range samples open one **Potential proximity risk** per track pair. Moving apart or losing a track beyond its grace period permits a new event. Confidence is the lower object score, never an estimated probability of injury. Perspective and depth can make distant objects appear close.
6. The repository stores the source, class, severity, camera/profile, temporary worker and machine IDs, session, zone name at detection time, UTC timestamp, media offset and evidence. Incident creation and review append activity entries. Review history preserves note and resolution changes. Resolution requires a description. Dismissed items remain searchable but are excluded from incident analytics.

## Evidence timeline

The pipeline records one UTC timestamp per sampled frame before inference. All generated events from it share that timestamp and the same annotated pixels. Video offsets remain relative to the start of the clip. The session query reads evidence references in offset, timestamp and insertion order. It uses a partial index on evidence-bearing rows and performs a separate aggregate across the session. The console loads 60 alerts per page and groups coincident markers within that page. An open-only filter leaves summary counts unchanged. The sequence excludes manually created incidents without evidence.

The selected worker spotlight maps the stored box to the decoded JPEG dimensions. It uses the same centered aspect fit as the image and never edits the evidence. Open the full-size image to inspect other tracks. The rail marks distinct moments in order with equal spacing. It cannot reconstruct unrecorded frames. A single sample can yield several alerts and therefore several stored copies of a JPEG.

## Isolated rehearsals

The launch script reserves 3100 for the demo console and 8100 for its loopback API, separate from the default 3000 and 8000. The console on 3100 uses the companion API even if the normal build targets a custom address. In rehearsal the ASGI wrapper creates a new SQLite repository under `backend/data/demos` and bypasses cloud initialization. The wrapper counts mutating requests including exports, camera sockets and background tasks. An idle reset swaps the active application and event stream, keeping the loaded detector. It never deletes the previous directory. Connected event listeners receive close code 4001 and reload. Use one process per API.

The guided route accepts no paths. It compares a fixed local reel against the digest created during preparation. Preparation verifies each source digest. The local sidecar detects changes but cannot authenticate files against an attacker who can rewrite both. The first run adds a default polygon only if the training profile has none. The regular pipeline processes every sampled image. At each known three-second cut it drops motion history, PPE streaks and zone and proximity episodes while preserving monotonic track IDs. The last 30 pixels of height stay clear for attribution. Regular uploads do not assume known cuts.

## Data and permissions

Local mode stores evidence and SQLite data in the configured directory. Existing incident tables are upgraded additively. Switch to Supabase only with [the cloud guide](CLOUD.md). The cloud backend uses PostgreSQL transactions and a private image bucket. It supports one configured operator per workstation. Use only trusted media in both modes. The browser uses locally selected video solely for the zone editor until an upload is explicitly submitted from Monitoring.

The supervisor stream at `/ws/events` sends active state and a bounded window of new or updated incident summaries. The UI reconnects with exponential backoff and refetches authoritative lists. Webcam transmission requires explicit start after a disconnect. Server memory is not a durable replay log. Restarting the worker clears active streams, the job queue, event cursor and authenticated sessions. History rows with no end time can indicate an interrupted process. The live list is authoritative.

## Aggregation and export

Daily and weekly counts use UTC analysis dates. Weekly buckets start Monday and may include partial weeks. Compliance is based on known PPE samples. A restricted-zone or proximity event does not change the equipment decision. A generated report stores scope and generation metadata, not a duplicate export file. Downloads are generated from current persisted rows. CSV cells beginning with spreadsheet operators are prefixed with an apostrophe. PDF reports use built-in Latin fonts and reference evidence paths without embedding sensitive images. When evaluating larger deployments, add streaming exports and role-based review events.

## Trust and validation

- Local mode has no identity boundary beyond the trusted workstation. Keep loopback bindings, the frontend origin allowlist and trusted host checks. Use TLS and network access control before any shared deployment.
- Supabase authorization applies to HTTP, private evidence and sockets. Supabase session cookies, model keys and database credentials are never part of the frontend bundle.
- The LLM proposes a validated query intent. It cannot execute SQL, alter reports or supply numeric answer text. Programmatic templates derive results from the database. The assistant cannot measure distance or establish individual culpability.
- CI runs deterministic API and geometry tests, verified model inference on CPU, disposable PostgreSQL policy tests, and a production browser walkthrough with virtual media. This verifies software behavior. It cannot establish detection accuracy in a particular camera view.
- Following deployment trials, measure false alarms per camera-hour, missed episodes, uncertain observations, track switches and MPS latency. Validate against consented labelled footage before selecting thresholds. Retain existing human procedures.
