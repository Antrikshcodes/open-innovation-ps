# Live demonstration in 2 minutes 40 seconds

Use the [local demo](http://127.0.0.1:3100) after the [setup and media checks](demo-checklist.md). Start in a fresh rehearsal with a verified reel. The input and starting boundary are controlled. SiteGuard runs the actual detector. Numerical results can vary. Never promise a particular class or count.

| Time and feature | Click | Look for | Say aloud | What this establishes |
| --- | --- | --- | --- | --- |
| 0:00–0:12 Overview | Open **Overview** | Local demo or Demo, zero incidents and an unassessed compliance value | “This is an empty local rehearsal. Every alert we’re about to review will come from this run.” | A clean starting point |
| 0:12–0:25 Inputs | **Try synthetic reel** | Live monitoring with Webcam, Video upload and Synthetic reel | “For repeatability I’m using eight synthetic stills, each repeated for three seconds. You can also select a file or a webcam.” | Controlled input, genuine processing |
| 0:25–0:45 Inference | **Run sample analysis** once | Progress, annotated preview and then Complete. Processing may finish quickly | “The laptop samples the reel and starts fresh tracks at each scene cut. W numbers last only within this session.” | On-device analysis |
| 0:45–1:03 PPE | Read **Session summary** and **Worker detections** | Attributed helmets and vests, uncertainty, counts across repeated observations | “The model needs explicit evidence of missing gear three times in a row. An unclear vest stays uncertain.” | A missing detection alone leaves gear status uncertain |
| 1:03–1:25 Spatial rule | **Open risk timeline**, then a marker labelled × if available | Multiple alerts at one offset. In the saved example, 00:09 shows three in Training area | “The highlighted worker’s bottom-center point is inside our boundary. That can trigger review even with equipment visible.” | Independent spatial and PPE rules |
| 1:25–1:43 Evidence | Toggle **Focus W…**, then **Next alert**. Click **Full size** and return to the tab if useful | The highlight moves between workers. Full size opens the stored annotated JPEG | “Here’s exactly who this alert refers to within the frame. The original evidence stays available.” | Traceability and context |
| 1:43–2:04 Response | **Review alert**, enter “Checked the anchor against the training boundary” in **Review notes**, then **Mark reviewed**. Choose **Open** | Confirmation and one fewer open alert after refresh | “I’ve checked the evidence. Closing a case requires a separate resolution.” | Review and resolution are different actions |
| 2:04–2:24 Analytics | Open **Analytics**, choose 30 days in **Analysis period**. If time allows, choose **Reports**, **Daily safety**, **Export PDF** | Time buckets, category counts and the report preview | “These counts come from recorded events. Equipment compliance only includes observations we could assess.” | Operational reporting with a defined denominator |
| 2:24–2:40 Local query | **Safety assistant**, **Summarize today’s incidents**, select a cited source | A local answer and a link to a relevant incident, if present for the UTC day | “A safety officer can get a shift summary and still check the evidence behind it.” | A human can question the result |

## Honest branches

**If a PPE alert appears**, choose **Incidents**, filter type to **Helmet not detected** or **Vest not detected**, and inspect the trigger, confidence and evidence. Call it a possible violation. Use **Dismiss** if inappropriate. Substitute this for the assistant segment.

**If no PPE alert appears**, say “We found no confirmed PPE violation in this run. The alerts you see are about the training boundary.” Use that second sentence only when the actual results agree. The [tracker test](../../backend/tests/test_system.py) exercises explicit negative streaks with controlled inputs, which you can describe separately.

**If using another source**, select **Webcam**, choose **Video input** and press **Start monitoring**. Grant permission and use **Stop monitoring** before leaving. For an approved file choose **Video upload**, choose the matching **Zone profile**, **Choose a video**, then **Analyze video**. These paths use their own profiles. A training boundary cannot be assumed for them.

## Recovery without inventing results

| Failure | Immediate move | What to say |
| --- | --- | --- |
| Camera permission denied | Stop the camera attempt and use the prepared reel. Check browser and macOS Camera settings later | “Camera access is off. I’ll run the same decision logic on a prepared recording.” |
| Internet unavailable | Keep the prepared build, local model and reel running. Use local assistant presets. If assets are missing, use the saved deck | “This run uses local inference.” Say this only when running the app |
| Model loading delay | Check **Settings**, **Load and verify model**. Explain the rule on slide 5 while waiting | “I’m checking the installed checkpoint before processing.” |
| Backend crash | Ctrl+C in the server terminal, restart with `bash scripts/start.sh --demo`, reload and check the new empty workspace | “The server restarted. This is a fresh rehearsal.” |
| Video delay or lost tab | Let the active job finish. Return to **Live monitoring** and use **Open analysis** if available. After completion use **Risk timeline** | “We process samples in a queue. Here is a saved frame from an earlier run while we wait.” |
| Empty results | Read the source, counts, enabled zones and sampling settings. Use the saved deck and label it as a prior example | “This run produced no reviewable event. An empty queue cannot certify a safe scene.” |

Between groups choose **Overview**, **Reset demo**, **Start fresh**. The previous local files remain on disk. Stop active monitoring before resetting.
