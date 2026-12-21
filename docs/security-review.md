# Security review for the judge demonstration

## Deployment decision

Use one trusted presenter on loopback. Keep the API and console off the public internet. Local mode has no login and any program on the same machine may be able to query or change data. A rehearsal uses a separate directory and ports. It still stores evidence on disk.

This was a source review with automated checks of the project's own behavior. No external deployment or penetration test was involved.

## Findings and disposition

| Boundary | What changed or was verified | Remaining work |
| --- | --- | --- |
| Input files | The upload handler checks suffix, MIME family, container header, length and client name. It discards client paths and rejects control and format characters. A generated temporary name is independent of the display name. One reserved job stages footage away from the API event loop. Storage failure returns 507 and releases the slot | Use trusted footage. Container checks cannot establish codec safety. Multipart parsing happens before job admission. Isolate decoding and enforce upstream limits before accepting external uploads |
| Media lifecycle | Decoder dimensions, duration, webcam JPEG size and active sessions have bounds. Normal completion, handled failures and cancellation clean up staged files. Evidence survives review | Force quits can leave partial files. No scheduled purge or automatic removal of previous demo folders |
| Browser and HTTP | Trusted hosts, explicit origins, credentialed CORS, request length checks and no-store headers. React renders text and spreadsheet exports guard against formula-prefixed strings. The production UI denies framing and restricts device permissions. The local launcher suppresses Uvicorn access logs | Origin checks cannot authenticate a local process. The current CSP is partial. Application errors and reports may contain private operational information |
| Database | Filters bind values. SQL column construction uses application schemas. The cloud adapter sets the authenticated role and owner claim per transaction. The loader now requires explicit TLS for the database host and suppresses malformed DSN details | Use a dedicated low-privilege role and verify-full with trusted certificates. The require setting alone does not establish server identity |
| Operator access | Server-side random session IDs, HTTP-only strict cookies, owner UUID check, bounded sign-in attempts and expiry. The socket gate checks credentials before forwarding a response and stops on revocation | The browser cookie uses Secure on HTTPS. A started background analysis can outlive a browser session. Staging must exercise expiry during uploads and evidence writes |
| Database and object policies | [SQL ownership rules](../supabase/migrations/001_siteguard.sql) use the authenticated owner for reads and writes. [Storage rules](../supabase/migrations/002_evidence.sql) constrain the bucket and first path component. [Disposable PostgreSQL checks](../backend/tests/test_postgres.py) exercise identities, sample aggregates and object policies using a simulated storage schema | Verify private upload, fetch, deletion, owner mismatch, logout and expiry on a dedicated Supabase staging project. No hosted storage claim follows from local SQL |
| Assistant | Local questions read database facts. Optional external classification sends a typed question and a bounded schema. Free text stays disabled in the demo | Questions can contain sensitive information. Keep the external path disabled until data handling is approved |
| Configuration and dependencies | A tracked-file scan for common token, key and embedded credential patterns found no matches. Only the example environment file is tracked. npm audit, npm audit --omit=dev and pip-audit against the installed Python environment reported no known vulnerabilities during this pass | A pattern check is incomplete. Repeat audits after upgrades and before deployment. Python dependencies use version ranges. Treat checkpoints and downloaded assets as trusted inputs only after provenance and digest checks |

## Before using real recordings

1. Establish who can see footage, where it can be stored and when it must be removed. Obtain the required permissions before collection.
2. Use the [cloud setup guide](CLOUD.md) if operator authentication is required. Keep credentials outside Git and the browser bundle. Validate denial with a second account.
3. Protect the workstation, evidence store, backups and report downloads. Review logs locally before sharing any diagnostic material.
4. Stop monitoring before switching users. Rotate demo storage only when idle. Reset changes the active directory and preserves older data.
5. Keep safety and disciplinary decisions with authorized people. A track number can change and evidence may identify someone.

See [development checks](DEVELOPMENT.md), [limitations](../README.md#known-limits-and-roadmap) and [API details](API.md).
