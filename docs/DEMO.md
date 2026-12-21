# SiteGuard AI · Three-minute demo

For the judging round, use the [stage checklist](demo-readiness-checklist.md), [timed slide pitch](pitch/3-minute-pitch.md) and [shorter live walkthrough](pitch/live-demo-script.md). The three-minute tour below also works on its own.

## Before the audience arrives

Use the native Mac setup from the [README](../README.md). Run the following in the repository root after setup.

```bash
bash scripts/rehearse.sh --synthetic
bash scripts/start.sh --pitch
```

The first command needs internet. It prepares the test reel, runs the real detector against it and builds the console. The second starts a new local workspace with OpenCV CPU inference and local assistant queries. It works offline after preparation. The pitch launcher checks both services, verifies the clean demo and loads the detector automatically. Repeat `bash scripts/check.sh --pitch` in another terminal after reset if desired. For an approved upload or a rehearsal already in progress, use `bash scripts/check.sh --demo` to check connectivity. Open [the console](http://127.0.0.1:3100) and verify the **Local demo** label before sharing the screen. Use the default sampling thresholds. The rehearsal API listens on 8100. The normal workspace uses ports 3000 and 8000.

**Media choice.** The optional reel uses eight synthetic validation stills by [Simuletic](https://github.com/Simuletic/cctv-ppe-compliance-detection-dataset/tree/c196a62478bf9789d2e71fe47dff42133b4a6010) under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). The script resizes them, adds credit and repeats each for three seconds. Keep the attribution and companion text file. Use only for permitted noncommercial evaluation. Check event conditions before presenting. These are different scenes, so a boundary across the reel demonstrates software behavior only. The source is synthetic and the detector outputs are real.

For a real walkthrough, use `bash scripts/rehearse.sh "/absolute/path/to/approved.mp4"`. Start an approved upload with `bash scripts/start.sh --demo` so the optional synthetic reel is unnecessary. Obtain permission from the site and visible participants, or choose footage licensed for the venue and intended use. Stage a walk across a marked line in a safe training area with normal protective equipment. Use separated workers, a static camera and clear head and torso views. Never create a hazard for a demo. Prefer a short H.264 MP4. The test AVI can be analyzed even when a browser cannot preview it in the zone editor.

**Choose the correct profile.** The guided synthetic run creates a Training area in the Synthetic reel profile if that profile has no zones. Its rectangle spans 20–85% horizontally and 30–95% vertically. It checks the bottom center of each worker box. Inspect or edit it in Restricted zones. For an approved clip, draw a boundary on the actual reference frame using Uploaded video and choose the same profile during upload. Ordinary uploads use their own tracking history.

## Optional demonstration of a second view

Open **Video upload** in an isolated run. Use an authorized recording of two separated workers with visible gear. Start with **Standard**. After it completes, keep the same recording and zone profile, select **Recheck upper body** and analyze again. Compare session summaries. A rechecked cue in the worker panel reads **Upper-body crop**. The latest frame can lack a worker seen earlier. Open incidents only if there are actual events. Replaying a recording adds another session to the aggregate counts, so reset the isolated demo before the main presentation.

In a [local ladder evaluation](worksite-video-evaluation.md) the second pass found nine helmet observations across 13 sampled frames, including seven on a labeled worker. The vest stayed uncertain. The same worker can contribute multiple observations. Do not promise this outcome for a new clip.

## Three minutes with the judges

| Time | Show | Suggested narration |
| --- | --- | --- |
| 0:00–0:15 | Overview | “A supervisor can miss a brief entry while watching several cameras. SiteGuard gives them a queue of specific frames to check.” Point to the empty counters. |
| 0:15–0:40 | Try synthetic reel → Run sample analysis | “These are eight labelled synthetic stills. The laptop is running detection now. We reset track history between scenes.” |
| 0:40–1:00 | Worker detections and Session summary | “W is a temporary track. A question mark means there isn’t enough evidence. Missing a detection alone cannot create a PPE violation.” Show the actual counts. |
| 1:00–1:30 | Open risk timeline | “Each marker is a flagged moment. Here are the exact frames and the trigger.” Pick a moment marked × if present. Step between alerts and toggle **Focus W…** to distinguish workers. Open the original evidence. |
| 1:30–1:55 | Review alert | For a zone event show the anchor dot. “The worker was observed inside the polygon. We can’t infer the direction of travel.” Add a note, mark reviewed and choose **Open**. A review does not establish resolution. |
| 1:55–2:20 | Analytics → Reports | “These totals come from this run. PPE compliance uses assessed observations, including repeats.” Show the uncertain count and export a daily PDF or CSV. |
| 2:20–2:45 | Safety assistant | Choose **Summarize today’s incidents**. “This local answer uses stored records.” Follow one reference. |
| 2:45–3:00 | Overview | “SiteGuard helps a supervisor find a frame, check why it was flagged and document a response. See the Risk. Prevent the Incident.” |

The timeline shows sampled evidence. Marker spacing follows sequence, so use the printed offsets for elapsed time. A zone entry is independent of PPE. A projected machine gap cannot establish physical distance. Never claim injury prevention rates, site accuracy or a particular alert count from this reel.

## Reset and recovery

- Stop any camera and let analysis and exports finish. Choose **Overview → Reset demo → Start fresh**. Connected demo tabs reload. Check that the incident count returns to zero. The detector stays loaded. Previous run directories remain under `backend/data/demos`. Manage their retention separately.
- If a tab was disconnected, refresh it. To recover after an API restart, stop both services with Ctrl+C, run `bash scripts/start.sh --demo` again and reload. If preparation was incomplete, repeat `bash scripts/rehearse.sh --synthetic` online before starting.
- If disconnected during upload, return to Live monitoring and choose Open analysis while it is active. After completion use Incidents and filter by session. If a webcam disconnects, deliberately restart it or switch to the prepared reel.
- If there are no alerts, inspect worker observations and the saved zone profile. Explain the actual result and use a previously rehearsed run only if explicitly identified. Never seed records or lower thresholds to promise a result.
- For an optional webcam segment, use a consenting adult in a safe area. Select Webcam, scan, select an input, allow access, start and stop. Upload remains the primary three-minute path.
