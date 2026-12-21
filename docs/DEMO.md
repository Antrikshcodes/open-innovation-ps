# SiteGuard walkthrough

Allow five minutes after setup. Use a short, consented training video and a camera in a safe area. Avoid staging a hazard. Keep the browser on the same localhost origin throughout the demo.

## Before showing the dashboard

1. Run `bash scripts/start.sh` from the repository after [setup](../README.md). Confirm the dashboard and API both start. Keep the terminal open.
2. Choose **Settings → Load and verify model**. Expect the backend to show Online and the detector to show ready. On a Mac, auto chooses MPS when available. Try CPU if an operation is unsupported.
3. Check that the video file is within the configured limit. Wide shots with tiny workers make association difficult. Prefer a steady camera, separated people and an unobstructed view of the head and torso.
4. If you need a clean demo workspace, use a genuinely new data directory, for example `SITEGUARD_DATA=backend/data/demo-session bash scripts/start.sh`. Stop the first server first. Existing reports in the original directory stay intact.

## Three-minute presentation

| When | Action | What to explain |
| --- | --- | --- |
| 0:00 | Open Overview | New workspaces have no observations. The dash means compliance is unknown. |
| 0:20 | Go to Cameras, scan and register a webcam | Camera permission is requested locally. A saved profile has a location and a live or idle status. |
| 0:45 | Start monitoring and move to Overview | Counts reflect the current session. The stop control follows you across pages. Stop before playing the recording. |
| 1:15 | Upload footage and wait for several samples | Point out person boxes, confidence and individual PPE decisions. An uncertain result contributes no compliance vote. |
| 2:00 | Open Incidents and filter by source | Inspect the annotated sample and clip offset. If an alert is present, mark it reviewed or dismiss an incorrect detection. |
| 2:40 | Compare dashboard and analytics | Explain why a sustained episode yields a single report per item, while compliance reflects worker samples. |

## Phase 2 walkthrough

1. In **Restricted zones**, choose Uploaded video, open the same clip locally and scrub to a representative frame. Click corners around the area being monitored, give it a name and set severity. Choose bottom center for the worker reference. Save. Edit a vertex and check that changes survive a reload.
2. In **Live monitoring → Video upload**, select Uploaded video and analyze the same file. Select an appropriate gap threshold before starting. A tracked worker whose reference point is inside the enabled zone produces a review event. A truck near a worker in the image can produce a separate potential proximity event. The model has no forklift or crane class.
3. In **Incidents**, filter by zone or session. Open an incident, follow related worker records, acknowledge it, add a note and resolve it with a short description. Use only genuine review decisions.
4. In **Analytics**, switch between day and week buckets. Open **Reports**, choose a day, week or specific camera or zone, and download both formats. Explain that evidence links require access to the same workstation.
5. In **Safety assistant**, choose the daily summary and open an incident reference. The preset path needs no provider key. If an LLM key is configured, ask a supported free-text question about the last week.

## When results look unexpected

- **No alert** can mean an item is visible, the model cannot tell, or the negative evidence did not persist. Examine worker states and confidence. Do not insert synthetic records to fill an empty dashboard.
- **Repeated alerts** can indicate a track was lost and reacquired. Compare offsets and worker boxes, and dismiss duplicates.
- **Small or fast-moving people** may remain uncertain. Try clearer footage and measure results against independent labels before changing thresholds.
- **Recording will not decode** indicates a container or codec issue. Export H.264 MP4 and check the size limit. Very short clips may contain fewer than three samples.
- **Stopped tab** can indicate a camera permission change or browser suspension. Reopen the monitor, select the camera and restart. Closing the browser releases camera access. An accepted video job can continue on the backend.

## After the demo

Stop the stream, stop the services with Ctrl+C, and follow the site's retention policy for saved JPEGs and the database. Keep all private footage and the data directory out of version control. Record failure cases separately, with permission, for the next round of evaluation.
