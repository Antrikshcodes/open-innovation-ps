# SiteGuard AI · Phase 2 delivery

This release extends the original six pages with Restricted zones, Reports and Safety assistant. The local path works without cloud keys. The workstation supports one optional Supabase operator. This report covers the changes since [the Phase 1 handoff](https://github.com/Antrikshcodes/open-innovation-ps/commit/a1afdca8609b37b5a3441f853444c4c589a615b0).

## Verification

[GitHub Actions run 50832846011](https://github.com/Antrikshcodes/open-innovation-ps/actions/runs/50832846011) passed on the application at [075ee205](https://github.com/Antrikshcodes/open-innovation-ps/commit/075ee205c763c31e34d4e9541c447978d3bab279). The remaining changes are documentation.

| Area | Result |
| --- | --- |
| Python and OpenCV | 51 passed, including a verified real YOLO checkpoint on CPU. One PostgreSQL test deferred to the next step |
| Disposable PostgreSQL | 1 passed. Applied both SQL migrations and checked row isolation, persistence, queries and aggregation with two simulated Auth identities |
| Frontend | Clean npm install, ESLint, strict TypeScript and production Next.js build passed |
| Browser | Overview widths 1440, 1024 and 390. Registered virtual webcam, streamed frames, processed generated AVI footage, reviewed a test incident, exercised analytics and settings, drew and edited a persisted polygon, exported PDF and CSV, followed a local answer reference and resolved a record |
| Providers | Mock HTTP tests for Supabase Auth and private image reads, and mocked classification responses for the LLM. No live tenant or provider account was used |

Camera sessions, machinery proximity and polygon episodes were tested with controlled detections. No real-site precision, recall, physical distance, MPS performance or production readiness is implied. Physical camera permissions and performance must be checked on the target Mac.

## Run a fresh checkout

```bash
git clone https://github.com/Antrikshcodes/open-innovation-ps.git siteguard-phase2
cd siteguard-phase2
bash scripts/setup.sh
bash scripts/start.sh
```

Use Node 22 or 24 and uv. Open [the console](http://127.0.0.1:3000). Existing SQLite installations migrate additively. A new checkout does not automatically move evidence or settings from another directory. Keep prior local data private and backed up.

## Design and next work

- [Architecture](ARCHITECTURE.md) covers normalized polygons, motion-based matching, machine tracking, evidence, alert suppression and real-time events.
- [Cloud guide](CLOUD.md) covers the environment, policies, sign-in, private Storage and optional LLM configuration.
- [API contracts](API.md), [model notes](MODEL.md) and [demo guide](DEMO.md) describe the controls, limitations and evaluation sequence.
- Prioritize a staging Supabase and LLM trial, labelled field validation and MPS profiling. Add camera-specific calibration, team permissions, retention automation and a durable worker queue before scaling.

## Commit ledger

These 27 development and documentation commits precede this ledger. The final report commit is visible in [the file history](https://github.com/Antrikshcodes/open-innovation-ps/commits/main/docs/PHASE-2.md). The Mac development snapshots and GitHub commits have different IDs because publication used the GitHub API. The final worker-motion change was reapplied after the workstation disconnected and passed CI. Later changes were made directly on GitHub.

| # | GitHub commit | Local snapshot | Description |
| ---: | --- | --- | --- |
| 1 | [`bca28a8b0ccad21f5bd706b88d9b61ba61744fe5`](https://github.com/Antrikshcodes/open-innovation-ps/commit/bca28a8b0ccad21f5bd706b88d9b61ba61744fe5) | `ae6fb8852d08714024d82da1b82dabbee1f9add9` | Validate normalized polygons and test inclusive point-in-polygon geometry |
| 2 | [`b5a890a691c17f1d8934b650b390e50f15579fd5`](https://github.com/Antrikshcodes/open-innovation-ps/commit/b5a890a691c17f1d8934b650b390e50f15579fd5) | `d6da681171e745754ee4ef45bbdf66bb1b789dcb` | Persist multiple zones per camera and expose validated create, update and delete routes |
| 3 | [`e873e6b71b43849c6aa5361e377bbeb09c5973c7`](https://github.com/Antrikshcodes/open-innovation-ps/commit/e873e6b71b43849c6aa5361e377bbeb09c5973c7) | `cfd9c95767f728ce453a9ba15ff317725c380c21` | Migrate existing incident records and audit acknowledgment, resolution and reopening |
| 4 | [`0bd5f8e0894bcc5190a004cf5ca7f0a731e6b229`](https://github.com/Antrikshcodes/open-innovation-ps/commit/0bd5f8e0894bcc5190a004cf5ca7f0a731e6b229) | `791eecd5711037333e0783d6b633948f05140edc` | Associate supported machinery and suppress repeated zone and proximity alerts per track |
| 5 | [`cd8f6a2611be64609b6d035e9ad3b9a6823e4f26`](https://github.com/Antrikshcodes/open-innovation-ps/commit/cd8f6a2611be64609b6d035e9ad3b9a6823e4f26) | `293f913e18ea4ae1e1866ad62e8389ed2d1995a3` | Connect visual risk overlays, session history and linked evidence to webcam and upload pipelines |
| 6 | [`883349eef84e1e0464cdc16d9afd78344f59ccd6`](https://github.com/Antrikshcodes/open-innovation-ps/commit/883349eef84e1e0464cdc16d9afd78344f59ccd6) | `438d08a353dc1a6fe0a44dfbd5f478977e194436` | Aggregate persisted camera, severity, zone and daily or weekly incident trends |
| 7 | [`4dc8f7aca57716ce42f483d3b7ace1efcef8bd89`](https://github.com/Antrikshcodes/open-innovation-ps/commit/4dc8f7aca57716ce42f483d3b7ace1efcef8bd89) | `04860320fea348e827ed9fa71e1e9596215e31e8` | Generate scoped CSV and paginated PDF reports with evidence references and export history |
| 8 | [`c8ec1a72d3699190fac2a30cd6261bcb2734e2b6`](https://github.com/Antrikshcodes/open-innovation-ps/commit/c8ec1a72d3699190fac2a30cd6261bcb2734e2b6) | `8fb490bc25aca29f59ddb4f7b4f710377366f2a2` | Route assistant questions through strict LLM intents and compute referenced answers from stored data |
| 9 | [`122e0ebf92c4dc5d073e19b3838302849692567f`](https://github.com/Antrikshcodes/open-innovation-ps/commit/122e0ebf92c4dc5d073e19b3838302849692567f) | `962878695600e42bdc690dba645b228dcdc82c03` | Stream active sessions and bounded incident event deltas to dashboard clients |
| 10 | [`9365b810cdfc3abe9f74475d152058722cda0010`](https://github.com/Antrikshcodes/open-innovation-ps/commit/9365b810cdfc3abe9f74475d152058722cda0010) | `154698920ca025077002b34caa20f402ef4e494c` | Add server-side Supabase Auth, operator sessions and private evidence client with access checks |
| 11 | [`8772742a9957e336600251e779204eaab6ca0449`](https://github.com/Antrikshcodes/open-innovation-ps/commit/8772742a9957e336600251e779204eaab6ca0449) | `71d28a8daf9f42326b816b06b9f92508367f23af` | Integrate optional PostgreSQL persistence, RLS migrations, private Storage and authenticated API access |
| 12 | [`9f098376eabdb8718483042afb0244f03df52608`](https://github.com/Antrikshcodes/open-innovation-ps/commit/9f098376eabdb8718483042afb0244f03df52608) | `bf86d3c232b869b35387ade452e0308703810b1f` | Exercise both Supabase migrations and tenant isolation against disposable PostgreSQL in CI |
| 13 | [`8d5986557db8ef706bcfb87c02ed498fc1f5a39f`](https://github.com/Antrikshcodes/open-innovation-ps/commit/8d5986557db8ef706bcfb87c02ed498fc1f5a39f) | `14a879cb53b0f4903ad63d4c0fc0942f494d700b` | Build polygon editing with local video scrubbing, webcam capture and keyboard coordinates |
| 14 | [`191a20c54464fc1f1a0682ba33eeb8ad5594d764`](https://github.com/Antrikshcodes/open-innovation-ps/commit/191a20c54464fc1f1a0682ba33eeb8ad5594d764) | `794c93db492561436a9b292099f3164bb796f9f9` | Pass zone profiles and visual thresholds to monitoring and surface machinery and session results |
| 15 | [`cc0d7ce2c3576144d7798302e7acc77975ab2b41`](https://github.com/Antrikshcodes/open-innovation-ps/commit/cc0d7ce2c3576144d7798302e7acc77975ab2b41) | `58ab86ad8eaf479c066ba31d917b5032f7ab3597` | Gate cloud workspaces with operator login, expiry detection and session logout |
| 16 | [`1e957ecb840a1cd6ec6a4c1d3958e18f6eb30564`](https://github.com/Antrikshcodes/open-innovation-ps/commit/1e957ecb840a1cd6ec6a4c1d3958e18f6eb30564) | `5623b98cdfe264eac24d483a68ba8dfaddf0cf03` | Reconnect dashboard events and surface live incident notifications and session counters |
| 17 | [`e04035b67a05dfed64a43442f3ac4d3c3e199198`](https://github.com/Antrikshcodes/open-innovation-ps/commit/e04035b67a05dfed64a43442f3ac4d3c3e199198) | `510b3e40aae2d6794d79e88ba59f2a13738e7172` | Extend incident triage with session groups, zone filters, review notes and resolution history |
| 18 | [`5f6496be669b642e8f4c7addc0113af4a249e8f2`](https://github.com/Antrikshcodes/open-innovation-ps/commit/5f6496be669b642e8f4c7addc0113af4a249e8f2) | `962d36ce33dcb6d11726b47d1389419f039304a4` | Visualize daily and weekly equipment trends, source rankings, risk categories and review progress |
| 19 | [`14324c9267a74db601f548e37f54a9dabb5ede0d`](https://github.com/Antrikshcodes/open-innovation-ps/commit/14324c9267a74db601f548e37f54a9dabb5ede0d) | `d17394995fb1fe09a964a3ebc2128b87c7b813bf` | Add scoped report previews, CSV and PDF downloads and recent export history |
| 20 | [`b0753a0645b1ebdeb88995324e181586e27caac2`](https://github.com/Antrikshcodes/open-innovation-ps/commit/b0753a0645b1ebdeb88995324e181586e27caac2) | `66a65efa91a528d6231dcd64c395d9821b0b48a9` | Offer local preset data questions without sending prompts or requiring an API key |
| 21 | [`7e65f67fa951308411a164b2fea95cf74029677e`](https://github.com/Antrikshcodes/open-innovation-ps/commit/7e65f67fa951308411a164b2fea95cf74029677e) | `d44e82974e51986d640f136b06639a81c4945e1b` | Connect the safety assistant conversation, local suggestions and linked incident sources |
| 22 | [`e938d07202e5773074947c8020c9591dc105e063`](https://github.com/Antrikshcodes/open-innovation-ps/commit/e938d07202e5773074947c8020c9591dc105e063) | `c92a048745a766235764b71372ef445b6a128d84` | Expand mobile browser coverage to polygon edits, both downloads, cited answers and incident resolution |
| 23 | [`986e2fbc7bf7bb0ff8804261e62c5304e64d10df`](https://github.com/Antrikshcodes/open-innovation-ps/commit/986e2fbc7bf7bb0ff8804261e62c5304e64d10df) | `1ec347e` | Predict worker motion across short detection gaps and verify reordered multi-worker tracks |
| 24 | [`075ee205c763c31e34d4e9541c447978d3bab279`](https://github.com/Antrikshcodes/open-innovation-ps/commit/075ee205c763c31e34d4e9541c447978d3bab279) | GitHub only | Permit zone updates from trusted browser origins and cover PUT preflight regression |
| 25 | [`e839d25a5f4e1a47a3d047de8bf1b65e2bf53d6c`](https://github.com/Antrikshcodes/open-innovation-ps/commit/e839d25a5f4e1a47a3d047de8bf1b65e2bf53d6c) | GitHub only | Document the cloud trust boundary, operator setup and end-to-end detection architecture |
| 26 | [`c7caa5c15c4e9b857985756a5798d73ec70d0371`](https://github.com/Antrikshcodes/open-innovation-ps/commit/c7caa5c15c4e9b857985756a5798d73ec70d0371) | GitHub only | Specify zone, session, export, assistant and event contracts and machine class limits |
| 27 | [`a74efb67e20ed3a51a8a78b314dfb783ca071bbf`](https://github.com/Antrikshcodes/open-innovation-ps/commit/a74efb67e20ed3a51a8a78b314dfb783ca071bbf) | GitHub only | Refresh the README and demo walkthrough for nine pages and both persistence modes |

## File inventory

54 files changed, including this report. Model weights, database contents, media, credentials and runtime secrets are excluded.

| Change | File |
| --- | --- |
| Modified | [`.env.example`](../.env.example) |
| Modified | [`.github/workflows/verify.yml`](../.github/workflows/verify.yml) |
| Modified | [`README.md`](../README.md) |
| Created | [`backend/app/api/reports.py`](../backend/app/api/reports.py) |
| Modified | [`backend/app/api/routes.py`](../backend/app/api/routes.py) |
| Created | [`backend/app/api/zones.py`](../backend/app/api/zones.py) |
| Created | [`backend/app/detection/geometry.py`](../backend/app/detection/geometry.py) |
| Modified | [`backend/app/detection/model.py`](../backend/app/detection/model.py) |
| Modified | [`backend/app/detection/pipeline.py`](../backend/app/detection/pipeline.py) |
| Created | [`backend/app/detection/risk.py`](../backend/app/detection/risk.py) |
| Modified | [`backend/app/detection/tracking.py`](../backend/app/detection/tracking.py) |
| Modified | [`backend/app/main.py`](../backend/app/main.py) |
| Modified | [`backend/app/schemas.py`](../backend/app/schemas.py) |
| Created | [`backend/app/services/analytics.py`](../backend/app/services/analytics.py) |
| Created | [`backend/app/services/assistant.py`](../backend/app/services/assistant.py) |
| Created | [`backend/app/services/events.py`](../backend/app/services/events.py) |
| Modified | [`backend/app/services/media.py`](../backend/app/services/media.py) |
| Created | [`backend/app/storage/cloud.py`](../backend/app/storage/cloud.py) |
| Created | [`backend/app/storage/postgres.py`](../backend/app/storage/postgres.py) |
| Modified | [`backend/app/storage/repository.py`](../backend/app/storage/repository.py) |
| Created | [`backend/app/storage/zones.py`](../backend/app/storage/zones.py) |
| Modified | [`backend/requirements.txt`](../backend/requirements.txt) |
| Modified | [`backend/tests/browser_smoke.py`](../backend/tests/browser_smoke.py) |
| Created | [`backend/tests/test_analytics.py`](../backend/tests/test_analytics.py) |
| Created | [`backend/tests/test_assistant.py`](../backend/tests/test_assistant.py) |
| Created | [`backend/tests/test_cloud.py`](../backend/tests/test_cloud.py) |
| Created | [`backend/tests/test_postgres.py`](../backend/tests/test_postgres.py) |
| Created | [`backend/tests/test_risk.py`](../backend/tests/test_risk.py) |
| Modified | [`backend/tests/test_system.py`](../backend/tests/test_system.py) |
| Created | [`backend/tests/test_zones.py`](../backend/tests/test_zones.py) |
| Modified | [`docs/API.md`](../docs/API.md) |
| Created | [`docs/ARCHITECTURE.md`](../docs/ARCHITECTURE.md) |
| Created | [`docs/CLOUD.md`](../docs/CLOUD.md) |
| Modified | [`docs/DEMO.md`](../docs/DEMO.md) |
| Modified | [`docs/MODEL.md`](../docs/MODEL.md) |
| Created | [`frontend/app/assistant/page.tsx`](../frontend/app/assistant/page.tsx) |
| Modified | [`frontend/app/globals.css`](../frontend/app/globals.css) |
| Modified | [`frontend/app/incidents/page.tsx`](../frontend/app/incidents/page.tsx) |
| Modified | [`frontend/app/layout.tsx`](../frontend/app/layout.tsx) |
| Created | [`frontend/app/reports/page.tsx`](../frontend/app/reports/page.tsx) |
| Modified | [`frontend/app/settings/page.tsx`](../frontend/app/settings/page.tsx) |
| Created | [`frontend/app/zones/page.tsx`](../frontend/app/zones/page.tsx) |
| Created | [`frontend/components/auth.tsx`](../frontend/components/auth.tsx) |
| Created | [`frontend/components/breakdown.tsx`](../frontend/components/breakdown.tsx) |
| Modified | [`frontend/components/charts.tsx`](../frontend/components/charts.tsx) |
| Modified | [`frontend/components/incident-detail.tsx`](../frontend/components/incident-detail.tsx) |
| Created | [`frontend/components/live.tsx`](../frontend/components/live.tsx) |
| Modified | [`frontend/components/monitor.tsx`](../frontend/components/monitor.tsx) |
| Modified | [`frontend/components/overview.tsx`](../frontend/components/overview.tsx) |
| Modified | [`frontend/components/shell.tsx`](../frontend/components/shell.tsx) |
| Modified | [`frontend/lib/api.ts`](../frontend/lib/api.ts) |
| Created | [`supabase/migrations/001_siteguard.sql`](../supabase/migrations/001_siteguard.sql) |
| Created | [`supabase/migrations/002_evidence.sql`](../supabase/migrations/002_evidence.sql) |
| Created | [`docs/PHASE-2.md`](../docs/PHASE-2.md) |
