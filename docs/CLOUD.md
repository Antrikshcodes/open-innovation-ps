# Optional Supabase and language model setup

## Local mode

Start with `SITEGUARD_STORAGE=local`. SQLite and evidence in the configured data directory are the primary store. Browser permissions and local camera IDs are specific to the frontend origin. Use the same host for both services, preferably 127.0.0.1 on ports 3000 and 8000. No sign-in is provided in local mode. Keep both services on loopback.

## Supabase for a single operator

Use a dedicated project. The workstation is bound to one Supabase Auth UUID because the ML process and active session list are shared. Additional Supabase users have no access through this workstation. This is not a multi-tenant public server.

1. Create a Supabase project and an email/password operator in Authentication → Users. Confirm the account and copy its UUID. Disable public signup if unused.
2. Review and run [001_siteguard.sql](../supabase/migrations/001_siteguard.sql), [002_evidence.sql](../supabase/migrations/002_evidence.sql), [003_lookup_indexes.sql](../supabase/migrations/003_lookup_indexes.sql) and [004_timeline.sql](../supabase/migrations/004_timeline.sql) once in SQL Editor, in order. The first creates a private schema, owner columns, indexes and row-level policies referencing `auth.users`. The second creates a private JPEG bucket and policies confined to the signed-in user's folder. The third indexes recent sessions, status and camera lookups. The fourth indexes evidence by owner and session for chronological review. Review existing project policies for broader grants. No bucket should be public.
3. Use a dedicated database login with no superuser, schema ownership or BYPASSRLS privilege. It needs permission to connect to the database and switch to the Supabase `authenticated` role. For example, an administrator can provision a login called `siteguard_backend` with LOGIN NOINHERIT NOSUPERUSER NOBYPASSRLS, grant it membership in `authenticated`, and set its password securely. Keep this credential on the backend. Anyone holding the database login can impersonate a user through the transaction context.
4. Use the project's Connect panel to get a direct or pooler PostgreSQL URL for this dedicated login. URL-encode the password. Supply an explicit host and TLS mode in the URL. Prefer `?sslmode=verify-full` with the project CA. The loader also accepts `verify-ca` and `require`. Without an explicit mode the app refuses cloud startup. When the URL already has query parameters append `&sslmode=verify-full`. The application pool limits itself to five connections and disables prepared statements.
5. Add the following to the repository root `.env`. Never place secrets in frontend configuration. Replace the blank values privately.

```dotenv
SITEGUARD_STORAGE=supabase
SUPABASE_URL=
SUPABASE_PUBLISHABLE_KEY=
SUPABASE_DB_URL=
SITEGUARD_OPERATOR_ID=
```

Use the HTTPS project URL and the `sb_publishable_` key. No service-role key is needed. Restart both services. Sign in using the operator email and password on the dashboard. Check Settings for the active store. Register a test camera and verify data after restarting. Use a consented test clip to check private evidence access. Do not send credentials in chat.

### Data boundary

The FastAPI sign-in endpoint exchanges the password directly with Supabase Auth. The server checks the returned UUID against the configured operator. The browser receives a random, short-lived HttpOnly, SameSite Strict session cookie. It is Secure on HTTPS. The access token stays in process memory. Restarting the backend or reaching token expiry (at most one hour) requires signing in again. Sign-out clears the workstation session and revokes access through its cookie. Accepted video work may continue after logout.

All cloud database transactions switch to the authenticated role and set the verified operator identity in the transaction. Postgres RLS enforces row ownership. Private Storage uses the user JWT, with JPEGs under the operator UUID. The evidence endpoint proxies authenticated downloads. No JWT appears in an image URL. Profiles, reports, samples, sessions and reviews are separate from local data. There is no automatic import or bidirectional sync. Temporary video files and the running job queue remain on the workstation.

Selecting Supabase with missing or partial credentials stops startup. A live cloud failure returns an error instead of silently writing into another database. To explicitly switch back, stop both services, select local mode and restart. Keep the database URL, operator ID and project keys out of logs and source control.

## Optional free-text assistant

Add `OPENAI_API_KEY` and, optionally, `SITEGUARD_LLM_MODEL` to the root environment. Default model is `gpt-4.1-mini`. Choose a model available to the account that supports structured Responses API output. Restart FastAPI. Use an account with usage limits set appropriately. Free-text requests may incur provider charges.

Suggested questions always use the local query code with fixed intents. For typed questions the server sends the question and a fixed classification schema with storage disabled. It does not send the incident database, review notes, contact details or images. Do not type sensitive information into questions. The model chooses a topic and UTC period. SiteGuard computes all numbers and references from the configured database. Follow-up questions must stand alone. Classifier errors are possible, so check the period and linked reports. Unsupported questions, provider failures and empty data receive distinct responses.

## References

- [Supabase row-level security](https://supabase.com/docs/guides/database/postgres/row-level-security)
- [Storage access control](https://supabase.com/docs/guides/storage/security/access-control)
- [Supabase password authentication](https://supabase.com/docs/guides/auth/passwords)
- [Structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs)
