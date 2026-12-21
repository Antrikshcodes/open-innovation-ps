# What the evidence can establish

Use this page when answering questions about a result. The [model card](MODEL.md) covers the pinned weights and defaults. The [claims audit](pitch/claims-and-evidence.md) covers business, safety and deployment claims.

| What appears on screen | Interpretation and limit |
| --- | --- |
| Person or equipment percentage | A model class score on one image. The UI rounds for readability. Both detection runtimes use the unrounded score for decisions. A displayed percentage is insufficient to reconstruct a threshold comparison |
| Helmet or vest uncertain | The detector may have missed an item. Occlusion, weak scores, overlapping workers or conflicting positive and negative boxes can also prevent assignment |
| PPE violation | By default the same track needs an explicit negative at or above 0.65 for the same item in three consecutive samples. Absence of a positive alone cannot trigger the rule. A reviewer still needs to check the image |
| Worker number | A track inside this session. Overlap and motion matching can switch IDs or lose people. There is no face identification or cross-camera identity matching |
| Restricted zone entry | The chosen point was observed inside or on the polygon. The first observation can already be inside. It cannot establish crossing direction, intent or authorization. Reconfigure a zone after moving its camera |
| Potential proximity | A sustained distance between rectangles in the two-dimensional image. Perspective and depth can make distant objects appear close. The detector supports excavator, wheel loader and dump truck classes. Class support does not establish field reliability |
| Worker samples and charts | Each assessed observation counts, including repeats. The compliance denominator excludes uncertain observations. Incident analytics exclude dismissed records and use UTC analysis dates. Overview lifetime totals retain dismissed history |
| Flagged moments | The monitor links to the first page of up to 60 alerts. The full timeline supports pagination. A group can span pages. Marker spacing reflects order. The printed offset derives from video frame index and reported FPS, so variable-rate clips may drift |
| Synthetic reel | Eight unrelated, repeated stills with a training rectangle. The demo runs genuine inference. It cannot test natural motion, long occlusions, field false alerts or accident reduction |
| Assistant | The local presets summarize records. Optional remote classification can choose the wrong question. Check the time window and referenced incidents before relying on a summary |

## Operational limits

- Local mode trusts a single operator. Cloud mode supports one configured owner. Hosted Supabase, live language classification and a physical webcam require separate checks. No live RTSP ingest or direct CCTV connection is available. Use approved exports.
- One API process accepts one analysis job and up to four active sessions. Prediction is serialized. Two samples per second is the default target. Brief events can fall between samples. No continuous annotated video or guaranteed live latency is available.
- Cancelling during transfer waits for a job ID so the browser can target the right request. A lost response can leave a job running. Open **Live monitoring** and choose **Open analysis** if present. A stopped process cannot resume interrupted jobs.
- Reset preserves prior demo directories. Annotations, notes, reports and photographs can identify people. See the [security review](security-review.md).
- No independent field benchmark, commercial clearance, cost reduction or injury reduction is established. A pilot should compare review time, false alerts and missed events using independently labelled, approved footage.
