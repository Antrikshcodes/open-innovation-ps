"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { Radio, X, TriangleAlert } from "lucide-react";
import { API, type Incident, type Active } from "@/lib/api";
import { Button } from "./ui/button";

type Snapshot = {
  type: "snapshot";
  sequence: number;
  workspace: string;
  active: Active[];
  changes: { kind: "created" | "updated"; incident: Incident }[];
};
export function Live({ reviewing }: { reviewing: boolean }) {
  const [state, status] = useState("Connecting");
  const [active, set] = useState<Active[]>([]);
  const [notice, notify] = useState<Incident | null>(null);
  useEffect(() => {
    let workspace: string | undefined;
    let retry = 0,
      wait = 900,
      hide = 0,
      closed = false,
      socket: WebSocket | undefined;
    const refresh = () => window.dispatchEvent(new Event("siteguard:refresh"));
    const connect = () => {
      if (closed) return;
      const ws = new WebSocket(API.replace(/^http/, "ws") + "/ws/events");
      socket = ws;
      let previous = "";
      ws.onmessage = (e) => {
        if (closed) return;
        const data: Snapshot = JSON.parse(e.data);
        if (data.type !== "snapshot") return;
        // A sleeping tab can miss the reset close code. Never mix its old
        // frame, history or assistant answer with a different API lifetime.
        if (workspace && workspace !== data.workspace) {
          window.location.replace("/");
          return;
        }
        workspace = data.workspace;
        status("Connected");
        wait = 900;
        const id = JSON.stringify(data.active);
        if (previous !== id) {
          if (previous && !data.changes.length) {
            const before: Active[] = JSON.parse(previous);
            if (
              before.map((s) => s.id).join() !==
              data.active.map((s) => s.id).join()
            )
              refresh();
          }
          set(data.active);
          previous = id;
        }
        if (data.changes.length) refresh();
        const created = data.changes.filter((c) => c.kind === "created").at(-1);
        if (created) {
          notify(created.incident);
          window.clearTimeout(hide);
          hide = window.setTimeout(() => notify(null), 8500);
        }
      };
      ws.onopen = refresh;
      ws.onclose = (event) => {
        if (closed) return;
        if (event.code === 4001) {
          window.location.replace("/");
          return;
        }
        status("Reconnecting");
        set([]);
        retry = window.setTimeout(connect, wait);
        wait = Math.min(20000, wait * 2);
      };
    };
    connect();
    return () => {
      closed = true;
      clearTimeout(hide);
      clearTimeout(retry);
      socket?.close();
    };
  }, []);
  if (reviewing && notice) {
    const label = "New alert · " + notice.type + " · " + notice.source;
    return (
      <div role="status">
        <Link
          className="live-status review-update"
          href={"/incidents?id=" + notice.id}
          aria-label={label}
          title={label}
          onClick={() => notify(null)}
        >
          <TriangleAlert size={15} />
          <span>New alert</span>
        </Link>
      </div>
    );
  }
  return (
    <>
      <Link
        className={"live-status " + (state === "Connected" ? "online" : "")}
        href="/monitor"
        title={"Live events · " + state}
      >
        <Radio size={15} />
        <span>
          {state === "Connected" && active.length
            ? active.length + " active"
            : state}
        </span>
      </Link>
      {notice && (
        <div className="live-notice" role="status">
          <Link
            href={"/incidents?id=" + notice.id}
            onClick={() => notify(null)}
          >
            <strong>{notice.type}</strong>
            <small>
              {notice.source} · {notice.severity} · Review incident →
            </small>
          </Link>
          <Button
            size="icon"
            variant="ghost"
            aria-label="Dismiss notification"
            onClick={() => notify(null)}
          >
            <X />
          </Button>
        </div>
      )}
    </>
  );
}
export function Sessions({ sessions }: { sessions: Active[] }) {
  if (!sessions.length) return null;
  return (
    <section className="panel list-panel">
      <div className="panel-title row">
        <h2>Monitoring now</h2>
        <Radio size={17} />
      </div>
      {sessions.map((s) => (
        <Link
          className="entry flex-wrap"
          href={"/timeline?session=" + s.id}
          key={s.id}
        >
          <i className="dot green" />
          <div>
            <strong>{s.source}</strong>
            <small>
              Since {new Date(s.started).toLocaleTimeString()} ·{" "}
              {s.id.slice(0, 8)}
            </small>
          </div>
          <span>{s.workers} workers</span>
          <span>{s.machines} machines</span>
          <strong>{s.count} incidents →</strong>
        </Link>
      ))}
    </section>
  );
}
