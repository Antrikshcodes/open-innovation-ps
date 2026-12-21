# SiteGuard AI · Three-minute demo

## Before the audience arrives

Use the native Mac setup from the [README](../README.md). Run the following in the repository root after setup.

```bash
bash scripts/rehearse.sh --synthetic
bash scripts/start.sh --demo
```

The first command needs internet. It prepares the test reel, runs the real detector against it and builds the console. The second starts a new local workspace with OpenCV CPU inference and local assistant queries. It works offline after preparation. In another terminal run `bash scripts/check.sh`. Open [the console](http://127.0.0.1:3000) and verify the **Local demo** label before sharing the screen. Use the default API URL and default sample settings.

**Media choice.** The optional reel uses eight synthetic validation stills by [Simuletic](https://github.com/Simuletic/cctv-ppe-compliance-detection-dataset/tree/c196a62478bf9789d2e71fe47dff42133b4a6010) under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). The script resizes them, adds credit and repeats each for three seconds. Keep the attribution and companion text file. Use only for permitted noncommercial evaluation. Check event conditions before presenting. These are different scenes, so a boundary across the reel demonstrates software behavior only. The source is synthetic and the detector outputs are real.

For a real walkthrough, use `bash scripts/rehearse.sh "/absolute/path/to/approved.mp4"`. Obtain permission from the site and visible participants, or choose footage licensed for the venue and intended use. Stage a walk across a marked line in a safe training area with normal protective equipment. Use separated workers, a static camera and clear head and torso views. Never create a hazard for a demo. Prefer a short H.264 MP4. The test AVI can be analyzed even when a browser cannot preview it in the zone editor.

**Set the boundary first.** Open Settings and load the model. In Restricted zones choose Uploaded video. Name the zone **Training area**, select bottom center and use the grid. In “Enter coordinates by keyboard” enter the following percentages, using Add point after each pair. Save the zone and return to Overview. With real footage, draw an appropriate boundary on the matching reference frame instead.

| X | Y |
| --- | --- |
| 20 | 30 |
| 85 | 30 |
| 85 | 95 |
| 20 | 95 |

## The pitch

| Time | Show | Suggested narration |
| --- | --- | --- |
| 0:00–0:15 | Overview | “A supervisor can’t watch every camera at once. SiteGuard turns visible risks into an evidence queue. A dash means we don’t have enough information yet.” |
| 0:15–0:35 | Live monitoring → Video upload | “This labelled test reel uses synthetic stills. SiteGuard analyzes the pixels locally.” Choose `backend/data/samples/synthetic-ppe-test.avi`, keep Uploaded video and press Analyze video. |
| 0:35–0:55 | Session summary | “Here are the helmet and vest observations across the whole clip. Unclear matches stay uncertain. Missing a detection alone never triggers a PPE alert.” |
| 0:55–1:10 | Flagged count → Review incidents | “This alert is a detected worker inside our training boundary.” Point to the actual incident type. Never describe a zone event as missing equipment. |
| 1:10–1:35 | Incident details | “The frame, worker box, time offset and confidence let me check the alert.” Inspect evidence, enter a review note and mark reviewed. Dismiss an incorrect finding. |
| 1:35–1:55 | Restricted zones | “This polygon uses the bottom center of the worker box. First observation inside counts as an entry.” Explain that a projected machine gap cannot give a physical distance. |
| 1:55–2:20 | Analytics and Reports | “These totals come from this run. Compliance counts assessed observations, including repeats.” Show the uncertain count and preview a daily report. |
| 2:20–2:45 | Safety assistant | Choose **Summarize today’s incidents**. “This answer uses the stored records. Here’s the underlying evidence.” Follow one reference. |
| 2:45–3:00 | Overview | “SiteGuard helps a supervisor decide which frame to inspect and record what happened next. See the Risk. Prevent the Incident.” |

## Reset and recovery

- Stop both processes with Ctrl+C. Run `bash scripts/start.sh --demo` again and refresh the browser. Each launch creates a fresh directory in `backend/data/demos`. Previous runs and the ordinary workspace remain intact. Repeat zone setup. Use a new tab or refresh to clear the previous in-memory preview.
- If disconnected during upload, return to Live monitoring and choose Open analysis while it is active. After completion use Incidents and filter by session. If a webcam disconnects, deliberately restart it or switch to the prepared reel.
- If there are no alerts, inspect worker observations and the saved zone profile. Explain the actual result and use a previously rehearsed run only if explicitly identified. Never seed records or lower thresholds to promise a result.
- For an optional webcam segment, use a consenting adult in a safe area. Select Webcam, scan, select an input, allow access, start and stop. Upload remains the primary three-minute path.
