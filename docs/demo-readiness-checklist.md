# Judge desk checklist

## Prepare before travelling

- [ ] Use the presenter’s laptop with Git, Node 22 or 24 and uv. Connect power and check space for the model, clips and evidence. Close any previous development server. Work from the repository root.
- [ ] On a fresh checkout, run `bash scripts/setup.sh` once. While online, run `bash scripts/rehearse.sh --synthetic`. Repeat rehearsal after code or model changes. It checks the reel and builds the production console.
- [ ] Confirm the [Simuletic noncommercial media terms and attribution](pitch/presentation-design-guide.md) suit the event. Use approved alternate footage if necessary. Keep the presentation, speaker notes and any permitted backup recording locally.
- [ ] Use a projector-friendly browser zoom, silence notifications, close personal windows and rehearse without internet. No API credentials or physical camera are required for the guided run.

## One command on the day

```bash
bash scripts/start.sh --pitch
```

- [ ] Wait for **Clean demo and verified reel**. The launcher checks both ports and services, verifies local storage and the empty rehearsal, checks the sample digest and loads the OpenCV CPU detector. An unsuccessful check stops the services started by this launcher.
- [ ] Open [127.0.0.1:3100](http://127.0.0.1:3100). Confirm the demo indicator, zero incidents and unassessed PPE. Keep ports 3000 and 8000 out of the presentation.
- [ ] Click **Try synthetic reel**, then **Run sample analysis**. Describe the input as eight repeated synthetic stills. The laptop computes the detections. Say what you actually see.
- [ ] At completion use **Worker detections** to focus a worker. Clear focus to restore the full frame. A question mark means uncertainty. A missing positive box alone cannot trigger a PPE incident.
- [ ] Under **Review by video time**, select a time with multiple alerts if present. In the saved rehearsal at nine seconds, three tracked workers triggered the training zone. Use **Next alert** to compare them. The projected red point establishes the zone rule.
- [ ] Choose **Review alert**, enter a note, **Mark reviewed** and check **Open**. Show Analytics and a daily export. If time permits, use the assistant’s local summary and open a reference.
- [ ] Between groups stop monitoring and wait for analysis to finish. Use **Overview**, **Reset demo**, **Start fresh**. Repeat `bash scripts/check.sh --pitch` in another terminal if needed. Use Ctrl+C after the last round. Reset preserves earlier files.

## Troubleshooting and backup

| Symptom | Action |
| --- | --- |
| Port unavailable | Stop the earlier launcher in its own terminal. Leave unknown services alone. Retry once both ports are free |
| Missing model, build or sample | Return to online preparation. If already on stage, show the [saved slide evidence](pitch/SiteGuard-AI.pptx) and explicitly identify it as a prior rehearsal |
| Camera denied, missing or busy | Select **Use synthetic reel** or **Use a recording**. Check browser and macOS camera permissions later. A physical test requires consent |
| Internet fails | Continue with the prepared local build and preset questions. Keep cloud services disabled |
| Video rejected or too slow | Check the extension, container, readable frame rate, disk space and size. Use a short H.264 MP4. Wait for the server to confirm cancellation. For an interrupted tab choose **Open analysis** when available |
| Service restarts | Stop the launcher and restart with the command above. Reload Overview and verify the new session. Prior files remain on disk |
| No alerts | Show actual observations, selected profile and active boundaries. Do not change thresholds to force a result. Distinguish an empty queue from a safety assessment |

For an approved backup file, prepare it online with `bash scripts/rehearse.sh "/absolute/path/to/approved.mp4"` and start with `bash scripts/start.sh --demo`. This route skips the guided reel requirement. Use **Restricted zones** to draw a boundary on the approved reference frame, then **Video upload** with the matching profile. Choose a scene that is safe to film. Keep everyone properly equipped.

[Timed walkthrough](pitch/live-demo-script.md) · [Setup](../README.md) · [What the results mean](known-limitations.md)
