# What we can say on stage

Read **Test** as the scope of verification. A controlled fixture proves behavior on specified inputs. A rehearsal shows a result under one set of conditions. Neither establishes deployment performance. **Use** applies to the original claim.

| Candidate claim | Code support | Test evidence | Benchmark data | Use | Say this |
| --- | --- | --- | --- | --- | --- |
| Real-time AI monitoring | Monitor socket | Virtual camera and local JPEG loop | No live latency distribution | Qualify | We sample a live camera and return annotated frames as the detector finishes. |
| Every frame at camera speed | No | One request in flight | None | No | The default target is two samples per second. We can miss short events. |
| Instant inference | No guarantee | Detector preflight and video job | Single clip only | No | We measure processing separately from the live round trip. |
| Accurate PPE detection | Positive and negative classes | Real positive detections, controlled negatives | No held-out site benchmark | No | We flag sustained evidence and show ambiguous equipment as uncertain. |
| Missing box means missing helmet | Rule rejects this | Ambiguous and conflicting fixtures | None | No | A helmet alert requires three consecutive explicit negative samples on one track. |
| 65% accurate | Negative threshold only | Threshold policy tests | None | No | 0.65 is the default minimum negative class score. |
| 100% compliance | Assessed observations only | Known-sample denominator test | No workforce estimate | No | Report the assessed and uncertain counts together. |
| Tracks workers | Session box tracker | Motion and loss tests | No identity metrics | Qualify | Temporary IDs can change during occlusion. We do not identify a person by face. |
| Counts unique workers | No cross-session identity | Observation counts tested | None | No | Worker observations can repeat across frames. |
| Proves trespass | Anchor-in-polygon rule | Zone and boundary tests | No ground truth of authorization | No | The chosen point was inside the configured zone when sampled. |
| Detects dangerous proximity | Projected box-gap heuristic | Controlled pair tests | No physical validation | Qualify | Three close samples in the image trigger a potential proximity alert. |
| Measures metres or predicts collisions | No | Two-dimensional gap tests only | None | No | The camera view cannot determine depth here. |
| Detects all machinery | Specific classes only | Class mapping and fixture tests | None | No | The supported equipment classes include excavators, wheel loaders and dump trucks. |
| Eliminates duplicates | Episode rules | Continuous detections and recovery tests | No site duplicate rate | No | The rule suppresses repeats on a continuing track. A new track can generate another alert. |
| Eleven violations on a real site | Guided route | Eleven zone alerts in the Mac rehearsal | Synthetic stills only | No | The training polygon produced eleven review flags on that synthetic run. |
| Human review and evidence | Timeline, JPEGs and review history | Browser review and resolution | Workflow test only | Yes | A reviewer can inspect the frame, add notes and record a disposition. |
| Safety risk prioritization | Severity and Open counts | Filter and timeline tests | No risk calibration | Qualify | Operators can filter by severity and see high-severity open alerts. |
| Risk heatmap or predictive insights | Absent | None | None | No | We show incident trends and counts by source or zone. |
| AI explains every decision | Rule descriptions and preset answers | Local answers and mocked classifier | No reasoning evaluation | No | The displayed trigger comes from the rule. The optional language model routes typed questions. |
| All data stays on the laptop | Local rehearsal only | Isolation and local mode checks | No independent security audit | Qualify | The prepared demo uses local inference and storage. Cloud options change the data flow. |
| Reset deletes data | No | Rotation preserves directories | None | No | Reset opens a fresh workspace. Prior evidence remains on disk. |
| Anonymous or privacy compliant | No face matching, images persist | Input redaction and origin checks | No compliance assessment | No | Images may identify workers. A pilot needs access and retention controls. |
| Works with any CCTV | Files and browser cameras only | Upload and virtual camera tests | No recorder compatibility study | No | Use an approved compatible export. Direct RTSP ingestion is future work. |
| Runs on any edge device | Limited tested runtimes | Mac CPU and Linux CPU | No hardware comparison | No | The prototype runs locally on the tested workstation. |
| Enterprise-ready or multi-site | Single API worker and operator | Disposable PostgreSQL isolation | No scale or availability benchmark | No | This is a local prototype with an optional single-operator cloud integration. |
| Prevents accidents or reduces injuries | Review tool | No outcome study | None | No | Prevention is our aim. The software surfaces possible hazards for a human decision. |
| Saves hours or reduces costs | Review shortcuts | Workflow tests | No time or cost comparison | No | In a pilot we would compare review time and false-alert burden against manual review. |
| Proprietary model trained by our team | Pretrained weights | Digest and runtime checks | No team training run | No | We built the association, rules, evidence and review workflow around a pretrained detector. |
| Commercially cleared | No | No licence review | None | No | Check the model and dependency licences. Use the sample only for permitted noncommercial purposes. |

## Numbers to keep separate

The [Mac rehearsal](../PHASE-4.md) used a 24-second reel with eight distinct synthetic stills. It produced 48 sampled frames, 96 worker observations, 24 compliant observations, 72 uncertain observations and zero PPE violations. All 11 alerts came from the training polygon. The same checkpoint produced different attributed vest counts on the two runtime paths. Keep results attached to their engine.

For field evaluation, split labelled footage by site and day, keep test locations out of threshold tuning and match alerts to annotated episodes by worker, category and time window. Report event precision and recall, uncertain share, duplicate alerts and false alerts per camera-hour by condition. Time capture to displayed response at median and 95th percentile, with device, resolution, concurrent streams and cold starts reported separately. Compare paired review time and missed events with an unaided review of equivalent clips.

[Code map](feature-matrix.md) and [decision rules](architecture-explanation.md)
