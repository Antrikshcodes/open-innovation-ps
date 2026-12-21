# 57 questions from the judging panel

Lead with the first sentence. Add detail only when invited. The business section describes proposals. For verification see the [feature matrix](feature-matrix.md), [claim audit](claims-and-evidence.md) and [recorded results](../PHASE-4.md).

## Technical questions

**1. Which model runs here?**

BuildVision Hazards v0.3 from Constructelligence, a pretrained YOLOv8s construction detector. This demo uses its ONNX export through OpenCV DNN on CPU.

**2. Why this model?**

It includes people, hard hats, safety vests, explicit missing-gear classes and selected machinery. We also verified that it finds people and equipment in our test reel.

**3. Did you train the detector?**

We integrated existing weights. Our work includes worker association, tracking, contextual rules, evidence and the review workflow.

**4. Does a generic YOLO model recognize helmets?**

The ordinary COCO classes do not include construction PPE. Our optional COCO fallback supplies person boxes only on the PyTorch path.

**5. How do you assign PPE to a worker?**

We check whether its center falls in a plausible region of exactly one worker box. We also check dimensions. Shared or conflicting evidence stays uncertain.

**6. How do you track people?**

We match boxes one to one using overlap with the last observation and a short motion prediction. IDs belong to one session. We did not integrate ByteTrack.

**7. What happens under occlusion?**

A worker track can survive five missed samples, but its PPE streak clears. A longer absence or crossing paths can cause an ID switch.

**8. How does live video reach the model?**

The browser sends a JPEG over a WebSocket and waits for its reply before sending another. The default target is two samples a second. Slow inference reduces the rate.

**9. What is your inference latency?**

We have no validated live latency figure. Our monitored Mac run processed a 24-second reel in about 3.4 seconds with the CPU model loaded. That is batch wall time. We would time capture through display over many live frames and report median and p95.

**10. Can you deploy at the edge?**

We demonstrated local CPU inference on a laptop. A smaller edge device needs its own throughput, heat and memory tests.

**11. Can you monitor multiple cameras?**

The server allows up to four active sessions, including at most one video job. Each camera profile can be active once. One browser console controls one monitor at a time, and model calls serialize.

**12. What happens if the connection drops?**

The events stream reconnects and refreshes records. A webcam needs a deliberate restart. A running upload can be reopened while the same API process is alive.

**13. What is in the database?**

Sessions, camera and zone configuration, observations in aggregate, incidents and review history. Local JPEGs live alongside SQLite. The optional cloud path uses PostgreSQL and private Storage.

**14. What does the language model do?**

The demo uses eight local questions. Outside demo mode an optional model maps typed questions to allowed topics and date windows. Database code computes the facts.

## AI and reliability

**15. How accurate is SiteGuard?**

We have no independent site accuracy score. We would label held-out sites, match predicted events to real episodes and measure precision, recall, uncertain share and false alerts per camera-hour.

**16. What dataset did you use?**

We used eight synthetic Simuletic validation stills for a software demonstration. We did not train on those images. We cannot independently verify the full training corpus of the pretrained checkpoint.

**17. How did you evaluate the system?**

We combined real detector runs with controlled rule tests and a browser walkthrough. That verifies software behavior. A site evaluation needs diverse moving footage and independent labels.

**18. Why repeat each still?**

It makes the sampling and review flow easy to reproduce. The same pixels recur, so those observations cannot demonstrate tracking quality or provide independent accuracy samples.

**19. What about poor lighting?**

It can cause misses and wrong predictions. We would test different shifts and lighting conditions separately and report the uncertain share alongside missed events.

**20. What if the helmet is partly hidden?**

Only a sufficiently confident, uniquely assigned class counts. A weak, missing or conflicting match returns uncertain. A confident wrong prediction remains possible.

**21. How do you reduce false PPE alerts?**

We require explicit negative evidence on one track for three consecutive samples. The default negative threshold is 0.65. This can miss brief events, so we need data to tune it.

**22. Is a confidence score the probability of danger?**

It is a detector score. For a zone alert we show the person score. For a proximity alert we use the lower object score. Neither estimates the probability of injury.

**23. How do you avoid duplicate incidents?**

A PPE episode stays suppressed until three positive samples rearm the item. A zone episode needs an observed exit before re-entry on that track. A lost track can still cause a duplicate.

**24. Can you prove a worker crossed a boundary?**

We can show the configured point inside a polygon. The first observation may already be inside, so we cannot establish a crossing direction or authorization.

**25. How do you separate a real machinery risk from a visual coincidence?**

We cannot settle that from one image. The rule checks a worker and machine pair across three samples. A reviewer still needs to check perspective, barriers and context.

**26. Can you measure distance in metres?**

No. We divide the gap between projected boxes by the image diagonal. Physical distance would need calibration or depth data and validation against measurements.

**27. Why no PPE violations in the rehearsal?**

The run never met the sustained negative rule. Of 96 repeated worker observations, 24 qualified as compliant and 72 stayed uncertain. We cannot infer that every worker complied.

**28. Can the two runtimes disagree?**

Yes. Preprocessing and suppression can differ. In the documented runs OpenCV attributed 54 vest observations and PyTorch attributed 60. We report each runtime separately.

## Product questions

**29. Who uses this first?**

A safety officer or shift supervisor reviewing a fixed view of a restricted area. A site manager could use the resulting history to follow up.

**30. Why would a construction firm try it?**

It offers a way to start with flagged moments and document a response. A pilot should test whether that helps staff find evidence faster.

**31. How does it compare with ordinary CCTV?**

A recording gives you the scene. SiteGuard adds a searchable moment, the triggering rule and a record of the reviewer’s decision. Existing footage can be exported for analysis.

**32. What is your core value proposition?**

Give a supervisor an exact frame and a specific reason to inspect it, then preserve what they decided.

**33. How does incident management work?**

Open a record, inspect its image and metadata, then acknowledge, review, dismiss or resolve it. Resolution needs an explanation. Review history persists and records can reopen.

**34. What makes this different?**

At nine seconds we had three zone alerts on one frame. The reviewer can change worker focus without changing time, inspect the unmodified evidence and decide each case separately.

**35. What do the charts measure?**

Incident charts count non-dismissed records by UTC analysis date. Compliance is compliant divided by assessed worker observations. Repeated observations count, and uncertain ones stay outside that denominator.

**36. What would a commercial version need?**

Pilot evidence, model and sample licence review, camera integration, role-based access, retention enforcement, durable recovery and support procedures.

## Business hypotheses

**37. Who pays?**

Our proposed buyer is a contractor or site operator with a safety budget. We have no verified paying customer.

**38. What is the revenue model?**

One option is a subscription per active site with camera tiers and an onboarding fee. We would test willingness to pay before setting prices.

**39. What does deployment cost?**

We have no measured production cost. We would price local compute, camera integration, storage, support and reviewer time per monitored hour.

**40. How would you acquire customers?**

Start with a safety lead willing to evaluate one view. Use their measured findings and permission to approach similar contractors or camera integrators.

**41. How would you scale across sites?**

Keep inference near each site and send access-controlled event summaries to a central service. That is proposed work. The current backend runs as one process.

**42. What would your first pilot look like?**

One fixed camera, one agreed zone and human review in parallel with the existing process. Compare matched clips for time to evidence, misses and false alerts without using flags for discipline.

**43. What result would make you stop?**

If the tool increases review burden, misses agreed critical events or breaches the pilot’s privacy rules, pause it. Agree on acceptance criteria with the site before collecting data.

## Safety, privacy and ethics

**44. Are you monitoring individuals?**

The system follows visible people with temporary box IDs. It has no face-matching feature. An evidence image can still identify someone.

**45. What happens to footage?**

The server attempts to remove temporary uploads after processing. It retains incident images and metadata. The prepared synthetic reel stays reusable. A crash can leave files behind.

**46. Does reset erase everything?**

No. It rotates to a new local directory. Prior evidence stays on disk and must be managed separately.

**47. How do you protect privacy?**

The local demo binds to loopback and disables cloud services. Local mode has no login. A site deployment needs a restricted workstation, approved collection, access controls and a deletion policy.

**48. Could this become unfair surveillance?**

Yes. I would limit use to defined safety reviews, consult workers, forbid automatic sanctions and allow people to contest decisions. These are proposed pilot safeguards.

**49. Can the AI be wrong?**

Yes. It can miss a worker or assign the wrong equipment. That is why the reviewer can inspect the original image and dismiss an alert.

**50. Does it replace safety officers?**

No. A safety officer has context the camera lacks and remains responsible for interpreting the evidence and choosing what to do.

**51. How would you deploy responsibly?**

Start in shadow mode, document each error type and give a named supervisor authority to pause the pilot. Review data access and retention before expanding.

## Hackathon questions

**52. What did your team build?**

We built the Next.js console, FastAPI services, local data layer, session tracking, rule engine, timeline, reviews, analytics, reports and isolated demo around a pretrained model.

**53. What was the hardest technical challenge?**

Avoiding a misleading alert when equipment is hidden or belongs to the next worker. Unique assignment and explicit negative streaks let the system leave a case unresolved.

**54. Where is the innovation?**

The useful step is connecting a detection to a site-specific rule and a particular worker at an exact moment. A reviewer can challenge the explanation and record the outcome.

**55. What would you build next?**

A labelled evaluation set from approved moving footage, followed by a review tool for comparing predicted and independently labelled episodes.

**56. What if you had another month?**

Week one, agree on labels and permissions. Week two, collect and annotate footage. Week three, run a blind comparison. Week four, review failures with safety staff and decide whether to proceed.

**57. Why should we select SiteGuard?**

You can follow one alert from the pixels through the rule to a human decision, and inspect the code and tests behind it. We also have a specific pilot that could prove us wrong.
