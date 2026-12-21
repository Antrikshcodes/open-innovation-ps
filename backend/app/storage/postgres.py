"""Postgres adapter. Only fixed application SQL is translated. Parameters stay bound."""

import sqlite3
from contextlib import contextmanager

from fastapi import HTTPException

from app.services.events import Events
from app.storage.repository import Repository


class Row:
    def __init__(self, columns, values):
        self.mapping = {
            k: v for k, v in zip(columns, values) if k not in ("owner_id", "rowid")
        }
        self.values = tuple(self.mapping.values())

    def keys(self):
        return self.mapping.keys()

    def __getitem__(self, key):
        return self.values[key] if isinstance(key, int) else self.mapping[key]

    def __iter__(self):
        return iter(self.values)


def row_factory(cursor):
    names = [c.name for c in cursor.description or []]
    return lambda values: Row(names, values)


class Adapter:
    def __init__(self, conn):
        self.conn = conn

    def execute(self, sql, params=()):
        query = (
            sql.replace("?", "%s")
            .replace("instr(", "strpos(")
            .replace("ON CONFLICT(day)", "ON CONFLICT(owner_id,day)")
        )
        for key in ("compliant", "violation", "uncertain"):
            query = query.replace(f"{key}={key}+", f"{key}=samples.{key}+")
        return self.conn.execute(query, params)


class PostgresRepository(Repository):
    def __init__(self, root, cloud):
        from psycopg_pool import ConnectionPool

        self.root = root
        root.mkdir(parents=True, exist_ok=True)
        self.cloud = cloud
        self.events = Events()
        self.pool = ConnectionPool(
            cloud.config.dsn,
            min_size=0,
            max_size=5,
            timeout=10,
            kwargs={
                "prepare_threshold": None,
                "row_factory": row_factory,
                "connect_timeout": 8,
            },
            open=True,
        )

    @contextmanager
    def connection(self):
        import psycopg

        try:
            with self.pool.connection() as conn:
                conn.execute("SET LOCAL ROLE authenticated")
                conn.execute("SET LOCAL search_path = siteguard, pg_catalog")
                conn.execute(
                    "SELECT set_config('request.jwt.claim.sub',%s,true)",
                    (self.cloud.config.owner,),
                )
                yield Adapter(conn)
        except psycopg.errors.UniqueViolation as exc:
            raise sqlite3.IntegrityError("Duplicate item") from exc
        except psycopg.Error as exc:
            raise HTTPException(
                503, "Supabase database unavailable. Check connection and migrations."
            ) from exc

    def write_image(self, key, image):
        self.cloud.evidence(key, "POST", image)

    def discard_image(self, key):
        self.cloud.evidence(key, "DELETE")

    def evidence(self, key):
        item = self.get(key)
        if item and item["evidence"]:
            return self.cloud.evidence(item["id"], "GET")
