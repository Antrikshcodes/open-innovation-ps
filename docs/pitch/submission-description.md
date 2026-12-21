# SiteGuard AI

**See the Risk. Prevent the Incident.**

CodeBuild 2.0, DTU Open Innovation Hackathon

[Project repository](https://github.com/Antrikshcodes/open-innovation-ps)

## Project description (100 words)

SiteGuard AI helps construction safety officers investigate potential risks in camera footage. The application samples a webcam or recording, tracks workers within a session and checks helmets, vests and restricted areas. Each alert leads to an annotated image and the rule that triggered it. Officers can compare workers at the same moment, record a decision and export daily reports. If equipment evidence is unclear, the system preserves that uncertainty. Our demo runs locally on synthetic imagery with genuine model predictions. We want to test whether this approach helps officers find relevant evidence faster while measuring missed events and false alerts.

## Detailed description (300 words)

A construction supervisor gets a call about a worker near a restricted area. Several people appear in the recording. Which person did the caller mean? Was protective equipment missing, or did the camera simply have a poor view? SiteGuard AI helps a safety officer investigate those questions and document a response.

The officer can open a browser camera or upload a recording. A local Python service samples frames with OpenCV and runs a pretrained BuildVision construction detector. SiteGuard links helmets and vests to workers using their positions in the image. Temporary track numbers connect observations within a session. An alert for missing equipment requires an explicit negative prediction for the same item and worker across three consecutive samples. Ambiguous evidence stays uncertain.

Officers can draw a restricted area for a camera view. SiteGuard checks whether a chosen point on a worker’s box falls inside that area. A separate experimental rule flags possible machinery proximity in the image. It cannot establish physical distance.

The risk timeline groups alerts by moment. An officer can move between workers in one frame, examine the marked image and see why each alert appeared. Review notes and status history preserve the reasoning behind a decision. Analytics, downloadable reports and a local assistant help the next shift explore recorded incidents.

Our hackathon demonstration runs the actual detector on a clearly labelled reel of synthetic stills. It demonstrates the workflow under controlled conditions. Field accuracy and time savings remain open questions.

We propose a pilot using approved recordings from one fixed camera. A safety officer would compare manual review with SiteGuard on matched clips. Independent reviewers would label events so we could measure missed risks and false alerts alongside review time. We would agree on access, retention and deletion before collecting footage. The officer retains the final decision.

## Problem statement

A camera may record a brief entry into a restricted area while the supervisor is checking another feed. A report of missing gear can be hard to verify when workers overlap. Finding the relevant frame, deciding whether it supports the report and documenting the response are separate tasks.

## Solution overview

SiteGuard links a possible event to its source, the worker’s temporary track, a timestamp and an annotated image. The officer can see which rule fired and record a decision while the evidence is still in view.

## Key features

- Browser camera monitoring, video analysis and a local synthetic rehearsal.
- Helmet and vest checks with an explicit uncertain state.
- Camera-specific restricted areas and an experimental image-based machinery gap rule.
- A risk timeline with simultaneous alerts, worker focus and a review history.
- Incident filters, analytics, PDF and CSV reports, and local questions with links to records.

## Technology stack

The console uses Next.js, TypeScript, Tailwind CSS and Recharts. Python, FastAPI, Pydantic and WebSockets handle the API and live updates. The demo runs BuildVision Hazards v0.3 YOLOv8s through OpenCV DNN on CPU with an ONNX model. SQLite stores records and local files hold evidence. See [architecture](architecture-explanation.md) for optional integrations.

## Innovation

Two workers in the same frame can trigger the same zone rule with very different equipment evidence. The timeline lets an officer switch between them at one timestamp and inspect the reason for each alert. Unclear gear stays visible as a separate finding.

## Potential impact

A focused queue could shorten the search for evidence and make shift handovers easier to check. A pilot should measure review time, missed events and false alerts together. SiteGuard has no measured effect on injury rates or labour costs.
