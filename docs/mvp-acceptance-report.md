# MVP acceptance · CodeBuild 2.0

**Decision** — Suitable for a supervised demonstration of evidence review. Unattended compliance enforcement remains outside the validated scope. A person without an alert may have been missed. Review [measured recall and context errors](cv-evaluation.md) before presenting.

## Experimental PPE recheck

[Revision 2b3d3b4](https://github.com/Antrikshcodes/open-innovation-ps/commit/2b3d3b4) passed [CI with the new upload selector](https://github.com/Antrikshcodes/open-innovation-ps/actions/runs/50876725487). Local and CI runs each passed 125 backend tests with one database skip and 12 frontend tests. The separate CI PostgreSQL test passed. The production build, formatting, lint, TypeScript and Chromium workflow passed. The manual hosted Mac job was skipped.

The local HTTP rehearsal submitted the same 13-sample ladder recording in standard, recheck and standard mode. Helmet observations were 0, 9 and 0 respectively. Each run reported 16 uncertain worker observations, no compliance decisions and no incidents. The demo reset succeeded. This verifies that rechecking is scoped to the upload.

The [model comparison](ppe-comparison.md) records small recall gains and an extra false missing-vest cue. The [worker-level video check](worksite-video-evaluation.md) found no sustained missing-PPE alert on the labeled subjects. Keep the second pass optional and require manual review.

## Standard profile release checks

Baseline software revision [c925c41](https://github.com/Antrikshcodes/open-innovation-ps/commit/c925c41) passed [GitHub Actions](https://github.com/Antrikshcodes/open-innovation-ps/actions/runs/50872548733). The optional hosted Mac job is manual. Local tests ran on macOS arm64. The local HTTP rehearsal used the production Next.js build, isolated demo, OpenCV CPU, no cloud credentials and three unmodified public WebM uploads. The final decoder allocation change was checked by repeating the image and motion evaluations. Counts and confusion matrix were unchanged.

| Requirement | Verified outcome |
| --- | --- |
| 1–3. Start API, UI and model | Verified local health, model readiness and HTTP 200 on overview, monitor, incidents and analytics. |
| 4–5. Upload and process | All three jobs completed. Sample counts were 11, 352 and 50. Tests cover rejection, cancellation and cleanup. |
| 6. Overlay geometry | Letterbox, original-frame, preview, label collision and edge tests passed. Browser focus and evidence paths passed. Individual boxes can still miss or mislocalize targets. |
| 7. Real PPE channels | [Model audit](model-setup.md) and labeled test confirm positives and explicit negatives for both items. |
| 8–9. Trigger and suppress | Interview negative control triggered one helmet and one vest record across 84 violation samples. Three actual scores and W1 persisted for each. Corresponding JPEGs were readable. These were context errors outside a work site. |
| 10. History | Checked session timeline, pending count decrement after review, resolution and status readback. Verified the old record became inaccessible after demo reset. |
| 11. Persisted analytics | Two records, one per type. Inspected dashboard, analytics and local assistant results. Downloaded CSV and PDF. Reset returned total to zero. |
| 12. Camera failures | Browser tests exercise permission denial, missing device, recovery and releasing a virtual stream. No physical camera test. |
| 13. Empty results | Rooftop clip yielded zero tracked workers. Browser regression covers empty uploads with valid video frames. |
| 14. Tests | Local pytest 112 passed, one PostgreSQL skip. CI passed the separate PostgreSQL test. Frontend 11 passed. Formatting, lint, TypeScript, production build and Chromium workflow passed. |
| 15. Documentation | [Diagnosis](cv-gap-analysis.md), [decision method](ppe-detection-method.md), [setup](model-setup.md) and [benchmark](cv-evaluation.md) describe the measured configuration. |

## Scenario matrix

| Scenario | Expected behavior | Evidence or gap |
| --- | --- | --- |
| Helmet and vest visible | Both positive for three samples before compliance | Temporal unit tests and labeled boxes. Still need labeled motion. |
| No helmet | Require explicit, unique, sustained no-hardhat | 7/24 detector matches. Interview exercised alert path. |
| No vest | Require explicit, unique, sustained no-vest | 26/61 detector matches. Interview exercised alert path. |
| Head occluded | Withhold when evidence is absent, cropped or shared | Unit tests. Internal occlusion can still be misclassified. |
| Low light | Weak or absent cues remain uncertain | Threshold tests only. No labeled low-light footage. |
| Partial worker | Reject clipped negative cues | Crop tests and portrait stress case. No visibility ground truth. |
| Multiple workers | Keep tracks separate and withhold shared gear | Reordering, duplicates, crossing and ambiguity tests. Identity switches remain possible. |
| Worker leaves | Expire on sixth miss without reusing the ID | Expiration and recovery tests. |
| Duplicate frames | One alert per continuous item episode | Repeated-input tests. Three identical observations can still confirm an initial event. |
| No detections | Empty result, no invented compliance | Empty frame regression and distant worker case. |

## Demonstrate responsibly

Start the isolated console. Open **Live monitoring → Video upload** and select a permitted work-site recording. Check observation counts and focus a visible track. Explain the sample count, model score and uncertainty reason. Use the timeline only if events exist. To demonstrate a deliberate failure case, run the public interview separately, explain why its two alerts are inapplicable and dismiss them. Reset the demo afterward. Reset isolates old runs but retains prior files on disk.

Before a field pilot, obtain site and worker approvals, define where PPE rules apply, label track-linked video and hold out complete sites. Measure missed episodes, low-light performance, duplicate alerts, review time and false alerts per camera-hour. Test physical camera permissions and long sessions on the target laptop. Hosted Supabase, external LLM calls and MPS throughput were outside this acceptance run.
