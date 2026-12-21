# Detector and decision policy

The default is [BuildVision Hazards v0.3](https://huggingface.co/constructelligence/construction-site-safety-hazards/tree/536995acc2a157197b6adf90c60ccc4c55ce528e), a construction-specific YOLOv8s from Constructelligence. The author lists AGPL-3.0. Review [Ultralytics licensing](https://www.ultralytics.com/license) and the model terms before deployment or distribution. Models remain outside Git.

## Install and inspect

From the repository root run `(cd backend && .venv/bin/python download_model.py)`. The installer verifies SHA-256 before each replacement. New defaults use `backend/weights/buildvision-v03.pt` and a sibling ONNX file. Legacy `backend/weights/best.pt` settings redirect to the new basename so the old checkpoint remains intact. Run setup again when upgrading. The default model changed after the previous detector missed vests and workers in the construction test reel. These checks support software compatibility. No site-specific accuracy has been established.

| File | SHA-256 |
| --- | --- |
| [PyTorch](https://huggingface.co/constructelligence/construction-site-safety-hazards/blob/536995acc2a157197b6adf90c60ccc4c55ce528e/buildvision-hazards-v0.3.pt) | `ab31a6b2ddcd21a081d6393a11e8062a058c218c333be11481fc0678a9c67e2e` |
| [ONNX](https://huggingface.co/constructelligence/construction-site-safety-hazards/blob/536995acc2a157197b6adf90c60ccc4c55ce528e/buildvision-hazards-v0.3.onnx) | `55f4dd2f53158eac4ff093d938b9fbda80c99454a03672145bbc36f539988249` |
| [Ultralytics COCO YOLOv8n](https://github.com/ultralytics/assets/releases/download/v8.3.0/yolov8n.pt) | `f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36` |

Keep only trusted weights. A digest checks file identity. It cannot establish safe deserialization. The installer downloads both formats because the runtime checks the primary weight file before switching engines.

## Runtime selection

- `SITEGUARD_ENGINE=auto` selects PyTorch. A macOS subprocess first checks that torch imports safely. If that fails, the API loads the verified ONNX export through OpenCV DNN on CPU. Use `torch` to require PyTorch or `opencv` for reproducible CPU runs. Demo mode explicitly selects OpenCV.
- In PyTorch mode, `SITEGUARD_DEVICE=auto` selects MPS when available, with a CPU retry on runtime failure. Use `cpu` for explicit CPU. When the PPE detector finds no qualifying person in a frame, an installed COCO model can supply person boxes only. It never assigns PPE. ONNX uses the construction detector alone. The two backends can differ because of preprocessing, suppression and the person fallback.
- The ONNX implementation follows the pinned [class and tensor layout](https://huggingface.co/constructelligence/construction-site-safety-hazards/blob/536995acc2a157197b6adf90c60ccc4c55ce528e/config.json). It letterboxes in RGB at 640 pixels, filters per class, undoes padding and clips to the returned preview.
- Check `/health` for the engine and thresholds. Test actual inference with `backend/.venv/bin/python backend/preflight.py /path/to/clip.mp4`. The default examines up to 60 sampled frames. Temporary observations are discarded. A run without an input uses the installed bus image only to exercise the runtime.
- Override `SITEGUARD_PERSON_CONF`, `SITEGUARD_PPE_CONF` or `SITEGUARD_MACHINE_CONF` between 0.35 and 1. Default 0.50. `SITEGUARD_NEGATIVE_CONF` accepts 0.65 through 1. Restart after changes.

## Supported classes

| Model IDs | Application labels |
| --- | --- |
| 0 | Person |
| 1, 2 | Hardhat and explicit no-hardhat |
| 3, 4 | Safety vest and explicit no-safety vest |
| 8, 9, 10 | Excavator, wheel loader and dump truck |

Other model classes are ignored. No general truck, forklift or crane detection is claimed. The zone and proximity rules are described in [architecture](ARCHITECTURE.md).

## Decision policy

See the [full decision method](ppe-detection-method.md) and [fixed-threshold evaluation](cv-evaluation.md).

1. Load once per API process and serialize inference. Use a 0.35 raw floor and at most 100 boxes per predictor. The following thresholds are defaults.
2. Keep people scoring at least 0.50. Match workers within one session using a greedy one-to-one assignment and a motion-adjusted IoU score of at least 0.35. Forget after six missed samples. This uses no face recognition or biometric identity.
3. Attribute a PPE box only if its center belongs to exactly one plausible worker region. Relative to worker height, head centers must be between −6% and 32% and torso centers between 18% and 73%. Limit head box height to 43% and gear width to 110% of worker width. Require 60% item coverage and withhold clipped or tiny negative cues. Ambiguous ownership, conflicts, missing boxes and low confidence yield **Uncertain detection**.
4. Require positive evidence of at least 0.50 or an explicit negative detection of at least 0.65. For that track, three consecutive negative samples of the same item create a review alert. One helmet alert is High and one vest alert is Medium. These are triage defaults. The confidence is the triggering class score on sample three. Both backends compare raw scores before presentation rounding. For example, a raw 0.64999 falls below 0.65 even if the UI displays 65%. Nonfinite model outputs and scores above one are discarded.
5. Suppress repeats until that item is positive for three consecutive samples or the track expires. Unknown samples break the streak but keep the alert suppressed. A worker is assessed compliant only after three consecutive positives for both items. Other samples without a sustained negative are uncertain.

## Limitations and field validation

These thresholds are initial engineering choices. Occlusion, lighting, motion, unusual PPE colors, small heads and overlapping workers can cause errors. Track switches, long gaps or reconnects can split one episode. Short events can fall between samples. No site-specific accuracy has been established.

Before operational use, label representative clips with worker consent and independently measure missed episodes, false alarms per camera-hour, uncertainty rate and time to alert. Test crowded and backlit scenes separately. Review evidence manually and maintain normal site safety procedures.
