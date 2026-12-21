# How SiteGuard reaches a decision

**For a product judge.** A supervisor opens a webcam or recording and chooses a camera profile. The laptop looks for people and equipment in selected frames. It keeps a temporary number on each worker and checks rules for that view. When a rule fires, the console saves the marked image. A person can check what happened, add a note and record a decision.

**For a technical judge.** The browser sends one JPEG at a time over a WebSocket or uploads a file over HTTP. A single FastAPI process shares one serialized detector. Each monitoring session owns its tracks and rule history. SQLite holds the records and local files hold the images. The console fetches one selected JPEG at a time and draws the optional highlight using the saved box.

```mermaid
flowchart TD
    UI["Next.js operator console"] -->|WebSocket JPEG or HTTP upload| API["FastAPI and Pydantic"]
    API -->|Decode or sample| CV["OpenCV and BuildVision YOLOv8s"]
    CV -->|Boxes and class scores| Rules["Session tracks and safety rules"]
    Rules -->|Annotated preview| UI
    Rules -->|Incident and JPEG| Store["Repository"]
    Store --> Local["SQLite and local images"]
    Store --> Cloud["Optional PostgreSQL and Supabase Storage"]
    Store -->|Event summary| Feed["Event WebSocket"]
    Feed --> UI
    UI -->|Review and query| Views["Timeline, reports and assistant facts"]
    Views --> Store
```

The two storage branches are alternatives. Demo mode always selects the local branch. The diagram groups FastAPI handlers by purpose. They run in one process.

| Component | Plain language | Engineering detail |
| --- | --- | --- |
| Browser | The operator chooses what to monitor and checks the evidence. | Next.js App Router, React, TypeScript, Tailwind, Radix UI and Recharts. The monitor lives in the shared shell so a session survives navigation. |
| API and transport | The server limits incoming work and reports progress. | FastAPI and Pydantic validate requests. /ws/monitor exchanges frames and results. /ws/events sends summaries. POST /api/video/analyze reserves a job and GET /api/video/{id} reports its state. One video job and four total active sessions per API worker are limits, with no throughput promise. |
| Model | The detector recognizes people and both positive and explicit negative PPE classes. | Constructelligence BuildVision Hazards v0.3, YOLOv8s. The rehearsal uses the pinned ONNX export with OpenCV DNN on CPU. The normal PyTorch path can supplement people only with YOLOv8n if no qualifying person remains. |
| Tracking | A number follows a box through nearby frames. | One-to-one matching uses measured and predicted overlap. A worker can survive five missed samples. Misses clear PPE streaks. The guided reel resets motion and rule history at known scene cuts. |
| Equipment | A weak view stays uncertain. | Helmet centers must fall between −6% and 32% of worker height and vest centers between 18% and 73%, with width and helmet height checks. Conflicting labels or multiple owners invalidate attribution. Default positive threshold 0.50, explicit negative 0.65. Three consistent negative samples trigger an item alert. Three positives rearm it. Both items need three positives for compliant status. |
| Restricted areas | The supervisor defines where a worker should trigger a review. | A normalized polygon contains the chosen bottom-center or center anchor, including boundaries. First observation inside counts. A confirmed exit rearms the episode. An initial inside observation alone establishes no crossing direction. |
| Equipment proximity | The system highlights apparent closeness in the picture. | Compute the shortest rectangle gap divided by the frame diagonal. Default 2.5%. Three consecutive in-range samples for a worker and machine pair trigger review. The lower detection score accompanies the event. No physical distance follows from that score. |
| Evidence | The operator can reproduce the reason for each flag. | A timestamp belongs to the sampled frame. Video offsets use source time. The indexed session query returns 60 alerts per UI page. Simultaneous entries share a marker on that page. Focus uses the decoded image dimensions. |
| Storage and access | A trusted operator can run locally without credentials. | SQLite and JPEGs are the default. Optional Supabase Auth binds the configured operator to PostgreSQL row policies and private Storage. Hosted services still need staging tests. Reset rotates the demo directory and preserves prior evidence. |
| Reporting | The officer can trace an answer back to records. | Charts use UTC analysis dates. Dismissed incidents stay searchable but drop out of incident analytics. PPE compliance divides compliant observations by assessed observations. Eight local question presets query stored facts. Optional OpenAI classification sends the typed question and returns a validated intent. The backend calculates the answer. |

## One frame to explain at the whiteboard

At 00:09 in the documented sample, W9 has helmet and vest detections, yet the bottom-center anchor lies inside Training area. W5 also lies inside while its gear labels are uncertain. The two workers receive independent zone alerts. One frame can therefore support a spatial finding and still leave equipment compliance unresolved.

See the [source walkthrough](../ARCHITECTURE.md), [API contracts](../API.md), [model policy](../MODEL.md) and [storage configuration](../CLOUD.md).
