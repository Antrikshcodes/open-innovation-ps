# CV evaluation · fixed operating point

This page measures standard full-frame inference. See the [recheck comparison](ppe-comparison.md) for results on both splits and [work-site video evaluation](worksite-video-evaluation.md) for the expanded motion tests.

## Reproduce

After [model setup](model-setup.md), run from the repository root. Use the default confidence values and curl with HTTPS. The two download commands are opt-in. Each subsequent run verifies the pinned SHA-256 values before decoding. Files stay under ignored backend/data/cv. The motion run uses temporary SQLite and evidence directories, independent of the application.

```bash
cd backend
export SITEGUARD_ENGINE=opencv SITEGUARD_SAMPLE_FPS=2
export SITEGUARD_PERSON_CONF=0.50 SITEGUARD_PPE_CONF=0.50 SITEGUARD_NEGATIVE_CONF=0.65 SITEGUARD_MACHINE_CONF=0.50
.venv/bin/python evaluation/media.py --download
.venv/bin/python evaluate.py
.venv/bin/python evaluation/media.py --videos --download
.venv/bin/python evaluate.py --videos
```

## Labeled stills

[Roboflow 100 construction-safety-gsnvb v1](https://universe.roboflow.com/roboflow-100/construction-safety-gsnvb/dataset/1), [LibreYOLO mirror](https://huggingface.co/datasets/LibreYOLO/construction-safety-gsnvb/tree/5a26ef51fa718295cb0c7fec1015056dd28f8798) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). All 90 **test** images with 623 YOLO boxes, unmodified labels. No training, validation images or threshold tuning. Upstream model training overlap is unknown. The test split cannot establish independent generalization to a particular site.

BuildVision Hazards v0.3 ONNX, revision 536995acc2a157197b6adf90c60ccc4c55ce528e, OpenCV 5.1.0 DNN CPU, macOS 27.3 arm64. Exact chip and RAM were not independently available to the process. The first prediction is included, model loading, disk reads, matching and rendering excluded. Across 90 calls the final run averaged **49.47 ms**, median **49.43 ms**. No camera throughput or GPU claim follows from these measurements.

After the [standard decoder and thresholds](ppe-detection-method.md), predictions compete in descending confidence order for the best unmatched same-class label at IoU ≥ 0.50 per image. Substitutions in the remaining pairs at the same IoU threshold count as both a false positive and a false negative. No true-negative count is defined for open background. Precision is TP/(TP+FP), recall TP/(TP+FN), and F1 is their harmonic mean. Undefined ratios are null.

| Class | TP | FP | FN | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Person | 200 | 27 | 14 | .8811 | .9346 | .9070 |
| Helmet | 163 | 25 | 32 | .8670 | .8359 | .8512 |
| No helmet | 7 | 1 | 17 | .8750 | .2917 | .4375 |
| Vest | 101 | 17 | 28 | .8559 | .7829 | .8178 |
| No vest | 26 | 4 | 35 | .8667 | .4262 | .5714 |

### Confusion matrix

Rows are labels. Columns are predictions. Background covers unmatched detections or labels.

| Actual / predicted | Helmet | No helmet | No vest | Person | Vest | Background |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Helmet | 163 | 0 | 0 | 0 | 0 | 32 |
| No helmet | 1 | 7 | 0 | 0 | 0 | 16 |
| No vest | 0 | 0 | 26 | 3 | 1 | 31 |
| Person | 1 | 0 | 0 | 200 | 0 | 13 |
| Vest | 0 | 0 | 1 | 0 | 101 | 27 |
| Background | 23 | 1 | 3 | 24 | 16 | — |

### Cost of attribution

Re-score only boxes retained by a new tracker for each still. This second pass counts correct localizations after attribution. RF100 supplies no explicit ownership links or consecutive samples, so it cannot verify who wore each item, stable IDs or episode accuracy.

| Class | Matched before → after | FP after | Recall after |
| --- | ---: | ---: | ---: |
| Person | 200 → 200 | 27 | .9346 |
| Helmet | 163 → 145 | 21 | .7436 |
| No helmet | 7 → 4 | 0 | .1667 |
| Vest | 101 → 85 | 12 | .6589 |
| No vest | 26 → 23 | 3 | .3770 |

The strongest result is person localization. Negative recall is weak even before temporal confirmation. Four matched no-helmet cues after attribution are too few to claim reliability. Absence of alerts cannot establish compliance.

## Video checks

The original public uploads below were inspected for licensing and used locally. Preserve attribution and review reuse terms before any presentation. No video, extracted image or weights are distributed in this repository.

| File and source | Terms | Samples | Tracks | Worker observations | PPE alerts | Pipeline time |
| --- | --- | ---: | ---: | --- | ---: | ---: |
| clip0 · [Men at work in building site](https://commons.wikimedia.org/wiki/File:Men_at_work_in_building_site.webm), Akum20 | [CC0](https://creativecommons.org/publicdomain/zero/1.0/) | 11 | 4 | 18 uncertain | 0 | 0.72 s |
| clip1 · [Construction Workers and Musculoskeletal Disorders](https://commons.wikimedia.org/wiki/File:Construction_Workers_and_Musculoskeletal_Disorders.webm), CDC/NIOSH | US federal public domain designation on Commons | 352 | 1 | 218 uncertain, 84 violation | 2 | 19.57 s |
| clip2 · [Workers on the roof](https://commons.wikimedia.org/wiki/File:Workers_on_the_roof.webm), Eric Harrison | [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) | 50 | 0 | 0 | 0 | 3.23 s |

Full recordings, target 2 Hz, new pipeline per clip, no zones. Times include video decoding, sampled inference, overlays, evidence and local persistence. These are behavior checks without ground-truth track or incident annotations.

- The portrait construction scene produced two accepted helmet cues and one no-vest cue. There was insufficient continuity for an assessment.
- The interview is an intentional context check. It produced no-hardhat at 23.023 s and no-vest at 45.512 s on W1. **Both are inappropriate as site alerts.** The interview has no established PPE requirement. Repeated negative observations produced one record per item. A human must verify applicability.
- The distant rooftop workers did not yield qualifying person tracks. An empty queue here indicates insufficient coverage.

Neither construction clip demonstrated a confirmed PPE violation or sustained compliance. A future test should include consented, labeled sequences from the intended camera positions, low light, clothing variations, occlusion and multiple moving workers. Measure missed episodes, identity switches, time to alert, uncertainty and false alerts per camera-hour on held-out sites.
