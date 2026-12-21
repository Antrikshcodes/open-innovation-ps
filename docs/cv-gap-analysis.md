# Why the training reel produced zone alerts only

## Finding

On the eight-scene synthetic regression fixture, **neither negative class reached the decoder floor even once**. Across all 48 samples and all 8,400 proposals per sample, the highest model score was 0.175406 for no-hardhat and 0.056082 for no-safety vest. The application first needs 0.35 for a proposal, then 0.65 for an explicit negative cue. Zero negative candidates entered suppression, association or persistence. Changing the tracker cannot recover those proposals.

Reproduce from the repository root after setup. The [fixture terms](DEMO.md) apply. Use the synthetic reel for software regression only.

```bash
cd backend
.venv/bin/python sample_clip.py
SITEGUARD_SAMPLE_FPS=2 .venv/bin/python trace_ppe.py data/samples/synthetic-ppe-test.avi
```

The probe intercepts the original ONNX tensor before class selection. It runs continuous tracking for diagnosis and writes no observations. The guided training job additionally cuts tracks at three-second scene boundaries. This distinction cannot affect raw scores. With default settings the probe returned the following values.

| Class | Peak before filtering | Boxes after class selection and NMS | Accepted PPE cues |
| --- | ---: | ---: | ---: |
| Person | 0.851021 | 102 | — |
| Hardhat | 0.696721 | 72 | 48 |
| No-hardhat | 0.175406 | 0 | 0 |
| Safety vest | 0.815828 | 90 | 54 |
| No-safety vest | 0.056082 | 0 | 0 |

96 observations reached tracking. Both positive streaks qualified 24 times, 72 remained uncertain, and zero PPE incidents were eligible. Repeated stills do not measure motion stability or site performance.

## Checks against competing explanations

| Stage | Evidence and disposition |
| --- | --- |
| Checkpoint and labels | Inspected the digest-pinned export's embedded metadata and 18 output channels. Four box channels precede 14 scores. The real labeled test returned true positives on both negative channels. |
| Input | Tests inspect RGB order, 1/255 normalization, 114 padding and integer letterboxing. The same path recovers positive and negative items on independent images. |
| Postprocessing | Per-class suppression retains opposite classes. A small integer scaling discrepancy was fixed and tested in both orientations. Decoding occurs after the measured scores. |
| Association | Unassigned positive boxes account for part of the uncertainty. No negative proposal was available on this fixture. On real images some correctly localized negatives do get withheld. |
| Incident rules | A visible tracked worker's anchor can immediately satisfy a zone polygon. PPE requires consecutive, explicit, unambiguous cues. The historical [00:09 example](../README.md) therefore has separate zone records. |
| Generalization | The reel gives no usable negative signal. There is insufficient evidence to isolate rendering style, pose, training coverage or the actual prevalence of bare heads as a causal factor. |

## Priorities and disposition

1. Preserve evidence integrity. Keep the confidence floors, distinguish current cues from episode decisions, record the three scores and prevent transfer of pending evidence at crossings.
2. Fix geometry and visibility. Expose source coordinates, reject ambiguous ownership and withhold cropped or tiny negative cues.
3. Measure the remaining blind spots. Benchmark raw boxes and retained cues separately on RF100. Rehearse uploads on licensed motion clips. Weak negative recall and lack of scene context remain the principal limitations.
4. Before a field trial, collect authorized site-specific sequences with worker-linked labels, visible-body flags, lighting and policy areas. Freeze a new evaluation split before tuning.
