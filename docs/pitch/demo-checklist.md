# CodeBuild rehearsal checklist

Use the [pitch](3-minute-pitch.md) for a three-minute slot. A separate [live demonstration](live-demo-script.md) takes about 2:40. Allow six minutes for both with the window switch. Keep [SiteGuard-AI.pptx](SiteGuard-AI.pptx) available offline.

## Prepare once with internet

- [ ] Use a trusted Mac with Git, Node.js 22 or 24 and uv. Run commands from the project root. Check [installation instructions](../../README.md) and free ports 3100 and 8100.
- [ ] Check permission to use and record the [credited synthetic imagery](presentation-design-guide.md). For a different clip, obtain consent and follow [approved video preparation](../DEMO.md). Never stage a hazardous situation.
- [ ] For a fresh checkout run these commands. Skip installation on a prepared machine and rebuild when code or dependencies change.

```bash
git clone https://github.com/Antrikshcodes/open-innovation-ps.git
cd open-innovation-ps
bash scripts/setup.sh
bash scripts/rehearse.sh --synthetic
```

The rehearsal command prepares the eight stills, tests the detector and builds the frontend. Keep the sample, attribution and checksum together under `backend/data/samples`. The demo uses local storage, OpenCV CPU inference and the local assistant. No cloud keys are needed.

## On stage

- [ ] Connect power, silence notifications, close private windows and enable presenter view. Check text and the red points on slide 4 from the back of the room.
- [ ] Use the [one-command stage launch](../demo-readiness-checklist.md). Keep the terminal running.

```bash
bash scripts/start.sh --pitch
```

- [ ] Wait for **Clean demo and verified reel**. Startup runs the check automatically. To repeat it after reset, use another terminal in the same project root.

```bash
bash scripts/check.sh --pitch
```

- [ ] Confirm the loaded CPU checkpoint. This command checks the web console, the isolated local API, the reel digest and an empty workspace, then loads the model. It never resets data. It does not run inference or check camera permission. Use `bash scripts/check.sh --demo` for a connectivity check during an existing session or when using only an approved upload.
- [ ] Open [Overview](http://127.0.0.1:3100) and check **Local demo**. Keep the normal console and API on ports 3000 and 8000 out of the demonstration. Rehearse once without internet. Save a permitted local recording of that run as a clearly labelled backup.
- [ ] Select **Try synthetic reel**, then **Run sample analysis**. Read the observed counts. Under **Review by video time**, select a timestamp or open **Risk timeline**, select a multiple-alert moment if available, toggle **Focus**, use **Next alert**, then **Review alert**. Write a note and **Mark reviewed**. Show **Analytics**.
- [ ] If asked for evidence, open **Full size** or an incident. For a handover, show **Reports** or ask the local assistant for today’s summary. The [recovery guide](live-demo-script.md) covers six failure modes. If the demo stalls, disclose that you are switching to saved evidence and use slide 4.

## Between runs

- [ ] Stop cameras and wait for active work to finish. On the demo **Overview**, choose **Reset demo**, then **Start fresh**. Check zero incidents, refresh any disconnected tabs and repeat `bash scripts/check.sh --pitch`. The guided run will recreate the training area on first use.
- [ ] Reset switches directories. Previous evidence remains under `backend/data/demos`. Follow the agreed retention policy for those files, downloaded reports and recordings. Keep them out of Git.
- [ ] Stop the launcher with Ctrl+C after the final round.

## What a successful rehearsal proves

The [documented Mac run](../PHASE-4.md) sampled 48 frames from a 24-second reel. It produced 11 zone alerts, including three at 00:09, and zero PPE violations. Counts can change. This demonstrates the software path on repeated synthetic images. It provides no field accuracy, latency or time-saving benchmark. Read the [claims guide](claims-and-evidence.md) before questions.
