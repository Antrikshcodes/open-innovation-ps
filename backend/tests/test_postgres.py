"""Only run inside a disposable pg_virtualenv. No external database credentials."""

import os
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

import pytest


@pytest.mark.skipif(
    os.getenv("SITEGUARD_TEST_PG") != "disposable",
    reason="Requires disposable PostgreSQL",
)
def test_cloud_sql(tmp_path):
    import psycopg

    from app.schemas import Camera, Incident, Zone
    from app.storage.postgres import PostgresRepository

    # Use a new database inside the CI cluster, never an operator's DSN.
    assert os.environ["PGHOST"] in ("localhost", "127.0.0.1") or os.environ[
        "PGHOST"
    ].startswith("/")
    name = "sg_test_" + uuid4().hex
    with psycopg.connect("", autocommit=True) as db:
        db.execute("create database " + name)
    users = [str(uuid4()), str(uuid4())]
    with psycopg.connect(dbname=name, autocommit=True) as db:
        db.execute("""
        create role authenticated;
        create role anon;
        create schema auth;
        create table auth.users(id uuid primary key);
        create function auth.uid() returns uuid language sql stable as $$ select current_setting('request.jwt.claim.sub',true)::uuid $$;
        grant usage on schema auth to authenticated;
        create schema storage;
        create table storage.buckets(id text primary key,name text,public boolean,file_size_limit bigint,allowed_mime_types text[]);
        create table storage.objects(bucket_id text,name text);
        alter table storage.objects enable row level security;
        grant usage on schema storage to authenticated;
        grant insert,select,delete on storage.objects to authenticated;
        create function storage.foldername(text) returns text[] language sql as $$ select string_to_array($1,'/') $$;
        """)
        for uid in users:
            db.execute("INSERT INTO auth.users VALUES (%s)", (uid,))
        for sql in sorted(
            (Path(__file__).resolve().parents[2] / "supabase" / "migrations").glob(
                "*.sql"
            )
        ):
            db.execute(sql.read_text())
        assert (
            db.execute(
                "select count(*) from pg_policies where schemaname='storage'"
            ).fetchone()[0]
            == 3
        )
        assert db.execute(
            "SELECT public FROM storage.buckets WHERE id='siteguard-evidence'"
        ).fetchone() == (False,)

        # Exercise the policies as a non-owner, including two independent identities.
        for uid in users:
            with db.transaction():
                db.execute("SET LOCAL ROLE authenticated")
                db.execute("SELECT set_config('request.jwt.claim.sub',%s,true)", (uid,))
                db.execute(
                    "INSERT INTO storage.objects VALUES ('siteguard-evidence', %s)",
                    (uid + "/sample.jpg",),
                )
                assert db.execute("SELECT name FROM storage.objects").fetchall() == [
                    (uid + "/sample.jpg",)
                ]
        with db.transaction():
            db.execute("SET LOCAL ROLE authenticated")
            db.execute("SELECT set_config('request.jwt.claim.sub',%s,true)", (users[1],))
            assert db.execute(
                "DELETE FROM storage.objects WHERE name=%s", (users[0] + "/sample.jpg",)
            ).rowcount == 0
            with pytest.raises(psycopg.errors.InsufficientPrivilege), db.transaction():
                db.execute(
                    "INSERT INTO storage.objects VALUES ('siteguard-evidence', %s)",
                    (users[0] + "/second.jpg",),
                )
            assert db.execute("DELETE FROM storage.objects").rowcount == 1
    repos = [
        PostgresRepository(
            tmp_path,
            SimpleNamespace(config=SimpleNamespace(dsn="dbname=" + name, owner=uid)),
        )
        for uid in users
    ]
    a, b = repos
    try:
        c = a.register(Camera(name="North", location="Site", device_id="test"))
        a.save_zone(
            Zone(name="Tower", camera_id=c["id"], points=[(0, 0), (1, 0), (1, 1)])
        )
        assert len(a.zones()) == 1 and not b.zones() and not b.cameras()
        r = a.add(
            Incident(
                type="Restricted zone entry",
                source="North",
                confidence=0.8,
                severity="High",
                description="test",
            )
        )
        assert not b.get(r["id"])
        assert b.review(r["id"], "Dismissed") is None
        assert a.search("north")["total"] == 1
        assert a.review(r["id"], "Reviewed")["reviews"][0]["status"] == "Reviewed"
        from app.storage.repository import now

        a.start_session(
            {"id": "shift", "camera": "default", "source": "North", "started": now()}
        )
        with a.connection() as db:
            db.execute(
                "UPDATE incidents SET session_id=?,evidence=? WHERE id=?",
                ("shift", "/api/incidents/test/evidence", r["id"]),
            )
        timeline = a.timeline("shift")
        assert timeline["items"][0]["id"] == r["id"]
        assert (
            timeline["summary"]["pending"] == 0
            and not a.timeline("shift", open_only=True)["items"]
        )
        assert b.timeline("shift") is None
        a.observe(2, 1, 0)
        a.observe(1, 0, 1)
        assert a.stats(7)["compliance"] == 75
        assert a.assessed("2000-01-01", "2999-01-01") == (3, 1)
        assert b.assessed("2000-01-01", "2999-01-01") == (0, 0)
        assert b.stats(7)["total"] == 0
        assert a.remove(c["id"]) and not a.zones()
    finally:
        for repo in repos:
            repo.pool.close()
