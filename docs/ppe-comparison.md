# Detector comparison and experimental upload recheck

**Decision.** Keep BuildVision v0.3 as the standard model. All three reviewed alternatives retained fewer correct missing-vest cues on the validation split. A second view of unresolved areas modestly improves recall at a cost in false positives and CPU time. It is available on request for recordings. We neither trained a new checkpoint nor changed the confidence floors.

## Model selection

The [RF100 source, license, thresholds and scoring rules](cv-evaluation.md) apply. The 119 validation images have no identical image digests in the 90-image test manifest. Upstream training overlap and related scenes remain possible. We used the validation set for comparison. The original test baseline had already been seen in the previous audit. We froze the crop policy before rescoring those 90 images. This is a regression comparison, without an independent blind evaluation.

The table counts correctly localized boxes and false positives **after** worker attribution, shown as TP / FP. There are 11 no-helmet and 90 no-vest ground-truth boxes in validation. A hit requires same class and IoU ≥ 0.50 with one-to-one matching. The gear boxes have no annotated worker links. Retention after assignment is measurable, ownership accuracy is unknown.

| Validation profile | No helmet | No vest | Person | Helmet | Vest |
| --- | ---: | ---: | ---: | ---: | ---: |
| BuildVision standard | 1 / 0 | 45 / 1 | 227 / 14 | 176 / 7 | 97 / 1 |
| YOLOv8s-P2 gear + BuildVision people | 1 / 0 | 0 / 0 | 227 / 14 | 93 / 7 | 5 / 0 |
| YOLO11s | 0 / 0 | 6 / 0 | 52 / 4 | 26 / 4 | 12 / 1 |
| YOLOv8n | 1 / 0 | 31 / 15 | 199 / 62 | 145 / 13 | 63 / 8 |
| BuildVision with recheck | 2 / 0 | 47 / 3 | 227 / 14 | 178 / 8 | 100 / 1 |

These are operating points in SiteGuard's pipeline. Each export used RGB, square 640 inference, the same confidence thresholds, class-specific NMS and tracker. P2 lacks a person channel, so a separate BuildVision pass supplies person boxes. None of the alternate exports becomes a live dependency.

### Reviewed sources

Use only the exact best.onnx at these revisions for the optional comparison. Review upstream terms before use. The file digests, anchor counts and normalized IDs are pinned in [compare_ppe.py](../backend/compare_ppe.py).

| Profile | Source | Publisher label and caveats |
| --- | --- | --- |
| p2 | [badmuriss/ppe-detection-yolov8s](https://huggingface.co/badmuriss/ppe-detection-yolov8s/tree/920de8168c737d64fa3324e2c0d55fb25355433f) | AGPL-3.0, explicit head and no_vest. The publisher cautions about no_vest coverage. |
| yolo11s | [nduka1999/nd_ppe_yolo11s](https://huggingface.co/nduka1999/nd_ppe_yolo11s/tree/90f3e8915ef403dbbc77bb6ba713916321e2970f) | Model card says MIT. ONNX metadata lists AGPL-3.0. Resolve these terms before redistribution. |
| nano | [mancalazure/construction-ppe-safety](https://huggingface.co/mancalazure/construction-ppe-safety/tree/70cc801710f246765f70ada7248d9560ec749bb2) | Card lists CC BY 4.0. Use the conventional export, never the DeepStream variant. |

## What the recheck changes

Select **Video upload → PPE analysis → Recheck upper body** before analysis. An unresolved item can receive one extra view from the same model. At most the two highest-scoring eligible people are considered per sample. The crop spans at least the body width and 75% of the larger body dimension, centered 27% down from the top. Predictions within two pixels of a crop edge are discarded. Crop coordinates are translated back into preview space before the normal assignment and visibility checks.

The second pass cannot supply people, machines or a new time step. A conflicting original cue vetoes the new candidate. A local opposite overlapping at IoU ≥ 0.20 also vetoes it. Additional positive cues require a person smaller than 45% of the long frame dimension. A larger subject produced extra false helmet evidence during development. The trigger still needs three successive sampled frames. A crop and the full frame are correlated observations of one instant.

## Test comparison

The 90-image test split has 24 no-helmet and 61 no-vest boxes. Results below use the same attribution and scoring as validation.

| Item | Standard TP / FP | Recheck TP / FP | Recall change | F1 change |
| --- | ---: | ---: | ---: | ---: |
| No helmet | 4 / 0 | 5 / 0 | 16.67% → 20.83% | .2857 → .3448 |
| No vest | 23 / 3 | 24 / 4 | 37.70% → 39.34% | .5287 → .5393 |
| Helmet | 145 / 21 | 148 / 21 | 74.36% → 75.90% | .8033 → .8132 |
| Vest | 85 / 12 | 87 / 12 | 65.89% → 67.44% | .7522 → .7632 |
| Person | 200 / 27 | 200 / 27 | 93.46% unchanged | .9070 unchanged |

**Tradeoff.** One extra true positive for each missing item and one extra false missing-vest cue. Missing-vest precision fell from 88.46% to 85.71%. Five matched no-helmet boxes provide very limited evidence. These differences do not establish statistical significance. Mean prediction time increased from 47.0 to 81.3 ms per test image on the same macOS arm64 OpenCV 5.1.0 CPU path. Model loading, I/O and rendering are excluded. The PyTorch path has no corresponding benchmark.

## Reproduce

After [setup](model-setup.md), use default thresholds and run from the repository root.

```bash
cd backend
export SITEGUARD_ENGINE=opencv SITEGUARD_SAMPLE_FPS=2
.venv/bin/python evaluation/media.py --validation --download
.venv/bin/python evaluation/media.py --download
.venv/bin/python evaluate.py --validation
.venv/bin/python evaluate.py --validation --recheck
.venv/bin/python evaluate.py
.venv/bin/python evaluate.py --recheck
```

To repeat an alternate profile, obtain its listed export separately, then run `.venv/bin/python compare_ppe.py p2 /absolute/path/to/best.onnx` from backend with the same environment. Substitute the profile name and matching file. The CLI rejects unknown digests and scores validation only.
