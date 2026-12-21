# SiteGuard AI · Phase 4 delivery

**CodeBuild 2.0 · Open Innovation**
See the Risk. Prevent the Incident.

[Demo script](DEMO.md) · [Setup](../README.md) · [Prioritized product review](PRODUCT-REVIEW.md) · [Architecture](ARCHITECTURE.md) · [API](API.md) · [Model card](MODEL.md)

## What to show

Open the isolated console. Choose **Try synthetic reel → Run sample analysis**. Open the risk timeline from the alert count. Choose a moment with multiple alerts when available. Step between records, toggle worker focus, inspect the original JPEG and review one alert. Switch to Open and check the count. Show a daily export and a local assistant response with its linked evidence. Reset from Overview.

The strongest demonstration is the link between a physical observation, a specific rule, the exact frame and the human response. The local Mac run below illustrates why this matters. The model detected protective equipment but did not establish PPE violations. Every alert came from a defined geometric rule.

## Local verification

| Exercise | Observed result |
| --- | --- |
| Fresh sample preparation | The script verified eight licensed synthetic stills, generated a 24-second reel and checksum, ran real OpenCV DNN inference and built the production UI. |
| Guided run on Apple silicon | At two samples per video second, 48 frames yielded 96 worker observations, 48 attributed helmets and 54 attributed vests. The temporal PPE decisions were 24 compliant, 72 uncertain and 0 violations. The training polygon yielded 11 zone alerts across 11 tracks. There were no proximity incidents. |
| Evidence and response | Retrieved each annotated JPEG, checked chronological offsets and marked one alert reviewed. The pending count fell from 11 to 10. Distribution matched the zone total. The daily CSV, PDF and local summary reflected persisted data. |
| Separate processes | Ran the demo API and a temporary normal API simultaneously. Each rejected the other's browser origin. Normal mode returned 404 for demo-only endpoints. A control camera survived the demo reset, and the previous demo incident URL returned 404. |
| WebSocket and cancellation | Four transmissions of a synthetic frame on a real local WebSocket produced one track and one zone event. Disconnect ended the session. Busy resets and a competing analysis returned 409. After cancellation, reset succeeded. |
| Timeline pagination | An isolated database fixture of 1,201 records with tied offsets returned 1,201 unique IDs in order, including exactly 600 in Open. SQLite's query plan selected the partial timeline index. Fixture records never entered a demo. |
| Automated tests | 79 Python tests passed locally. The disposable PostgreSQL test skipped locally and ran separately on Linux. Eight UI tests, Prettier, ESLint, TypeScript and the production build passed. Normal development startup served all ten routes with HTTP 200 using Webpack polling. |

The sample is a software check with repeated stills. These figures do not measure field performance. A worker observation can repeat many times. A question mark indicates that the model could not confidently assign that item of equipment. Different inference runtimes can produce different boxes.

## Independent checks

[GitHub Actions verification](https://github.com/Antrikshcodes/open-innovation-ps/actions/runs/50861031932) passed on the final code revision `c539881`. The CPU PyTorch preflight returned 96 worker observations with 48 helmet and 60 vest attributions. The separate PostgreSQL test passed. The additional hosted macOS job runs on manual dispatch and was skipped on this push. The Linux workflow runs the PyTorch CPU preflight, the OpenCV path, a disposable PostgreSQL migration and ownership check, the frontend checks, and a Chromium walkthrough with a virtual camera. Browser checks decode actual evidence, toggle the worker outline, review an alert, export CSV and PDF and follow a local assistant reference. The workflow masks the evidence area in the timeline screenshot.

Testing caught two platform-specific failures. Chromium could receive a successful HTTP response but fail to decode the evidence across loopback ports. Both views now make credentialed CORS image requests. The Mac sandbox blocked native file events during development startup. The launcher now uses Webpack polling. The demo uses the production build.

## Limits and next work

- Physical webcam permissions and MPS inference remain unverified here. The Mac run used the pinned BuildVision Hazards v0.3 YOLOv8s ONNX export on CPU. The virtual camera and controlled negative-PPE and proximity fixtures exercise the software paths.
- Validate on consented moving footage with labelled events before relying on precision, recall or track continuity. The training polygon across unrelated scenes serves only as a demonstration. Track identifiers can switch. Image-plane proximity does not establish physical distance.
- Supabase Auth and Storage and free-text OpenAI requests still require live staging credentials for end-to-end tests. Demo mode deliberately disables those services. Operator presets stay local.
- Local storage assumes one trusted workstation. Reset selects another workspace and retains the previous files. Plan access controls, retention and durable recovery before broader use. Check the model and sample licensing before distribution.

## Commit ledger

The table lists every Phase 4 change before this report. The enclosing documentation commit is available in the [file history](https://github.com/Antrikshcodes/open-innovation-ps/commits/main/docs/PHASE-4.md).

| Commit | Change |
| --- | --- |
| [`40976fc33c92d4da1b8afe83392fca45feda6ca0`](https://github.com/Antrikshcodes/open-innovation-ps/commit/40976fc33c92d4da1b8afe83392fca45feda6ca0) | Timestamp detections and incident evidence at the same sampled frame |
| [`66751dd6841483257b6bcd355e82a8031b151725`](https://github.com/Antrikshcodes/open-innovation-ps/commit/66751dd6841483257b6bcd355e82a8031b151725) | Index recorded evidence by session and expose paginated timeline and review counts |
| [`bb66f8618140e8e707859f4287eec3a2249f0bff`](https://github.com/Antrikshcodes/open-innovation-ps/commit/bb66f8618140e8e707859f4287eec3a2249f0bff) | Cover timeline ownership and reviewed records in PostgreSQL isolation tests |
| [`369d6345c67041079aa28f351f2c802610a701d6`](https://github.com/Antrikshcodes/open-innovation-ps/commit/369d6345c67041079aa28f351f2c802610a701d6) | Group simultaneous evidence markers and distinguish UTC times from clip offsets |
| [`6cba5890e072424234c7c23a1b6ab31c47163b25`](https://github.com/Antrikshcodes/open-innovation-ps/commit/6cba5890e072424234c7c23a1b6ab31c47163b25) | Build the risk timeline with linked evidence, open queue and in-place review |
| [`a67965c36e8638ba3d5f80dc7e13212c59bb01d2`](https://github.com/Antrikshcodes/open-innovation-ps/commit/a67965c36e8638ba3d5f80dc7e13212c59bb01d2) | Connect monitoring, live sessions and the incident register to the risk timeline |
| [`978abc956cc714e6675c6594577a15963bc62abf`](https://github.com/Antrikshcodes/open-innovation-ps/commit/978abc956cc714e6675c6594577a15963bc62abf) | Isolate rehearsals from configured stores and rotate workspaces without deleting records |
| [`5e1757f34f9a67f616286357a56ab1173268bfac`](https://github.com/Antrikshcodes/open-innovation-ps/commit/5e1757f34f9a67f616286357a56ab1173268bfac) | Analyze a verified synthetic reel on a dedicated profile and split tracks at scene cuts |
| [`780f0903bbefd2b2863af1ff1711838c5d0d8bc9`](https://github.com/Antrikshcodes/open-innovation-ps/commit/780f0903bbefd2b2863af1ff1711838c5d0d8bc9) | Separate demo ports from normal services and expose the training zone profile |
| [`6dc7c5e676515a75f1e1f4a439f05ea14b7ad35e`](https://github.com/Antrikshcodes/open-innovation-ps/commit/6dc7c5e676515a75f1e1f4a439f05ea14b7ad35e) | Guide judges through real sample analysis, review and a confirmed workspace reset |
| [`251ca0d9e0e22dced4d384454668039fa4642579`](https://github.com/Antrikshcodes/open-innovation-ps/commit/251ca0d9e0e22dced4d384454668039fa4642579) | Exercise isolated reset, synthetic inference and mobile timeline review in Chromium |
| [`a0faa0ab4a20f8b30e54b504d2bb39373f34f768`](https://github.com/Antrikshcodes/open-innovation-ps/commit/a0faa0ab4a20f8b30e54b504d2bb39373f34f768) | Render measured PPE labels, zone anchors and image-plane proximity connectors |
| [`c73ee7fa684a1362a931c9ea9e3b77da6651d775`](https://github.com/Antrikshcodes/open-innovation-ps/commit/c73ee7fa684a1362a931c9ea9e3b77da6651d775) | Keep synthetic source and licensing credits visible beneath annotations |
| [`7837014428c836fe1360e29a654d14cf3f4f3f3e`](https://github.com/Antrikshcodes/open-innovation-ps/commit/7837014428c836fe1360e29a654d14cf3f4f3f3e) | Publish terminal video status only after session finalization and file cleanup |
| [`505834382a0a99999525dafc5d83d88af45b438d`](https://github.com/Antrikshcodes/open-innovation-ps/commit/505834382a0a99999525dafc5d83d88af45b438d) | Spotlight the selected worker in crowded evidence without altering the stored frame |
| [`fda4486054054814e49c550e8375fd9837de3df1`](https://github.com/Antrikshcodes/open-innovation-ps/commit/fda4486054054814e49c550e8375fd9837de3df1) | Surface flagged sessions above the monitor and keep demo status visible on mobile |
| [`da92a77bd0dc7aa068d35ecfde660ea8a6d60571`](https://github.com/Antrikshcodes/open-innovation-ps/commit/da92a77bd0dc7aa068d35ecfde660ea8a6d60571) | Load cross-port evidence with credentialed CORS and verify actual image decoding |
| [`8ece262b8da9e1ab1a9c698cc5d94c2534d20de4`](https://github.com/Antrikshcodes/open-innovation-ps/commit/8ece262b8da9e1ab1a9c698cc5d94c2534d20de4) | Print the matching guided or upload path after rehearsal |
| [`da4cf13a008af600a01e09b1cfb73931053c05c9`](https://github.com/Antrikshcodes/open-innovation-ps/commit/da4cf13a008af600a01e09b1cfb73931053c05c9) | Explain evidence ordering, rehearsal isolation and the fourth cloud migration |
| [`693dbd16f817bb43207d50d6a375a5b591f36b23`](https://github.com/Antrikshcodes/open-innovation-ps/commit/693dbd16f817bb43207d50d6a375a5b591f36b23) | Script the three-minute evidence walkthrough, honest demo claims and recovery |
| [`3f7cf794ea6aa96a0284d9a34a370aec018a82a1`](https://github.com/Antrikshcodes/open-innovation-ps/commit/3f7cf794ea6aa96a0284d9a34a370aec018a82a1) | Document judge entry points, verification gates and evidence limitations |
| [`52c9d90e5229c30c1f88c8de3a1fae3c0584be8f`](https://github.com/Antrikshcodes/open-innovation-ps/commit/52c9d90e5229c30c1f88c8de3a1fae3c0584be8f) | Verify reset retires multiple connected demo tabs and clears the event cursor |
| [`8939d89649b4fb5808408d9322655b94c69d26ed`](https://github.com/Antrikshcodes/open-innovation-ps/commit/8939d89649b4fb5808408d9322655b94c69d26ed) | Record the five-perspective product review and prioritized choices |
| [`51039dd97a1c4270326b02f9dfcb70fe310d7cce`](https://github.com/Antrikshcodes/open-innovation-ps/commit/51039dd97a1c4270326b02f9dfcb70fe310d7cce) | Keep live updates in the header during review so the session selector stays clear |
| [`5a7a289afa23195a70cd6683025c886800eb4340`](https://github.com/Antrikshcodes/open-innovation-ps/commit/5a7a289afa23195a70cd6683025c886800eb4340) | Refresh the desktop and mobile walkthrough screenshots from verified Chromium runs |
| [`c53988112c5d430c6d480f49aad89bd449bc6a68`](https://github.com/Antrikshcodes/open-innovation-ps/commit/c53988112c5d430c6d480f49aad89bd449bc6a68) | Use Webpack polling to keep normal development working on restricted macOS |
