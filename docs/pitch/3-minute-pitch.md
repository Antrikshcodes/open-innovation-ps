# Three-minute pitch

Antriksh presents for SiteGuard AI at CodeBuild 2.0, DTU Open Innovation. The eight passages form one continuous script of 410 words. Aim for roughly 137 words per minute including pauses. The clock includes a still-frame walkthrough on slide 4. The separate live run needs its own slot.

## 1. Opening (0:00–0:15)

Five workers in a synthetic scene. Three appear inside a training zone. One appears to have both a helmet and a vest. Which one would you check first? I’m Antriksh, and this is SiteGuard AI.

**Delivery cue**  Show the site image. Pause after the question. Emphasize *which one*.

## 2. The problem (0:15–0:35)

Imagine you’re the safety officer. Someone calls about a worker near a restricted area. You have the recording. But which worker did they mean? Was a helmet missing, or was the camera angle poor? By the time you find the right frame, you still have a report to write.

**Delivery cue**  Gesture to the unmarked frame. Give the audience a moment to look. Emphasize *which worker, which moment*.

## 3. The solution (0:35–0:55)

We built SiteGuard to give that officer a starting point. Connect a browser camera or choose a recording. SiteGuard samples the footage locally, checks protective equipment and applies rules for that camera view. When a rule fires, the officer gets a specific frame to inspect.

**Delivery cue**  Trace the path from the camera to the review queue. Emphasize *a specific frame*.

## 4. Product demonstration (0:55–1:25)

Here’s a real result from our detector on a reel of synthetic stills. Look at nine seconds. The red outline is a training boundary. The dots mark the points we tested. Three workers triggered separate zone alerts. Look at W9. The model picked up a helmet and a vest. The alert is about where the worker appears in this image. That distinction changes what the officer should investigate.

**Delivery cue**  Point to W9, then W5. Use the saved frame in a strict three-minute slot. Emphasize *nine seconds, three alerts*.

## 5. Engineering (1:25–1:50)

We used a pretrained construction detector called BuildVision. We wrote the logic that connects equipment to a worker and follows that worker across frames. A missing helmet box alone tells us very little. We require an explicit no-helmet prediction on the same track for three consecutive samples. An unclear view stays uncertain.

**Delivery cue**  Explain one technical choice in full. Keep the rest for questions. Emphasize *three consecutive samples*.

## 6. Differentiation (1:50–2:15)

On our risk timeline, I can step through those three alerts without losing the moment. I can highlight one worker, turn the highlight off to see the full scene, and record my reasoning. If the alert is wrong, I can dismiss it. The next person reviewing that record can see what I decided and why.

**Delivery cue**  Point out that the original image remains available. Emphasize *same moment, different workers*.

## 7. Pilot and impact (2:15–2:42)

Would that actually save time on site? That’s what we want to test. We’d start with one fixed camera and a safety officer reviewing approved recordings. We’d compare how long it takes to find the evidence, which events we miss and how often we interrupt the officer with a false alert. We’d agree on access and deletion rules before collecting footage.

**Delivery cue**  Slow down here. Explain how the pilot could disprove the idea. Emphasize *time to find the evidence*.

## 8. Close (2:42–3:00)

We’re looking for a site partner to test that workflow. Think back to those five workers. Now we can point to the exact person in the frame and explain the alert. The officer decides what happens next. SiteGuard AI. See the Risk. Prevent the Incident.

**Delivery cue**  Look up for the last sentence and stop speaking. Emphasize *the officer decides*.

## Rehearsal notes

- Begin looking at the judges. Let them answer the question silently. Say W9 as “worker nine” and PPE as “protective equipment” on first use.
- For a longer slot, pause after slide 4, switch to the [guided demonstration](live-demo-script.md) and resume on slide 5. Allow six minutes including the window switch.
- If time runs short, cut the explanation of the review history and the second pilot question. Keep the synthetic disclosure, the uncertainty rule and the ask.
- Use these worker IDs only for the saved example. If the live model output differs, describe the IDs and findings on the screen.
