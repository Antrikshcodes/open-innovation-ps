# PPE detection and review

SiteGuard uses [baskarmother/yolov8-ppe-construction](https://huggingface.co/baskarmother/yolov8-ppe-construction), a YOLOv8n checkpoint trained on the construction-safety-object-detection dataset described by its author. It supports explicit negative classes, which are essential for this use case.

## Installation and provenance

From the backend directory, install requirements and run `python download_model.py`. The installer downloads [best.pt at revision 3213ed51](https://huggingface.co/baskarmother/yolov8-ppe-construction/tree/3213ed51de90cbc76e577e6944e84f7c74343526). It checks the [file digest](https://huggingface.co/baskarmother/yolov8-ppe-construction/blob/main/best.pt) before replacing the local checkpoint. The server repeats the check before loading PyTorch weights. Only use trusted checkpoints. A matching digest confirms file identity, and cannot guarantee safe deserialization or accurate predictions.

```text
SHA-256  8714b4b2bbde95b3a07dcdbe873995e34742b5ce628464a4da232721d4691ffe
```

The model card lists MIT. Ultralytics publishes its own [AGPL-3.0 and Enterprise options](https://www.ultralytics.com/license). Check obligations for code, training data and weights before redistribution or commercial use. This repository does not grant a commercial license to third-party components. The checkpoint is downloaded separately.

## Class handling

| Model class | Pipeline use |
| --- | --- |
| 9 person | Worker track |
| 4 hardhat | Helmet detected |
| 6 no-hardhat | Helmet not detected |
| 12 safety vest | Vest detected |
| 8 no-safety vest | Vest not detected |
| 2 excavators | Excavator |
| 13 dump truck | Dump truck |
| 15 truck | Truck |
| 16 wheel loader | Wheel loader |

The remaining classes are barricade, dumpster, gloves, mask, no-mask, safety net, safety shoes and mini-van. The model has no forklift or crane label. Machine observations score at least 0.50. See [visual proximity and tracking](ARCHITECTURE.md) for episode rules. SiteGuard normalizes names instead of relying on numeric order and rejects a checkpoint without all five required classes.

## Decision policy

1. Load one Ultralytics detector per API process on demand. Use 640 px inference, confidence floor 0.35, and a maximum of 100 predictions. Serialize model calls. Auto selects Apple MPS if available and retries on CPU after a runtime failure.
2. Keep people scoring at least 0.50. Match workers within one session by greedy one-to-one motion-predicted intersection over union of at least 0.35. Forget after six missed samples. This uses no face recognition or biometric identity.
3. Attribute a PPE box only if its center belongs to exactly one plausible worker region. Relative to worker height, head centers must be between −6% and 32% and torso centers between 18% and 73%. Limit head box height to 43% and gear width to 110% of worker width. Ambiguous ownership, conflicts, missing boxes and low confidence yield **Uncertain detection**.
4. Require positive evidence of at least 0.50 or an explicit negative detection of at least 0.65. For that track, three consecutive negative samples of the same item create a review alert. One helmet alert is High and one vest alert is Medium. These are triage defaults. The confidence is the triggering class score on sample three.
5. Suppress repeats until that item is positive for three consecutive samples or the track expires. Unknown samples break the streak but keep the alert suppressed. A worker is assessed compliant only after three consecutive positives for both items. Other samples without a sustained negative are uncertain.

## Limitations and field validation

These thresholds are initial engineering choices. Occlusion, lighting, motion, unusual PPE colors, small heads and overlapping workers can cause errors. Track switches, long gaps or reconnects can split one episode. Short events can fall between samples. No site-specific accuracy has been established.

Before operational use, label representative clips with worker consent and independently measure missed episodes, false alarms per camera-hour, uncertainty rate and time to alert. Test crowded and backlit scenes separately. Review evidence manually and maintain normal site safety procedures.
