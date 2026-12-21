# Work-site video evaluation

## Scope and provenance

We hand-labeled visible clothing on one worker in each of three recordings. These are development checks on short, correlated sequences. They cannot estimate population accuracy, site policy violations, or false alarms per hour. The annotation pass used unmarked previews. The original shovel clip had already been evaluated at aggregate level, and the traces informed crop policy. Use new sites for independent validation.

- **Shoveling** — Akum20, [Men at work in building site](https://commons.wikimedia.org/wiki/File:Men_at_work_in_building_site.webm), [CC0](https://creativecommons.org/publicdomain/zero/1.0/). The source is unchanged.
- **Ladder, saw, brickwork and mixing** — Chengfeng Wu, [SARD, A Comprehensive Dataset for Construction Site Activity Recognition, v1](https://doi.org/10.5281/zenodo.19926448), 2026, Zenodo, record metadata [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We used unmodified CoreSet members locally. The video selection and PPE annotations are ours. The SARD activity labels do not supply PPE ground truth. Check individual footage rights and worker privacy before any public screening. No footage is distributed here.

| Alias | Original CoreSet member | 2 Hz samples | Purpose |
| --- | --- | ---: | --- |
| ladder | Climb ladders/119_new.mp4 | 13 | Two nearby workers and a camera cut |
| saw | Saw/0_17154.mp4 | 35 | Visible torso, hood obscuring head |
| bricks | Laying bricks/104689_111412.mp4 | 14 | Partial worker |
| mix | Mix concrete/1027096_1063536.mp4 | 73 | Limbs and equipment, limited visibility |

The [downloader](../backend/evaluation/sard.py) uses bounded HTTPS byte ranges and verifies four member digests. These are fixed offsets into v1 only. A server without range support or a changed archive can cause failure. Rerun after a transient timeout. Already verified clips are reused. Keep media outside version control.

## Labels and scoring

See [the sample-level rectangles and classes](../backend/evaluation/trajectories.py). At two samples per second, match a single visible reference worker by maximum person IoU ≥ 0.50. The shovel worker has frame-specific boxes. The ladder and saw subjects have approximate stationary reference regions during the selected window. Count each unambiguous visible item once per labeled sample. Unknown head or torso labels are excluded. A missed person and an uncertain decision both stay in the denominator. The scorer records matched track IDs and the actual trigger offsets separately. Human labels describe visible clothing and do not imply any breach of rules.

| Worker and label | Labeled | Standard correct | Recheck correct | Recheck errors or abstentions |
| --- | ---: | ---: | ---: | --- |
| Shovel, bare head | 10 | 0 | 0 | Two incorrect helmet cues, seven uncertain, one missed person |
| Shovel, no vest | 6 | 1 | 1 | Five uncertain |
| Right of ladder, helmet | 7 | 0 | 7 | All seven matched W2 |
| Right of ladder, vest | 7 | 0 | 0 | Seven uncertain |
| Saw, no vest | 35 | 0 | 0 | 35 uncertain. The hood made helmet status unscorable. |

The 65 item labels span 53 worker samples. The extra helmet detections on the ladder clip are useful. **Neither mode recovered a sustained missing-PPE event on the labeled workers.** In particular, the saw worker was tracked on all 35 samples, yet no vest absence qualified. This remains a detection and attribution gap even with stable tracking. Two incorrect helmet cues on the shovel worker also warrant review.

The complete four SARD clips produced 73 worker observations, all uncertain in both modes. Recheck found nine helmet cues on the ladder clip across both workers. The four clips generated no PPE incidents. The original [three-video regression](cv-evaluation.md) retained its incident counts including both out-of-context interview alerts. Across seven clips, 548 samples were processed per profile. Only the three reference trajectories have PPE annotations.

## Repeat locally

Run [setup](model-setup.md), then from the repository root use

```bash
cd backend
export SITEGUARD_ENGINE=opencv SITEGUARD_SAMPLE_FPS=2
.venv/bin/python evaluation/media.py --videos --download
.venv/bin/python -m evaluation.sard --download
.venv/bin/python evaluate.py --trajectories
.venv/bin/python evaluate.py --trajectories --recheck
.venv/bin/python evaluate.py --sard
.venv/bin/python evaluate.py --sard --recheck
.venv/bin/python evaluate.py --videos
.venv/bin/python evaluate.py --videos --recheck
```

For an isolated walkthrough, submit the same authorized video under both analysis settings in separate runs. Compare the worker observations and open a real incident only if one was recorded. A persistent track with uncertain PPE is a useful example of a limitation. Do not present the interview as a construction violation.

Next collect diverse approved camera angles and explicit no-gear sequences, double-annotate occlusion and visible gear, separate by site, and compare a fine-tuned checkpoint on a new held-out video set. Keep the current clips for regressions.
