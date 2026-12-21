# CodeBuild 2.0 · Product review

**Decision** — Make a flagged frame the starting point for a supervisor’s decision. The Risk timeline connects the trigger, a specific worker, the original evidence and the recorded response. It uses detections already stored during monitoring.

## Findings and priorities

| Priority | Perspective | Gap at the start of Phase 4 | Delivered change | Check |
| --- | --- | --- | --- | --- |
| P0 | Site safety manager | Several workers can trigger different alerts in one image. The incident list made it hard to see which track to check first. | Group simultaneous moments, focus the selected worker and switch between All and Open. | Step between alerts, compare track IDs and review one. |
| P0 | Technical judge | A count alone cannot establish which pixels or rules triggered an event. Independent timestamps could split one frame. | One timestamp per sample, exact media offsets, visible anchors, PPE uncertainty and projected box gaps. | Compare the selected moment with the stored JPEG and rule description. |
| P0 | Product judge | Preparing a profile, choosing a file and restarting processes made a short pitch brittle. | A guided synthetic route with a dedicated boundary and a confirmed idle reset. | Start with no data. Run inference, inspect, export, reset and repeat. |
| P0 | Developer | A configuration flag alone could leave rehearsal data in the wrong store. Polling could report a completed job before cleanup. | Fresh local store per rehearsal, separate loopback ports, no cloud in demo mode, blocked resets during writes, explicit job finalization. | Exercise isolation, concurrent tabs, cleanup failures and PostgreSQL owner checks. |
| P1 | Investor | A detection counter cannot support promises about avoided accidents or savings. | Show the traceable review workflow and export a real report. | In a future pilot, measure time to locate evidence, reviewer agreement and false alerts per camera hour. |

## Why a timeline

The product already had incident review, trend charts, exports and local answers. A heatmap would need comparable framing or calibration, especially across unrelated synthetic scenes. Repeated images could also exaggerate recurrence. The timeline works from a single alert and preserves the context needed to question it.

## Evaluation boundaries

Use the [timed guide](DEMO.md). The optional stills are synthetic, repeated and selected for a software walkthrough. The boundary is illustrative. A first observation inside a zone counts as entry. No direction, identity, real distance, injury probability or field accuracy follows from this run.

Compare [architecture and decision rules](ARCHITECTURE.md), [model details](MODEL.md), [verification instructions](DEVELOPMENT.md) and the [previous delivery](PHASE-3.md).
