# SiteGuard local API

The default base URL is `http://127.0.0.1:8000`. FastAPI serves the interactive specification at [/docs](http://127.0.0.1:8000/docs) and JSON at [/openapi.json](http://127.0.0.1:8000/openapi.json). Run a single worker. The API assumes a trusted local operator. It has no authentication or tenant isolation.

## HTTP

| Method | Path | Behavior |
| --- | --- | --- |
| GET | /health | API status, model state, device, upload limit, sample rate |
| POST | /api/model/load | Check digest and classes, load once, or return 503 with setup details |
| GET | /api/dashboard/stats?days=7 | Active workers and sessions, lifetime totals, cameras, recent incidents, events, daily samples and distribution. Accepts 1–90 UTC days |
| GET | /api/incidents | Returns items and total. Optional q, type, severity, status, limit (1–100) and offset |
| GET | /api/incidents/{id} | One report with source, timestamp, type, severity, confidence, description, optional bbox, media offset and evidence URL |
| POST | /api/incidents | Manually log a report, returning 201. IDs, UTC timestamps and review status are server controlled |
| PATCH | /api/incidents/{id} | JSON status of Open, Reviewed or Dismissed |
| GET | /api/incidents/{id}/evidence | Annotated JPEG, or 404 if no evidence exists |
| GET | /api/cameras | Saved browser devices and active monitoring status |
| POST | /api/cameras | JSON name, location and device_id from browser enumeration. Duplicate name or device returns 409 |
| DELETE | /api/cameras/{id} | Remove an idle profile. Returns 204, or 409 if monitoring |
| POST | /api/video/analyze | Multipart field file, Content-Length required. Returns 202 with job id. One upload job at a time |
| GET | /api/video/{id} | Poll for state, progress (null if duration unavailable), samples, latest frame result and error |
| DELETE | /api/video/{id} | Request cancellation before the next sampled frame. Existing reports are retained |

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

## Streaming

Connect to `ws://127.0.0.1:8000/ws/monitor`. Optionally append `?camera=<saved-id>` after selecting that browser device. Wait for JSON containing ready and session. Send one binary JPEG up to 2 MB and 1920 pixels per side, then wait for a JSON response before sending another. A 30 second idle timeout closes the session. Close the socket and stop browser tracks to stop monitoring.

Both WebSocket responses and a job's latest field contain the following.

| Field | Meaning |
| --- | --- |
| timestamp, offset | Analysis time in UTC, video time in seconds or null for webcam |
| width, height | Annotated frame dimensions after resizing |
| preview | Base64 JPEG without a data URL prefix |
| detections | Relevant raw classes with label, score and box |
| workers | Per-track bbox, confidence, state, helmet and vest observations and alerts |
| incidents, count | Reports generated in this sample and cumulative session count |

All boxes use pixels [left, top, right, bottom] relative to the returned frame. Error messages use an error field. Video state moves from queued to running and then complete, failed or cancelled. Jobs retain only their latest frame. The eight most recent jobs live in process memory. Polling can skip intermediate results, so use the incident list for the complete review queue.

## Counts and storage

Workers monitored is the sum of the last frame's tracked workers over running video and webcam sessions. It is not a count of unique people across time or cameras. Compliance is 100 × compliant samples divided by known samples, null if no samples qualify. The overview uses a seven-day window. Total incidents includes dismissed records. Charts exclude dismissed records and group by analysis date. Incident review does not rewrite raw PPE samples.

SQLite runs in WAL mode. `app/storage/repository.py` owns persistence and evidence lookup. To migrate, implement the same operations with PostgreSQL transactions, private object storage and authenticated, scoped reads. Replace in-process sessions with a shared worker queue before adding replicas. Add access policies per site, retention controls and an audit log before exposing the API to a network.
