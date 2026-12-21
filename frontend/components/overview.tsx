"use client";
import Loading from "@/app/loading";
import { useState } from "react";
import Link from "next/link";
import {
  Users,
  Video,
  ShieldCheck,
  TriangleAlert,
  ArrowUpRight,
  Cctv,
  Upload,
  Plus,
  Radio,
  History,
  ArrowRight,
  ShieldQuestion,
  ScanLine,
  Play,
  HardHat,
  type LucideIcon,
} from "lucide-react";
import { useData, dateTime, type Stats } from "@/lib/api";
import { useSystem } from "./shell";
import { Button } from "./ui/button";
import { PanelTitle, Heading, Empty, ErrorBox, Badge } from "./common";
import { Sessions } from "./live";
import { Blueprint } from "./blueprint";
import { Breakdown } from "./breakdown";
import { Charts, Range } from "./charts";

function Tile({
  icon: Icon,
  title,
  value,
  note,
  tone,
}: {
  icon: LucideIcon;
  title: string;
  value: string | number;
  note: string;
  tone: string;
}) {
  return (
    <section className="panel tile">
      <div className="row">
        <h3>{title}</h3>
        <div className={"tile-icon " + tone}>
          <Icon size={19} />
        </div>
      </div>
      <strong>{value}</strong>
      <small>{note}</small>
    </section>
  );
}
function More({ href, children }: { href: string; children: React.ReactNode }) {
  return (
    <Link className="more" href={href}>
      {children}
      <ArrowRight size={14} />
    </Link>
  );
}

export default function Overview({
  analytics = false,
}: {
  analytics?: boolean;
}) {
  const [days, range] = useState(7);
  const { interval, health } = useSystem();
  const [end, chooseEnd] = useState("");
  const installed =
    health?.model.state === "installed" || health?.model.state === "ready";
  const {
    data: s,
    error,
    reload,
  } = useData<Stats>(
    "/api/dashboard/stats?days=" + days + (end ? "&end=" + end : ""),
    interval,
  );
  const rate = s?.compliance != null ? s.compliance + "%" : "—";
  return (
    <>
      {analytics ? (
        <Heading
          title="Analytics"
          subtitle="Review incident patterns and PPE observations by UTC day."
        >
          <label className="inline">
            Through
            <input
              aria-label="Analysis end date (UTC)"
              type="date"
              max={new Date().toISOString().slice(0, 10)}
              value={end || new Date().toISOString().slice(0, 10)}
              onChange={(e) => chooseEnd(e.target.value)}
            />
          </label>
          <Range days={days} set={range} />
          {end && (
            <Button variant="outline" onClick={() => chooseEnd("")}>
              Today
            </Button>
          )}
        </Heading>
      ) : (
        <Heading
          title="Safety overview"
          subtitle="Find missed risks in site footage, inspect the evidence and record your response."
        >
          <Button asChild variant="outline">
            <Link href="/monitor?mode=upload">
              <Upload />
              Upload video
            </Link>
          </Button>
          <Button asChild>
            <Link href="/monitor">
              <Play size={16} fill="currentColor" />
              Live monitoring
            </Link>
          </Button>
        </Heading>
      )}
      <ErrorBox error={error} retry={reload} />
      {!s && !error && <Loading />}
      {error && (
        <section className="scene">
          <Blueprint />
          <div className="scene-content">
            <div className="eyebrow">
              <Radio size={16} /> Local workspace
            </div>
            <h2>Waiting for the API</h2>
            <p>
              Start the local server to load camera status, incident history and
              safety trends.
            </p>
            <Button variant="outline" asChild>
              <Link href="/settings">
                View setup <ArrowRight />
              </Link>
            </Button>
          </div>
        </section>
      )}
      {s && (
        <div className="stack">
          {!analytics && health?.demo && (
            <section className="demo-guide panel">
              <div>
                <div className="eyebrow">Local demo</div>
                <h2>From footage to a reviewed incident</h2>
                <small>
                  This run is isolated. Restart demo mode for a fresh workspace.
                </small>
              </div>
              <div className="actions">
                {[
                  ["/zones", "Set a boundary"],
                  ["/monitor?mode=upload", "Analyze clip"],
                  ["/timeline", "Review evidence"],
                  ["/analytics", "See trends"],
                ].map(([href, label], i) => (
                  <Link key={href} href={href}>
                    <b>{i + 1}</b>
                    {label}
                  </Link>
                ))}
              </div>
            </section>
          )}
          {!analytics && <Sessions sessions={s.active || []} />}
          <div className="tiles">
            {analytics ? (
              <>
                <Tile
                  icon={ScanLine}
                  tone="blue"
                  title="Assessed observations"
                  value={s.compliant + s.violation}
                  note="Worker samples with a decision"
                />
                <Tile
                  icon={ShieldQuestion}
                  tone="slate"
                  title="Uncertain"
                  value={s.uncertain}
                  note="Excluded from compliance"
                />
                <Tile
                  icon={TriangleAlert}
                  tone="orange"
                  title="Incidents"
                  value={Object.values(s.distribution).reduce(
                    (a, b) => a + b,
                    0,
                  )}
                  note="Excludes dismissed reports"
                />
              </>
            ) : (
              <>
                <Tile
                  icon={Users}
                  tone="blue"
                  title="Workers monitored"
                  value={s.workers}
                  note="In active sessions"
                />
                <Tile
                  icon={Video}
                  tone="slate"
                  title="Active sessions"
                  value={s.sessions}
                  note={
                    s.sessions ? "Monitoring in progress" : "No active sessions"
                  }
                />
                <Tile
                  icon={TriangleAlert}
                  tone="orange"
                  title="Total incidents"
                  value={s.total}
                  note={s.pending + " awaiting review"}
                />
              </>
            )}
            <Tile
              icon={ShieldCheck}
              tone="green"
              title="PPE compliance"
              value={rate}
              note={
                s.compliance == null
                  ? "No assessed observations"
                  : (s.compliant + s.violation).toLocaleString() +
                    " of " +
                    (s.compliant + s.violation + s.uncertain).toLocaleString() +
                    " assessed · " +
                    days +
                    "d"
              }
            />
          </div>
          {!analytics && (
            <div className="split">
              <section className="scene">
                <Blueprint />
                <div className="scene-content">
                  <div className="eyebrow">
                    <Radio size={16} /> Monitoring station
                  </div>
                  <h2>
                    {s.sessions
                      ? s.sessions +
                        " active session" +
                        (s.sessions === 1 ? "" : "s")
                      : installed
                        ? "Ready to monitor"
                        : "Check model setup"}
                  </h2>
                  <p>
                    {s.sessions
                      ? "Open the monitor to see this tab’s current feed."
                      : !installed
                        ? "Open Settings to check the connection and PPE checkpoint before monitoring."
                        : "Start a webcam stream or upload site footage to check helmets and safety vests."}
                  </p>
                  <Button variant="outline" asChild>
                    <Link
                      href={
                        s.sessions
                          ? "/monitor"
                          : !installed
                            ? "/settings"
                            : s.cameras.length
                              ? "/monitor"
                              : "/cameras?setup=1"
                      }
                    >
                      {s.sessions ? (
                        <ScanLine />
                      ) : s.cameras.length ? (
                        <Video />
                      ) : (
                        <Plus />
                      )}
                      {s.sessions
                        ? "View monitor"
                        : !installed
                          ? "Open settings"
                          : s.cameras.length
                            ? "Select camera"
                            : "Add camera"}
                    </Link>
                  </Button>
                </div>
              </section>
              <section className="panel list-panel">
                <PanelTitle title="Recent incidents">
                  <More href="/incidents">View all</More>
                </PanelTitle>
                {!s.recent.length ? (
                  <Empty
                    icon={ShieldCheck}
                    title="No incidents recorded"
                    body="New safety alerts will appear here."
                  />
                ) : (
                  s.recent.slice(0, 3).map((i) => (
                    <Link
                      key={i.id}
                      className="entry"
                      href={"/incidents?id=" + i.id}
                    >
                      <HardHat size={18} />
                      <div>
                        <strong>{i.type}</strong>
                        <small>
                          {i.source} · {dateTime(i.timestamp)}
                        </small>
                      </div>
                      <Badge value={i.status} />
                      <ArrowUpRight size={15} />
                    </Link>
                  ))
                )}
              </section>
            </div>
          )}
          <Charts s={s} full={analytics} />
          {analytics && <Breakdown days={days} end={end} />}
          {analytics ? (
            <section className="panel padded">
              <h2>How to read these numbers</h2>
              <p className="muted">
                Compliance is the share of assessed worker samples with both
                items detected. Each worker can contribute multiple samples.
                Uncertain observations are excluded. Incident charts count all
                non-dismissed reports by analysis date, including manual
                entries. Reviews do not change raw observations.
              </p>
            </section>
          ) : (
            <div className="split">
              <section className="panel list-panel">
                <PanelTitle title="Activity feed" />
                {!s.events.length ? (
                  <Empty
                    icon={History}
                    title="No activity yet"
                    body="Sessions, camera changes and reviews will appear here."
                  />
                ) : (
                  s.events.map((e, i) => (
                    <div className="entry" key={i}>
                      <History size={16} />
                      <div>{e.message}</div>
                      <small>{dateTime(e.timestamp)}</small>
                    </div>
                  ))
                )}
              </section>
              <section className="panel list-panel">
                <PanelTitle title="Camera status">
                  <More href="/cameras">Manage</More>
                </PanelTitle>
                {!s.cameras.length ? (
                  <Empty
                    icon={Cctv}
                    title="No cameras added"
                    body="Register a webcam to see its monitoring status."
                  />
                ) : (
                  s.cameras.map((c) => (
                    <div className="entry" key={c.id}>
                      <Cctv size={17} />
                      <div>
                        <strong>{c.name}</strong>
                        <small>{c.location}</small>
                      </div>
                      <Badge value={c.status} />
                    </div>
                  ))
                )}
              </section>
            </div>
          )}
        </div>
      )}
    </>
  );
}
