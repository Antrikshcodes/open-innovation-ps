# SiteGuard AI · Phase 1 delivery

The following 42 commits built and verified the first local MVP. Each GitHub commit links to its full diff. The corresponding local development snapshot has the same Git tree. GitHub created a separate initial commit for the ignore rules.

| # | Published commit | Development snapshot | Change |
| ---: | --- | --- | --- |
| 1 | [`c8f0beb79f0e730aa5f644e1978f629def02388c`](https://github.com/Antrikshcodes/open-innovation-ps/commit/c8f0beb79f0e730aa5f644e1978f629def02388c) | — | Initialize ignore rules |
| 2 | [`a8061a7207c4b5435a44fb03766c59cd631e2c63`](https://github.com/Antrikshcodes/open-innovation-ps/commit/a8061a7207c4b5435a44fb03766c59cd631e2c63) | `b919c8fd8cf726cb784d392262d557e9d2420c25` | Initialize local configuration, validation contracts and verified PPE installer |
| 3 | [`33b1b61db1df0c38924bd9463b3dc04282bc38cb`](https://github.com/Antrikshcodes/open-innovation-ps/commit/33b1b61db1df0c38924bd9463b3dc04282bc38cb) | `7b1c38561d41116fe2c18789b0d94299ed7a2efd` | Persist incident evidence, camera profiles, activity and daily observations in SQLite |
| 4 | [`c480ceb8f582345068a6086869715a3cae68277c`](https://github.com/Antrikshcodes/open-innovation-ps/commit/c480ceb8f582345068a6086869715a3cae68277c) | `00a20535fe7fc6a40917af5cc211e117aed74e08` | Associate explicit YOLO PPE classes with tracked workers and suppress continuous alerts |
| 5 | [`07715dd7b6a6f9e39574217db9c79f301bf92c30`](https://github.com/Antrikshcodes/open-innovation-ps/commit/07715dd7b6a6f9e39574217db9c79f301bf92c30) | `99232118085f6fd6acd05cb3ae4addefa084cb74` | Serve local dashboard, reviews, camera registry, WebSocket inference and bounded video jobs |
| 6 | [`f906abe5595659715401313e4a098f8f7d8efaeb`](https://github.com/Antrikshcodes/open-innovation-ps/commit/f906abe5595659715401313e4a098f8f7d8efaeb) | `a0b1d7178d18430370bb93669d1ed23ab10038d8` | Exercise the full API, WebSocket lifecycle, video sampling and PPE decision rules |
| 7 | [`32adbeffb69512c84c9a6917804488286584ce46`](https://github.com/Antrikshcodes/open-innovation-ps/commit/32adbeffb69512c84c9a6917804488286584ce46) | `f5dc7b10fecaf51cdd2a400db54befd7148bda81` | Set up Next.js, Tailwind, shadcn primitives, API hooks and responsive workspace navigation |
| 8 | [`a467e1cec3dd03b17c2302992a9421132fd94ab9`](https://github.com/Antrikshcodes/open-innovation-ps/commit/a467e1cec3dd03b17c2302992a9421132fd94ab9) | `3a52d7438cb4e9ab6b38b01285ebcbbb0fdb1b08` | Build data-driven overview, construction illustration and date-filtered analytics |
| 9 | [`a6088e678137e943b5eb919b3d878157eeaca937`](https://github.com/Antrikshcodes/open-innovation-ps/commit/a6088e678137e943b5eb919b3d878157eeaca937) | `b22d6ebdfb1cfdcb47abe8ba089b23f62e7e3767` | Stream browser camera frames with backpressure and display annotated video jobs |
| 10 | [`bc2e881df5b9e2d7ff6889235e1b7e1516f06925`](https://github.com/Antrikshcodes/open-innovation-ps/commit/bc2e881df5b9e2d7ff6889235e1b7e1516f06925) | `36e5fb742adfdd18d91f6f97fbaa65c498e31a0b` | Add accessible incident investigation dialog with evidence, coordinates and status transitions |
| 11 | [`193cc29f481d3269227072adebaf889bc5cb6fbb`](https://github.com/Antrikshcodes/open-innovation-ps/commit/193cc29f481d3269227072adebaf889bc5cb6fbb) | `a6e2cddc1c1217d57a1e165a268e98deb3134b51` | Wire searchable paginated incidents to URL filters and deep-linked review actions |
| 12 | [`ac90ba0444e1c4dfc5151783ae50a672a3b5baca`](https://github.com/Antrikshcodes/open-innovation-ps/commit/ac90ba0444e1c4dfc5151783ae50a672a3b5baca) | `864439a6242d6eaba838a4e6f512428d5a169083` | Register browser video devices, surface live status and confirm camera removal |
| 13 | [`52ab7819a2cc45af3834d633d9164e3f39648ae7`](https://github.com/Antrikshcodes/open-innovation-ps/commit/52ab7819a2cc45af3834d633d9164e3f39648ae7) | `d43381f118c0448de70896d6732fca627200aa8c` | Show system health, model verification, local setup and persisted refresh preferences |
| 14 | [`13728f6903c7962348d6c272148e44a302cb3a02`](https://github.com/Antrikshcodes/open-innovation-ps/commit/13728f6903c7962348d6c272148e44a302cb3a02) | `f6d8ed39b5d259e4a411bae1d41fd03599a95591` | Define industrial typography, controls, focus states and status colors |
| 15 | [`749e35ad527bff9949bc1591be640a7412b36aa6`](https://github.com/Antrikshcodes/open-innovation-ps/commit/749e35ad527bff9949bc1591be640a7412b36aa6) | `2aa106db26818ee8ccd027f5f41de3414c4ef08f` | Polish collapsible navigation, server indicator and workspace header |
| 16 | [`736fd04c1fbbaac425cacd51d4fc03cfb34efd8b`](https://github.com/Antrikshcodes/open-innovation-ps/commit/736fd04c1fbbaac425cacd51d4fc03cfb34efd8b) | `7dca9688062a05c8410d96786bd2315a9183d330` | Style overview metrics, blueprint monitoring station and Recharts empty states |
| 17 | [`39dafa73a0173427df2f6bf3635d1ddc36db1774`](https://github.com/Antrikshcodes/open-innovation-ps/commit/39dafa73a0173427df2f6bf3635d1ddc36db1774) | `8d5165511bee667f522ebcc1ec4351e348f6afbb` | Refine monitoring canvas, camera forms, review table and evidence presentation |
| 18 | [`4cb7381a2034212b15bdc837b8296a46ec3743a1`](https://github.com/Antrikshcodes/open-innovation-ps/commit/4cb7381a2034212b15bdc837b8296a46ec3743a1) | `691a38067a12b93d23fd73d5bb6a07a853be8c76` | Adapt navigation, camera controls and analytics layouts for tablets and phones |
| 19 | [`d16cb671f40ba270667c9db8ec3ce3570a0b271a`](https://github.com/Antrikshcodes/open-innovation-ps/commit/d16cb671f40ba270667c9db8ec3ce3570a0b271a) | `9b77e21014f0b0c2847a898414d952839df00ab4` | Keep strict TypeScript and record Next production compiler settings |
| 20 | [`c01840fff5a0d2da81ac1b074581f2180ad0cae6`](https://github.com/Antrikshcodes/open-innovation-ps/commit/c01840fff5a0d2da81ac1b074581f2180ad0cae6) | `08202901062a8ca2fadfd70c1ea8299fc337c3bf` | Normalize backend imports and response serialization, and scope socket logging |
| 21 | [`0d84a2607713e67ac6e7d5bd1181c1b2fcaf764e`](https://github.com/Antrikshcodes/open-innovation-ps/commit/0d84a2607713e67ac6e7d5bd1181c1b2fcaf764e) | `0fe2b01c002a073bd1b797d997d310fd40f77bb3` | Remove redundant timezone import after UTC migration |
| 22 | [`122c9380473afee417b8a5f74697f9bd3f88b237`](https://github.com/Antrikshcodes/open-innovation-ps/commit/122c9380473afee417b8a5f74697f9bd3f88b237) | `84783335c95c82e5c4cad9a9cb8455aad646768d` | Validate media container signatures before decoding and test malformed uploads |
| 23 | [`d319b6a0989d9089fd8b662d6f27a0d7803221a3`](https://github.com/Antrikshcodes/open-innovation-ps/commit/d319b6a0989d9089fd8b662d6f27a0d7803221a3) | `9c15ebdc9aa3975222746039a4424eb54a2113ac` | Keep active camera use visible across pages with a global stop control |
| 24 | [`48850fd37dff603662a01a906313e1f9ba6d2c3a`](https://github.com/Antrikshcodes/open-innovation-ps/commit/48850fd37dff603662a01a906313e1f9ba6d2c3a) | `5ba5eac819c836bd4037c7d3583a7b358fd6e134` | Cover phone layout, synthetic webcam, upload, review and analytics with a browser smoke test |
| 25 | [`688e5d84c959cd347596e28d4d975cd7465c6e07`](https://github.com/Antrikshcodes/open-innovation-ps/commit/688e5d84c959cd347596e28d4d975cd7465c6e07) | `c0cf2eeccf03f72c6e8216959993ea940ef310a1` | Run CPU checkpoint inference and isolated full-stack checks in continuous integration |
| 26 | [`49e7c5c914166d97c03dcf83902c98a5873c9831`](https://github.com/Antrikshcodes/open-innovation-ps/commit/49e7c5c914166d97c03dcf83902c98a5873c9831) | `7aee374fbddc884692551738c022fa8caed8f186` | Document checkpoint provenance, class mapping, alert thresholds and field validation |
| 27 | [`6c6dd6f3ce67a373df346be3b73e029718862acb`](https://github.com/Antrikshcodes/open-innovation-ps/commit/6c6dd6f3ce67a373df346be3b73e029718862acb) | `81a83bbcfcc6e80564eedd216d103c6ba040e87c` | Specify HTTP and WebSocket contracts, metric definitions and the Supabase migration boundary |
| 28 | [`ccb5cdfdef78be4969fbfc1be93c5ac9068755f5`](https://github.com/Antrikshcodes/open-innovation-ps/commit/ccb5cdfdef78be4969fbfc1be93c5ac9068755f5) | `0710b58f6a7959208649136b4f6c66d89fa333ed` | Add Apple silicon quick start, demo walkthrough and configuration troubleshooting |
| 29 | [`a7e917b0011312f73e6373442c65502d66a35e09`](https://github.com/Antrikshcodes/open-innovation-ps/commit/a7e917b0011312f73e6373442c65502d66a35e09) | `05f0d177db1d329c333030793e858f8eb993f11b` | Resolve optional Sharp WebAssembly dependency metadata for clean Linux installs |
| 30 | [`48e498e0d02e0f96e28f5ff77aeffbec21d85afc`](https://github.com/Antrikshcodes/open-innovation-ps/commit/48e498e0d02e0f96e28f5ff77aeffbec21d85afc) | `bcde68f8915bd2b6d36c879fca1b8b44724e89f7` | Standardize frontend formatting and add reproducible Prettier checks |
| 31 | [`8f011173685710c89f2b573d1e13fe36f8b29192`](https://github.com/Antrikshcodes/open-innovation-ps/commit/8f011173685710c89f2b573d1e13fe36f8b29192) | `ab2c4579cc62fd27532b3d9c832ffd7f30acf921` | Scope formatting to editable project files and leave the npm lock untouched |
| 32 | [`15225bf7caa3f9dab11ace2f899c2a43b82f51f0`](https://github.com/Antrikshcodes/open-innovation-ps/commit/15225bf7caa3f9dab11ace2f899c2a43b82f51f0) | `da8944f901194fa2e228fbd120d5f36feb17de5f` | Unmount inactive media controls and preserve video mode when returning to a running upload |
| 33 | [`ec44c11310c44c393706c3f031094c28f8bdba96`](https://github.com/Antrikshcodes/open-innovation-ps/commit/ec44c11310c44c393706c3f031094c28f8bdba96) | `265f02adb29d68fc3298e71e8ce0c62ad7687a18` | Scope the camera selection test to the active registration dialog |
| 34 | [`741b0cf200d2b1e7e4c731cc65d9de8398683282`](https://github.com/Antrikshcodes/open-innovation-ps/commit/741b0cf200d2b1e7e4c731cc65d9de8398683282) | `c9b4c38e5c8c24726ba9f4d461456310a7ee9e87` | Handle cancellation at job boundaries and verify retention and compliance arithmetic |
| 35 | [`4e5334418b4365381ca6143bf08516671d11f8f4`](https://github.com/Antrikshcodes/open-innovation-ps/commit/4e5334418b4365381ca6143bf08516671d11f8f4) | `ea63a1af18f9ace9f8299781ab33d6bbffd09b13` | Guide offline operators to local setup without displaying synthetic statistics |
| 36 | [`f1fc2479797f4b28423468fbc651c879b35a41fd`](https://github.com/Antrikshcodes/open-innovation-ps/commit/f1fc2479797f4b28423468fbc651c879b35a41fd) | `d75fc6384e58fd87fa02a95609996998fa0f13b4` | Clean up evidence on failed writes and avoid full-text scans for empty filters |
| 37 | [`38880c59fc3b76ae8a1acdda0aaabc072c07df43`](https://github.com/Antrikshcodes/open-innovation-ps/commit/38880c59fc3b76ae8a1acdda0aaabc072c07df43) | `d0d896d0b4e1886c2cbbd208849ebc6d5c1cb95e` | Automate macOS environment setup and verified checkpoint installation |
| 38 | [`6f08b257607cb9da7c33dbe9d4944b7254467e97`](https://github.com/Antrikshcodes/open-innovation-ps/commit/6f08b257607cb9da7c33dbe9d4944b7254467e97) | `cb44889283045c6d8656b53898788f6436c306f8` | Launch and stop both loopback services from one Mac terminal |
| 39 | [`c00d62a18430d5bc9178675d569c8a9ddbb296f3`](https://github.com/Antrikshcodes/open-innovation-ps/commit/c00d62a18430d5bc9178675d569c8a9ddbb296f3) | `062b7f7eddace6269747441ede15cc59adcead95` | Explain single-terminal startup and repeat launches alongside manual setup |
| 40 | [`5b370a94a3573bfeeda792564e11f2d9937c9f41`](https://github.com/Antrikshcodes/open-innovation-ps/commit/5b370a94a3573bfeeda792564e11f2d9937c9f41) | `33045515bbb78e5a669e639d89e9767aa95d5813` | Contain responsive chart canvases while changing viewport size |
| 41 | [`4c7a559b33e620d15a541ade3c71921ab8bb3802`](https://github.com/Antrikshcodes/open-innovation-ps/commit/4c7a559b33e620d15a541ade3c71921ab8bb3802) | `dc65f33725895e0eea3d3ef8fde983f7dd343c9a` | Measure settled mobile layout and report overflowing components on regressions |
| 42 | [`bbba2f62a40310d13307dea4443041c394457c25`](https://github.com/Antrikshcodes/open-innovation-ps/commit/bbba2f62a40310d13307dea4443041c394457c25) | `232528ca85911cbfb3167b39b5d7c0024f223252` | Provide a timed hackathon walkthrough, isolated data setup and troubleshooting guide |

## Verification

[GitHub Actions run 50827235977](https://github.com/Antrikshcodes/open-innovation-ps/actions/runs/50827235977) verified the application at commit `4c7a559`. The subsequent commits add documentation.

- 25 Python tests passed on Linux, including loading the SHA-256 verified checkpoint and running CPU inference.
- The clean dependency install, ESLint, TypeScript and production Next.js build passed.
- Playwright checked overview widths of 1440, 1024 and 390 pixels, virtual webcam registration and monitoring, generated AVI upload, review of a test record, analytics filtering and settings connectivity.
- The local Mac checks passed with the real checkpoint test skipped because the model host was inaccessible from the local command environment.
- These checks cover software operation. A physical webcam, Apple MPS throughput and accuracy on labelled construction footage still require evaluation.

See the [setup guide](../README.md), [demo walkthrough](DEMO.md), [API contracts](API.md) and [model notes](MODEL.md).

## File inventory

This report accompanies the 55 files below. Generated dependencies, data, evidence and model files are excluded.

- [`.env.example`](../.env.example)
- [`.github/workflows/verify.yml`](../.github/workflows/verify.yml)
- [`.gitignore`](../.gitignore)
- [`README.md`](../README.md)
- [`backend/app/__init__.py`](../backend/app/__init__.py)
- [`backend/app/api/__init__.py`](../backend/app/api/__init__.py)
- [`backend/app/api/routes.py`](../backend/app/api/routes.py)
- [`backend/app/config.py`](../backend/app/config.py)
- [`backend/app/detection/__init__.py`](../backend/app/detection/__init__.py)
- [`backend/app/detection/model.py`](../backend/app/detection/model.py)
- [`backend/app/detection/pipeline.py`](../backend/app/detection/pipeline.py)
- [`backend/app/detection/tracking.py`](../backend/app/detection/tracking.py)
- [`backend/app/main.py`](../backend/app/main.py)
- [`backend/app/schemas.py`](../backend/app/schemas.py)
- [`backend/app/services/__init__.py`](../backend/app/services/__init__.py)
- [`backend/app/services/media.py`](../backend/app/services/media.py)
- [`backend/app/storage/__init__.py`](../backend/app/storage/__init__.py)
- [`backend/app/storage/repository.py`](../backend/app/storage/repository.py)
- [`backend/download_model.py`](../backend/download_model.py)
- [`backend/pytest.ini`](../backend/pytest.ini)
- [`backend/requirements.txt`](../backend/requirements.txt)
- [`backend/tests/browser_smoke.py`](../backend/tests/browser_smoke.py)
- [`backend/tests/test_system.py`](../backend/tests/test_system.py)
- [`docs/API.md`](../docs/API.md)
- [`docs/DEMO.md`](../docs/DEMO.md)
- [`docs/MODEL.md`](../docs/MODEL.md)
- [`frontend/app/analytics/page.tsx`](../frontend/app/analytics/page.tsx)
- [`frontend/app/cameras/page.tsx`](../frontend/app/cameras/page.tsx)
- [`frontend/app/globals.css`](../frontend/app/globals.css)
- [`frontend/app/icon.svg`](../frontend/app/icon.svg)
- [`frontend/app/incidents/page.tsx`](../frontend/app/incidents/page.tsx)
- [`frontend/app/layout.tsx`](../frontend/app/layout.tsx)
- [`frontend/app/monitor/page.tsx`](../frontend/app/monitor/page.tsx)
- [`frontend/app/page.tsx`](../frontend/app/page.tsx)
- [`frontend/app/settings/page.tsx`](../frontend/app/settings/page.tsx)
- [`frontend/components.json`](../frontend/components.json)
- [`frontend/components/blueprint.tsx`](../frontend/components/blueprint.tsx)
- [`frontend/components/charts.tsx`](../frontend/components/charts.tsx)
- [`frontend/components/common.tsx`](../frontend/components/common.tsx)
- [`frontend/components/incident-detail.tsx`](../frontend/components/incident-detail.tsx)
- [`frontend/components/monitor.tsx`](../frontend/components/monitor.tsx)
- [`frontend/components/overview.tsx`](../frontend/components/overview.tsx)
- [`frontend/components/shell.tsx`](../frontend/components/shell.tsx)
- [`frontend/components/ui/button.tsx`](../frontend/components/ui/button.tsx)
- [`frontend/components/ui/dialog.tsx`](../frontend/components/ui/dialog.tsx)
- [`frontend/eslint.config.mjs`](../frontend/eslint.config.mjs)
- [`frontend/lib/api.ts`](../frontend/lib/api.ts)
- [`frontend/lib/utils.ts`](../frontend/lib/utils.ts)
- [`frontend/next.config.ts`](../frontend/next.config.ts)
- [`frontend/package-lock.json`](../frontend/package-lock.json)
- [`frontend/package.json`](../frontend/package.json)
- [`frontend/postcss.config.mjs`](../frontend/postcss.config.mjs)
- [`frontend/tsconfig.json`](../frontend/tsconfig.json)
- [`scripts/setup.sh`](../scripts/setup.sh)
- [`scripts/start.sh`](../scripts/start.sh)
