# SiteGuard local API

The default base URL is `http://127.0.0.1:8000`. FastAPI serves the interactive specification at [/docs](http://127.0.0.1:8000/docs) and JSON at [/openapi.json](http://127.0.0.1:8000/openapi.json). Run a single worker. The API assumes a trusted local operator. Local storage mode has no authentication or tenant isolation.

## Workspace endpoints

Use `GET /api/auth/status` to discover storage and login state. Cloud mode uses `POST /api/auth/login` with email and password and `POST /api/auth/logout`. The cookie is automatically sent with credentialed browser requests. See [configuration](CLOUD.md). Set `SITEGUARD_STORAGE=local` to use local mode. Cloud mode fails startup if configuration is incomplete.

| Method | Path | Purpose |
| --- | --- | --- |
| GET | /api/zones?camera_id=upload | Filter or list stored polygons |
| POST | /api/zones | Save a polygon and return its ID |
| PUT | /api/zones/{id} | Replace all editable fields, including the enabled flag |
| DELETE | /api/zones/{id} | Delete configuration while keeping incident history |
| GET | /api/sessions | Active summary and last 50 persisted sessions |
| GET | /api/sessions/{id}/timeline | Read evidence for a session. Use offset=0, limit=60 (1–100) and open_only=false. Unknown or inaccessible sessions return 404 |
| GET | /api/analytics | Supply days (1–90), optional end date, camera_id or zone_id for counts, severity and UTC time buckets |
| GET | /api/reports | Last 20 export records |
| GET | /api/reports/export | Specify format=csv or pdf and kind=daily, weekly, incident, camera or zone. Daily and weekly fix the period. Camera and zone need camera_id and zone_id respectively. Optional end date in YYYY-MM-DD |
| POST | /api/assistant/facts | Local question with topic and days, limited to supported intents |
| POST | /api/assistant | Free text in the question field, up to 400 characters. Requires a configured server key |
| WS | /ws/events | Active sessions and created or updated incident summaries. Reconnect with a fresh HTTP read |

### Timeline contract

The response contains `session`, `active`, `summary` and `items`. Summary keys are `total`, `pending` (Open), `high_open` and `tracks` (distinct session worker IDs). Counts cover all evidence-bearing records regardless of page or filter. Rows include the ID, type, severity, status, timestamp, offset, worker and machine context, zone name, confidence, description, bbox and evidence URL. The query offset counts rows. The item offset counts video seconds and is null for webcams. The browser requests each selected JPEG separately with credentials. A stale reference can still fail if files were removed.

### Demo-only routes

Run `bash scripts/start.sh --demo` for API port 8100 and UI port 3100. The normal application does not register either POST route. Check `demo` and `sample_ready` on `GET /health` first. Availability checks for both files. Verification occurs at analysis time.

| Method | Path | Behavior |
| --- | --- | --- |
| POST | /api/demo/analyze | Empty body. Verifies the prepared reel, reserves profile training and returns 202 with id. Poll the ordinary video job. Missing or modified sample or busy slot returns 409. Missing model returns 503 |
| POST | /api/demo/reset | Empty body. Returns reset=true after switching stores. Returns 409 while writes, sessions or analyses are active. Old event sockets close with 4001. Refresh the page and discard stale state |

Send Content-Length even for an empty POST. The local assistant endpoint remains available. Free-text routing is disabled in demo mode.

### Example zone body

```json
{
  "camera_id": "upload",
  "name": "Excavation",
  "severity": "High",
  "enabled": true,
  "reference": "feet",
  "points": [[0.15,0.55],[0.60,0.50],[0.72,0.90],[0.20,0.90]]
}
```

Use the reserved profile `upload` for footage, `default` for the default browser webcam, or a registered camera ID. Camera removal also removes its stored zones. For webcam monitoring omit the camera query parameter when using the default device. For recordings use `POST /api/video/analyze?camera=upload&threshold=0.025`. Both paths accept threshold as a 0–0.20 fraction. The UI converts percent to this ratio. The alternative reference point is `center`.

Incident filters also accept zone_id, camera_id, session_id and worker_id. Use session_id and worker_id together because IDs restart per stream. Additional types are Restricted zone entry and Potential proximity risk. A review PATCH can include notes and resolution. The detail response includes an ordered reviews list. Acknowledged and Resolved are additional statuses. Resolving requires nonempty resolution text. The previous values remain in review history.

A monitor result includes session_id, camera_id, machinery and zones. Worker observations include the list of zone IDs and nearby machine IDs. The events socket emits a snapshot with active, changes, sequence and workspace fields. The opaque workspace identifier is scoped to a repository instance. If it changes after reconnect, discard cached results and return to Overview. Each change carries its kind, sequence and an incident summary. The client refreshes affected lists on a change and after reconnect. A server restart resets sequence numbers.

## HTTP

| Method | Path | Behavior |
| --- | --- | --- |
| GET | /health | API status, demo flag, model state, engine, device, thresholds, person fallback, upload limit and sample rate |
| POST | /api/model/load | Check digest and classes, load once, or return 503 with setup details |
| GET | /api/dashboard/stats?days=7 | Active workers and sessions, lifetime totals, cameras, recent incidents, events, daily samples and distribution. Accepts 1–90 UTC days. Optional end=YYYY-MM-DD applies to trend, distribution and compliance. Active and lifetime fields stay current |
| GET | /api/incidents | Returns items and total. Optional q, type, severity, status, limit (1–100) and offset |
| GET | /api/incidents/{id} | One report with source, timestamp, type, severity, confidence, description, optional bbox, media offset and evidence URL |
| POST | /api/incidents | Manually log a report, returning 201. IDs, UTC timestamps and review status are server controlled |
| PATCH | /api/incidents/{id} | JSON status of Open, Acknowledged, Reviewed, Resolved or Dismissed |
| GET | /api/incidents/{id}/evidence | Annotated JPEG, or 404 if no evidence exists |
| GET | /api/cameras | Saved browser devices and active monitoring status |
| POST | /api/cameras | JSON name, location and device_id from browser enumeration. Duplicate name or device returns 409 |
| DELETE | /api/cameras/{id} | Remove an idle profile. Returns 204, or 409 if monitoring |
| POST | /api/video/analyze | Multipart field file, Content-Length required. Returns 202 with job id. One upload job at a time. A competing reservation returns 409. Empty or oversized uploads return 413, invalid containers or names return 415 and a staging storage error returns 507 |
| GET | /api/video/current | Active upload identity, source, profile, threshold, recheck flag and progress, or null. Use to reconnect after a reload |
| GET | /api/video/{id} | State, recheck flag, progress (null if duration unavailable), samples, summary, latest frame and error. Supply after=N with the last sample count to omit an unchanged preview |
| DELETE | /api/video/{id} | Request cancellation and keep polling until terminal state. A running frame can finish. Existing reports are retained |

Upload summary fields are workers, helmets, vests, compliant, uncertain and violation. Workers are observations. Positive gear counts use attributed detections from each sample. The last three fields describe the more conservative temporal PPE decision and sum to workers. Counters include samples skipped by polling. DELETE is cooperative and cannot cancel an already running model call.

POST, PUT and PATCH expect Content-Length without chunked encoding. The JSON body budget is 64 KiB. Multipart video has a separate configured limit plus 64 KiB for the envelope. Choose a readable container up to 30 minutes, 4K and 240 fps. Use only trusted footage. The default limit is 200 MiB. Input errors can return 411, 413, 415 or 422. Untrusted browser origins receive 403. Supabase requires operator authentication.

Manual incident body example for a test database only

```json
{
  "type": "Helmet not detected",
  "source": "Test input",
  "confidence": 0.79,
  "severity": "High",
  "description": "Operator observation for testing",
  "bbox": [12, 18, 151, 293]
}
```

The alternative type is `Vest not detected`. Confidence is 0–1, severity is High or Medium and bbox is optional. Validation errors return 422. The UI provides human review. An Open alert is a detection candidate, not a confirmed violation.

## Optional PPE recheck

Use `POST /api/video/analyze?camera=upload&recheck=true` with a video in the multipart `file` field. Default false. An invalid boolean returns 422. The flag is local to a single job. It does not affect webcam sessions, the synthetic reel or subsequent submissions. Read it back from the current-job endpoint when reconnecting. While using the isolated console, the companion API listens on 8100.

```bash
curl -fsS -F "file=@/absolute/path/to/approved.mp4" \
  "http://127.0.0.1:8100/api/video/analyze?camera=upload&recheck=true"
```

With rechecking enabled, the model can run on up to two upper-body crops per sample. A qualifying cue from a crop has `rechecked: true`. Each cue can count only once in that sample. Gear includes the accepted class name, score in `confidence`, consecutive `samples` capped at three, and a nullable uncertainty reason. On the trigger frame, `trigger_scores` and `trigger_rechecks` run oldest first. The incident description identifies crop-derived trigger scores. See [measured tradeoffs](ppe-comparison.md).

## Streaming

Connect to `ws://127.0.0.1:8000/ws/monitor`. Optionally append `?camera=<saved-id>` after selecting that browser device. Wait for JSON containing ready and session. Send one binary JPEG up to 2 MB and 1920 pixels per side, then wait for a JSON response before sending another. A 30 second idle timeout closes the session. The client stops capture if no response arrives for 45 seconds. One stream per profile and four active sessions per worker are permitted, including video analysis. Close the socket and stop browser tracks to stop monitoring.

Both WebSocket responses and a job's latest field contain the following.

| Field | Meaning |
| --- | --- |
| timestamp, offset | Analysis time in UTC, video time in seconds or null for webcam |
| width, height | Annotated frame dimensions after resizing |
| preview | Base64 JPEG without a data URL prefix |
| detections | Relevant classes with label, score, box, source_bbox and rechecked flag |
| workers | Per-track bbox, confidence, state, helmet and vest observations and alerts |
| incidents, count | Reports generated in this sample and cumulative session count |

Boxes use pixels [left, top, right, bottom]. Preview box and bbox coordinates refer to the returned JPEG. Use source_bbox with source_width and source_height for the submitted video or webcam JPEG. A missing gear box is null. Error messages use an error field. Video state moves from queued to running and then complete, failed or cancelled. Jobs retain only their latest frame. The eight most recent jobs live in process memory. Polling can skip intermediate results, so use the incident list for the complete review queue.

## Counts and storage

Workers monitored is the sum of the last frame's tracked workers over running video and webcam sessions. It is not a count of unique people across time or cameras. Compliance is 100 × compliant samples divided by known samples, null if no samples qualify. The overview uses a seven-day window. Total incidents includes dismissed records. Charts exclude dismissed records and group by analysis date. Incident review does not rewrite raw PPE samples.

SQLite runs in WAL mode. Supabase mode uses the same domain operations through a PostgreSQL adapter and a private bucket. See [the architecture](ARCHITECTURE.md) for data boundaries.
