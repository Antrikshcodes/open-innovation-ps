# SiteGuard AI at CodeBuild 2.0

Open [SiteGuard-AI.pptx](SiteGuard-AI.pptx) in presenter view for the [three-minute script](3-minute-pitch.md). The [live demonstration](live-demo-script.md) adds 2 minutes 40 seconds. For a strict three-minute round, use the evidence on slide 4. The caller is hypothetical. The images are synthetic and the detections come from a recorded run of the actual application.

## 1. SiteGuard AI (0:00–0:15)

**On screen**

See the Risk. Prevent the Incident.

A safety officer can check which worker triggered an alert and why. Presented by Antriksh for CodeBuild 2.0, DTU Open Innovation.

**Opening**

Show five people in one unmarked construction scene. Tell the panel that three appear inside the training boundary. Ask which one they would check first and pause. The audience will revisit this exact image twice.

## 2. Which worker did the caller mean? (0:15–0:35)

**On screen**

“Someone is near the restricted area.” What if the camera angle hides a vest?

**Problem**

Use a close view with several plausible subjects. A supervisor can miss a brief entry while watching another feed. Even with a recording, they have to locate the moment, decide whether gear is really missing and describe the event in a report. The recording alone cannot tell the supervisor which rule needs attention now.

## 3. SiteGuard gives the officer a frame to inspect (0:35–0:55)

**On screen**

Choose a source. Check the scene. Review the alert.

**Workflow**

Show the empty local dashboard and name each step. A browser camera or uploaded video provides frames. The detector finds workers and gear. The application links boxes to tracks and applies timing and zone rules. A qualifying event creates an incident with evidence. The dashboard links to a timeline where a person checks the result and records a response. A dash means no assessed observations yet.

## 4. Three workers triggered zone alerts at 00:09 (0:55–1:25)

**On screen**

The detector found a helmet and vest for W9. The red point falls inside the training area.

**Evidence**

Use the full annotated frame from the rehearsal. W5, W7 and W9 each have their own zone event. The PPE percentages are model scores. A question mark means uncertainty. No PPE alert appeared in this run. If invited to go live, start the prepared reel from Overview. Identify the actual worker detections, open Risk timeline, record a review and show Analytics. Only show a missing-gear alert if one occurs. Explain that counts across repeated stills include repeated observations.

## 5. When does missing gear trigger an alert? (1:25–1:50)

**On screen**

Video input, detection, PPE rule and evidence. An explicit negative prediction must repeat for the same item and track in three consecutive samples at the default settings.

**Technical explanation**

Next.js sends webcam frames over a WebSocket or a video over HTTP to FastAPI. OpenCV runs the BuildVision YOLOv8s ONNX detector in this demo. SiteGuard associates equipment with workers and applies temporal and geometric checks. The local API stores incidents in SQLite and marked JPEGs on disk. The rehearsal trusts a local operator. Optional Supabase authentication and private storage require separate configuration. Use the [diagram and technical notes](architecture-explanation.md) for follow-up questions.

## 6. The timeline separates workers in the same frame (1:50–2:15)

**On screen**

The detector found W9’s helmet and vest. Both checks for W5 are uncertain.

**Differentiation**

Compare two crops from the same moment. Explain how the officer can move through simultaneous alerts with **Next alert**, switch off **Focus** for context, inspect the triggering rule and record an individual decision. Tracking IDs last only within the session. The two findings warrant separate review even though the zone and timestamp match. A decision history helps the next shift see why an alert was dismissed or reviewed.

## 7. Would a safety officer find the evidence faster? (2:15–2:42)

**On screen**

Propose one fixed camera, approved recordings and an officer. Measure time to evidence, missed events and false alerts.

**Impact and scale**

Compare matched clips in alternating order. A shorter search is useful only if important events are still found. Have an independent reviewer label the footage. Set access and deletion rules before collection. Start with compatible CCTV exports. Direct camera ingestion, isolated site accounts, durable jobs and tested capacity per device are future work. Expand only after the pilot supports it. No accident reduction, commercial clearance or savings have been established.

## 8. The safety officer decides (2:42–3:00)

**On screen**

SiteGuard AI. We’re looking for a site partner to test the review workflow with one fixed camera.

Antriksh · [github.com/Antrikshcodes/open-innovation-ps](https://github.com/Antrikshcodes/open-innovation-ps)

**Close**

Return to the five workers. The officer can now point to a person in a particular image and say exactly which rule fired. End with “SiteGuard AI. See the Risk. Prevent the Incident.”

For questions, use the [57 judge answers](judge-qa.md) and [evidence behind the claims](claims-and-evidence.md).
