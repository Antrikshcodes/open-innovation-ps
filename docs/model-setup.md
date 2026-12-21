# Installation and capability audit

## Apple Silicon

Use Git, curl, Node 22 or 24 and uv. Setup creates a Python 3.12 environment, preserves an existing .env, installs dependencies and verifies the weights. From the repository root run

```bash
bash scripts/setup.sh
(cd frontend && npm run build)
bash scripts/start.sh --demo
```

Open [the isolated console](http://127.0.0.1:3100/monitor?mode=upload). Use an authorized recording. The local demo selects OpenCV DNN on CPU and starts fresh. Check the services from another terminal.

```bash
curl -fsS -X POST http://127.0.0.1:8100/api/model/load
curl -fsS http://127.0.0.1:8100/health
```

Expect ready, BuildVision v0.3, opencv and cpu after loading. For persistent use, stop with Ctrl+C and run `SITEGUARD_ENGINE=opencv bash scripts/start.sh`. The UI moves to port 3000 and the API to 8000.

## Checkpoint

[Constructelligence BuildVision Hazards v0.3](https://huggingface.co/constructelligence/construction-site-safety-hazards/tree/536995acc2a157197b6adf90c60ccc4c55ce528e) is a construction-specific YOLOv8s. The publisher lists AGPL-3.0. Review the publisher and Ultralytics terms before distribution. The [checksum table](MODEL.md) pins exact digests. Rerun `(cd backend && .venv/bin/python download_model.py)` if an asset fails validation. Keep the .pt primary even for OpenCV. Local sizes are about 22 MiB PyTorch, 43 MiB ONNX and 6.2 MiB COCO companion.

The table uses the exported ONNX names metadata and 1 × 18 × 8400 output shape. Eight channels are exposed as application detections. RF100 counts are matched boxes over available labels at IoU ≥ 0.5. No class has field certification.

| Class and export ID | Supported by model? | Detection tested? | Reliable evidence? |
| --- | --- | --- | --- |
| Person 0 | Yes | RF100 | 200/214 matched |
| Helmet / hardhat 1 | Yes | RF100 | 163/195 matched |
| No-hardhat 2 | Yes | RF100 and interview | 7/24 matched, weak recall |
| Safety vest 3 | Yes | RF100 | 101/129 matched |
| No-safety vest 4 | Yes | RF100 and interview | 26/61 matched, weak recall |
| Excavator 8, wheel loader 9, dump truck 10 | Yes | Event logic, incidental outputs for 8 and 9 | No labeled machinery benchmark. Do not infer distance from these detections. |
| No-mask 5, gloves 6, safety shoes 7, goggles 11, no-goggles 12, no-gloves 13 | Yes | Metadata only, suppressed by the application | No application evidence or rules |

## Resource limits

OpenCV reads the fixed 640-square ONNX graph directly without an ONNX Runtime provider. In normal auto mode a macOS subprocess checks PyTorch import. If available, the PyTorch implementation can select MPS and retry on CPU after a runtime error. Its optional COCO pass supplies only people when BuildVision finds no qualifying person. The CPU results cannot predict MPS performance.

One detector and inference lock serve the process. Start with one backend worker, one video job and the default two samples per second. Monitor memory and latency before increasing load. ONNX postprocessing rejects low-score anchors before copying candidate rows. Detector timing excludes camera transfer and annotation.
