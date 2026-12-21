# SiteGuard AI final QA report

**CodeBuild 2.0, DTU Open Innovation** · [Stage instructions](demo-readiness-checklist.md) · [Limitations](known-limitations.md) · [Security](security-review.md) · [Measurements](performance-notes.md)

## Decision

Use the isolated demo with a prepared local build and approved media. Demonstrate the reason for a flag and the officer’s review. Do not infer field accuracy, a physical separation distance or injury prevention from this run. The physical webcam, display setup and permission to show the imagery still need a venue check.

## Prioritized findings

The review started from [26f5007](https://github.com/Antrikshcodes/open-innovation-ps/commit/26f5007655658af0968db322285b1f652c6e7855). Scope included App Router pages, browser state and components, API handlers, media jobs, detection adapters, tracking and risk rules, repositories, migrations, operator auth, reporting, the local assistant, environment, scripts, dependency checks, CI and the presenter guides.

| Priority | Finding | Disposition |
| --- | --- | --- |
| P0 | No reproducible application-wide blocker on the prepared local path | Production build and actual inference exercised |
| P1 | Cancelling before the upload response could orphan a job while the console reported it stopped | Hold the intent through submission, cancel that job ID and poll for a terminal state |
| P1 | Scanning and opening a camera could overlap. Startup could remain stuck awaiting permission | Prevent overlap on the monitor, bound startup, release late streams and offer a recording or synthetic fallback |
| P1 | A sleeping tab could miss the reset close event. The last frame could appear under a different input | Detect changed event workspace IDs, refresh session totals and bind completed results to the source tab |
| P1 | A class score just below the negative threshold could round up before the decision | Use full precision and reject invalid predictions before applying rules |
| P1 | A failed temporary write could yield a generic server error. A second request staged another file before checking the occupied slot | Reserve first, copy off the event loop, remove partial files and return an actionable storage error |
| P1 | A leftover service or missing model could interrupt the pitch | Refuse occupied ports and run startup checks from one command |
| P1 | Cloud configuration accepted ambiguous TLS defaults. Operator sessions could expire during a socket send | Require explicit database TLS and stop revoked sockets before transmitting further results |
| P2 | Weekly charts omitted quiet weeks. The assistant loaded full incident rows for a compliance question | Include all intersecting weeks. Read assessed sample counts directly |
| P2 | Review required a separate search for the most relevant moment. A toast obscured monitor controls | Link actual times to the matching alert, add worker focus and move monitor notifications into the header |
| P2 | Storage could display Local SQLite while status was unknown | Show Checking or Unavailable and retry the status read |
| P3 | Direct camera feeds, calibrated distance, durable job recovery, coordinated multi-site operations | Outside the local release. Require validation and a deployment design |

## Verification record

| Area | Check and observation |
| --- | --- |
| Python | 97 passed locally. The one skipped test requires disposable PostgreSQL. The Linux workflow runs that test separately with two identities |
| Console | Nine UI tests passed. Prettier, ESLint, TypeScript and the production webpack build passed. All ten operator routes returned HTTP 200 and denied embedding |
| Startup | Started the API and Next.js together with the new launcher. Verified a clean reel, CPU model load and rejection of a duplicate launcher. The first instance remained healthy |
| Guided analysis | Actual ONNX inference sampled 48 frames. There were 96 worker observations, 48 attributed helmets, 54 attributed vests, 24 compliant observations and 72 uncertain observations. Zero PPE violation samples. All 11 events came from the training polygon |
| Visual evidence | Retrieved all eleven marked JPEGs. At 00:09 three distinct tracks triggered the same zone. The saved comparison frame matched the earlier slide source byte for byte |
| Detection boundaries | Real preflight returned person, helmet, vest and excavator boxes. Controlled fixtures covered explicit negative streaks, ambiguity, duplicate suppression, projected gap rules, malformed outputs and a negative score of 0.64999. No field evaluation was performed |
| Job handling | Busy reset and competing video requests returned 409. A real job cancelled after two published samples, released its session and allowed reset. The old job returned 404. Invalid headers, empty files, size limits, decoder failures and storage failure were tested |
| Persistence | Added a controlled record to temporary SQLite, acknowledged, reviewed and resolved it. Reopened the store in a fresh app, verified all three history entries and filtered by status. After dismissal the lifetime record remained while analytics and assistant references excluded it |
| Reports and assistant | Verified an empty compliance response, a local summary after review and nonempty CSV and PDF exports. The configured external classification interface used test responses only |
| Browser | Chromium used virtual media and explicit failure cases. Checked empty and recovered overview, permission denial, no device, camera release, upload rejection, analysis, filters, editing zones, worker focus, timestamp links, review, resolution, exports, cited answers and reset |
| Security | npm audit, production-only npm audit and pip-audit found no known vulnerabilities in the checked environment. Local checks covered invalid origins, limits, credential redaction, expiry and bounded queries. See the security review for deployment conditions |

## Final browser acceptance

[GitHub Actions on aadf307](https://github.com/Antrikshcodes/open-innovation-ps/actions/runs/50868656395) passed the final runtime and test revision. The browser delayed submission until the operator clicked Cancel. The console waited for an ID, sent DELETE for that job, reached Stopped, verified an empty active queue, reset and completed the next real analysis. The test also verified that no floating toast obscures monitoring. The captured screen shows the alert in the header. CI masks the video area in shared screenshots by design.

The expected network failures in the log came from intentionally blocked dashboard requests and a mismatched container returning 415. The test observed recovery and no uncaught page exceptions. The local normal-mode check also verified a rejected demo origin on both sockets, a rejected unknown host and missing demo-only actions.

## Reproduction and limits

Run the [development gates](DEVELOPMENT.md) before starting services, then use the [judge checklist](demo-readiness-checklist.md). The [verified browser run](https://github.com/Antrikshcodes/open-innovation-ps/actions/runs/50867824433) includes the correction to the initial retry test. That test originally restored the API before the event socket finished opening. The automatic refresh removed the Retry control during the click. The test now waits for the connection and exercises a failed retry before recovery.

The local synthetic input uses repeated stills under [the documented media terms](DEMO.md). The detector and decision rules execute on those frames. Mocked tests and temporary fixtures stay separate from rehearsal data. Hosted macOS, MPS, physical camera hardware, sustained load, live Supabase services and external language requests were outside these runs.
