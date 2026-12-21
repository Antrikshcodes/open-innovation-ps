# From a frame to a PPE review

## Coordinate contract

The pipeline records the decoded input dimensions, then limits the analysis image to 1280 pixels on its longest side. OpenCV uses RGB, float32, scale 1/255 and a centered 640 × 640 letterbox padded with 114. For each proposal, select the highest of 14 class scores, require 0.35 and apply per-class NMS at IoU 0.70. Suppressing each class independently preserves contradictory evidence. Undo the integer padding and the actual raster scale on each axis, clip to the image, drop empty boxes and retain the 100 highest scoring supported detections.

Every rectangle uses left, top, right, bottom in pixels. Use `width`, `height` with detection `box`, worker, gear or machine `bbox` and the returned JPEG. Stored incident boxes stay in evidence coordinates. The frontend scales the worker spotlight with the same centered aspect ratio. For the original input, use `source_width`, `source_height` and each object's `source_bbox`. The conversion scales the rounded preview edges independently, so expect pixel quantization. For a webcam the source is the JPEG sent by the browser, capped at 960 pixels on the long side.

## Optional second pass

For uploads only, [experimental rechecking](ppe-comparison.md) adds eligible equipment proposals before track formation. The crop never supplies people or machines. It is evaluated with the same detector, thresholds and worker assignment. The track advances once for the entire sampled frame.

## Track formation

1. Filter people at 0.50 by default. Keep the stronger of almost identical person boxes at IoU ≥ 0.97.
2. Greedily assign one observation per track and one track per observation. Score the better of 0.95 × last IoU and predicted IoU, discounted by 6% per missed sample. Velocity uses 70% measured displacement per sample and 30% previous velocity. Extrapolation stops at three steps. Minimum score is 0.35.
3. Competing assignments within 0.05 of the best eligible match interrupt pending evidence. A missed sample also clears consecutive evidence. Keep a track through five missed samples, expire on the sixth. Session-local IDs increase across known training cuts. A new session starts its own numbering.

An ID refers to a short trajectory. Crossings, moving cameras, edits in uploaded recordings and long occlusions can switch or split IDs. There is no re-identification across sessions.

## Evidence gates

A PPE box needs at least 60% of its own area inside the worker, horizontal center inside and width at most 110% of worker width. Its center height relative to the worker must be −6% to 32% for a helmet or 18% to 73% for a vest. Helmet height must be at most 43% of worker height. Another worker covering at least 60% of that item vetoes attribution. Opposing cues on a single body region also veto attribution.

A negative box touching the outer one-pixel margin or measuring under eight pixels on either side is withheld. A worker clipped at the top also loses negative helmet evidence. These are conservative visibility checks. There is no learned occlusion class. An occlusion within the frame or poor lighting can still fool the model. Missing, conflicting, shared or weak evidence returns an uncertainty reason and null confidence.

| Latest evidence | Consequence |
| --- | --- |
| Positive class ≥ 0.50 | Start or continue a positive streak for that gear |
| Explicit negative class ≥ 0.65 | Start or continue a negative streak |
| No accepted cue | Interrupt the streak immediately |
| Both items positive for three samples | PPE compliant |
| Either item negative for three samples | PPE violation, subject to human review |
| Anything else | Unable to determine |

The monitor shows provisional negative cues with a sample count and marks them with a question mark on the frame. Per-item confidence is the model score on this sample. It is not a calibrated probability of a safety violation.

## Incidents and sampling

Trigger once per session, track and item. Helmet alerts are High and vest alerts Medium. Save the third sample's raw confidence, worker rectangle, capture timestamp, optional video offset, source, session, worker ID, annotated JPEG and a three-score explanation. Each item rearms after three consecutive positives. Unknown samples leave an existing alert suppressed. This evidence-based cooldown has no fixed timer. Duplicate frames can still contribute to the initial streak. Restarting or losing a track can create another episode.

The upload sampler advances by frame index and nominal frame rate, targeting two samples per second. Variable-rate timestamps are approximate. One upload runs at a time. The browser waits for each response before sending another JPEG. A zone or projected machinery alert is independent of PPE. Inspect the actual frame and the applicable site policy before acknowledging, dismissing or resolving any event.
