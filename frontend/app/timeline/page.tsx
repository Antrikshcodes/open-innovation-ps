"use client";
import { Suspense, useRef, useState, useEffect } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import Link from "next/link";
import Image from "next/image";
import {
  ArrowUpRight,
  ChevronLeft,
  ChevronRight,
  History,
  ScanLine,
  MapPinned,
  ClipboardCheck,
} from "lucide-react";
import { API, dateTime, useData, pct } from "@/lib/api";
import {
  frameLabel,
  type Session,
  type Timeline,
  type Flag,
} from "@/lib/timeline";
import { Button } from "@/components/ui/button";
import { Badge, Heading, ErrorBox, Empty } from "@/components/common";
import { useSystem } from "@/components/shell";
import IncidentDetail from "@/components/incident-detail";
import { Spotlight } from "@/components/spotlight";
import { TimeRail } from "@/components/time-rail";
import Loading from "../loading";

function Evidence({ flag, focus }: { flag: Flag; focus: boolean }) {
  const [size, setSize] = useState<{ width: number; height: number }>();
  const [broken, hide] = useState(false);
  return (
    <div className="time-image">
      {broken ? (
        <p role="alert">
          Evidence unavailable. Check storage access and reload.
        </p>
      ) : (
        <a
          href={API + flag.evidence}
          target="_blank"
          rel="noreferrer"
          title="Open original evidence in a new tab"
        >
          <Image
            crossOrigin="use-credentials"
            unoptimized
            loading="eager"
            width={1280}
            height={720}
            src={API + flag.evidence}
            alt={"Evidence for " + flag.type + " on worker " + flag.worker_id}
            onLoad={({ currentTarget: img }) =>
              setSize({ width: img.naturalWidth, height: img.naturalHeight })
            }
            onError={() => hide(true)}
          />
          {focus && size && flag.bbox && (
            <Spotlight box={flag.bbox} {...size} />
          )}
          <span>
            <ArrowUpRight size={16} />
            Full size
          </span>
        </a>
      )}
    </div>
  );
}

const limit = 60;
function Review({ session, initial }: { session: string; initial: string }) {
  const { interval } = useSystem();
  const [page, move] = useState(0);
  const [focus, highlight] = useState(true);
  const [openOnly, filter] = useState(false);
  const [selection, select] = useState(initial);
  const [dialog, inspect] = useState("");
  const [notice, notify] = useState("");
  const view = useRef<HTMLDivElement>(null);
  const { data, error, reload } = useData<Timeline>(
    "/api/sessions/" +
      encodeURIComponent(session) +
      "/timeline?limit=" +
      limit +
      "&offset=" +
      page * limit +
      "&open_only=" +
      openOnly,
    interval,
  );
  const items = data?.items;
  const index = Math.max(0, items?.findIndex((i) => i.id === selection) ?? 0);
  const flag = items?.[index];
  useEffect(() => {
    if (!flag) return;
    for (const node of view.current?.querySelectorAll<HTMLElement>(
      '[aria-current="true"],[aria-pressed="true"]',
    ) ?? []) {
      const list = node.parentElement!;
      if (list.classList.contains("time-marks"))
        list.scrollLeft =
          node.offsetLeft - list.clientWidth / 2 + node.clientWidth / 2;
      else
        list.scrollTop =
          node.offsetTop - list.clientHeight / 2 + node.clientHeight / 2;
    }
  }, [flag?.id, flag]);
  if (!data)
    return error ? <ErrorBox error={error} retry={reload} /> : <Loading />;
  const { summary: s } = data;
  const total = openOnly ? s.pending : s.total;
  const pick = (i: number) => {
    if (items?.[i]) {
      select(items[i].id);
      notify("");
    }
  };
  const change = (n: number) => {
    select("");
    move(n);
  };
  return (
    <div className="stack">
      <div className="panel time-summary">
        <div>
          <small>Session</small>
          <strong className="truncate" title={data.session.source}>
            {data.session.source}
          </strong>
          <small>
            {dateTime(data.session.started)} ·{" "}
            {data.active
              ? "Live"
              : data.session.ended
                ? "Ended"
                : "Interrupted"}
          </small>
        </div>
        {[
          [s.total, "Alerts"],
          [s.pending, "Open"],
          [s.high_open, "High & open"],
          [s.tracks, "Worker tracks"],
        ].map(([n, k]) => (
          <div key={k}>
            <small>{k}</small>
            <strong>{n}</strong>
          </div>
        ))}
      </div>
      {selection && !items?.some((item) => item.id === selection) && (
        <p role="status" className="notice">
          The selected alert is outside this view. Showing the first available
          result.
        </p>
      )}
      {notice && (
        <div role="status" className="notice">
          <ClipboardCheck size={17} />
          {notice}
        </div>
      )}
      <div className="time-layout" ref={view}>
        {items && flag ? (
          <section
            className="panel time-evidence"
            aria-label="Selected evidence"
          >
            <div className="time-toolbar row">
              <span className="inline">
                <ScanLine size={17} /> {page * limit + index + 1} / {total}
              </span>
              <div className="inline">
                {flag.bbox && flag.worker_id && (
                  <button
                    type="button"
                    className="worker-focus"
                    aria-pressed={focus}
                    onClick={() => highlight(!focus)}
                  >
                    Focus W{flag.worker_id}
                  </button>
                )}
                <Button
                  variant="ghost"
                  size="icon"
                  disabled={!index}
                  onClick={() => pick(index - 1)}
                  aria-label="Previous alert"
                  title="Previous alert"
                >
                  <ChevronLeft />
                </Button>
                <Button
                  variant="ghost"
                  size="icon"
                  disabled={index === items.length - 1}
                  onClick={() => pick(index + 1)}
                  aria-label="Next alert"
                  title="Next alert"
                >
                  <ChevronRight />
                </Button>
              </div>
            </div>
            <Evidence key={flag.id} flag={flag} focus={focus} />
            <TimeRail items={items} index={index} pick={pick} />
            <div className="padded stack">
              <div className="row flex-wrap">
                <h2>{flag.type}</h2>
                <div className="inline">
                  <Badge value={flag.severity} />
                  <Badge value={flag.status} />
                </div>
              </div>
              <div className="time-facts">
                <strong>Worker W{flag.worker_id}</strong>
                {flag.zone_name && (
                  <span className="inline">
                    <MapPinned size={15} />
                    {flag.zone_name}
                  </span>
                )}
                {flag.machine && (
                  <span>
                    {flag.machine} M{flag.machine_id}
                  </span>
                )}
                <span>{pct(flag.confidence)} model confidence</span>
              </div>
              <p className="time-reason">{flag.description}</p>
              <div className="row flex-wrap">
                <Button onClick={() => inspect(flag.id)}>
                  <ClipboardCheck />
                  Review alert
                </Button>
                <Link
                  className="more"
                  href={
                    "/incidents?session_id=" +
                    session +
                    "&worker_id=" +
                    flag.worker_id
                  }
                >
                  Worker history <ArrowUpRight size={15} />
                </Link>
              </div>
            </div>
          </section>
        ) : (
          <section className="panel">
            <Empty
              icon={History}
              title={
                page
                  ? "No more alerts"
                  : openOnly
                    ? "No open alerts"
                    : "No flagged frames"
              }
              body={
                openOnly
                  ? "Select All to inspect the review history."
                  : "Frames appear here when the detector records an incident."
              }
            >
              {page > 0 && (
                <Button variant="outline" onClick={() => change(0)}>
                  First page
                </Button>
              )}
            </Empty>
          </section>
        )}
        <section className="panel time-list">
          <div className="panel-title row flex-wrap">
            <h2>Alert sequence</h2>
            <div className="segmented">
              {["All", "Open"].map((name, i) => (
                <button
                  key={name}
                  aria-pressed={openOnly === !!i}
                  onClick={() => {
                    change(0);
                    filter(!!i);
                  }}
                >
                  {name}
                </button>
              ))}
            </div>
          </div>
          <div
            className="time-events"
            role="group"
            aria-label="Choose an alert"
          >
            {items?.map((item, i) => (
              <button
                key={item.id}
                aria-current={i === index}
                onClick={() => pick(i)}
                data-severity={item.severity}
              >
                <div className="row">
                  <time>{frameLabel(item)}</time>
                  <Badge value={item.status} />
                </div>
                <strong>{item.type}</strong>
                <small>
                  W{item.worker_id} ·{" "}
                  {item.zone_name || item.machine || item.severity} ·{" "}
                  {pct(item.confidence)}
                </small>
              </button>
            ))}
          </div>
          <div className="padded">
            {total > limit && (
              <div className="row">
                <Button
                  size="sm"
                  variant="outline"
                  disabled={page === 0}
                  onClick={() => change(page - 1)}
                >
                  Previous
                </Button>
                <span>
                  {page + 1}/{Math.ceil(total / limit)}
                </span>
                <Button
                  size="sm"
                  variant="outline"
                  disabled={(page + 1) * limit >= total}
                  onClick={() => change(page + 1)}
                >
                  Next
                </Button>
              </div>
            )}
            <small>
              Markers show flagged moments in order. × indicates multiple alerts
              at one time. Track IDs apply to this session only.
            </small>
          </div>
        </section>
      </div>
      {dialog && (
        <IncidentDetail
          id={dialog}
          close={() => inspect("")}
          changed={(status) => {
            notify("Review saved · " + status);
            reload();
            window.dispatchEvent(new Event("siteguard:refresh"));
          }}
        />
      )}
    </div>
  );
}
function Browser() {
  const params = useSearchParams();
  const router = useRouter();
  const { interval } = useSystem();
  const { data, error, reload } = useData<{ history: Session[] }>(
    "/api/sessions",
    interval,
  );
  const history = data?.history ?? [];
  const key = params.get("session") || history[0]?.id;
  const initial = params.get("alert") || "";
  return (
    <>
      <Heading
        title="Risk timeline"
        subtitle="Jump to flagged frames, check the trigger and record your decision."
      >
        {key && (
          <select
            className="time-select"
            aria-label="Timeline session"
            value={key}
            onChange={(e) =>
              router.replace("/timeline?session=" + e.target.value)
            }
          >
            {!history.some((s) => s.id === key) && (
              <option value={key}>{key.slice(0, 8)}</option>
            )}
            {history.map((s) => (
              <option key={s.id} value={s.id}>
                {s.source} · {dateTime(s.started)} · {s.id.slice(0, 6)}
              </option>
            ))}
          </select>
        )}
      </Heading>
      <ErrorBox error={error} retry={reload} />
      {key ? (
        <Review key={key + ":" + initial} session={key} initial={initial} />
      ) : data ? (
        <section className="panel">
          <Empty
            icon={History}
            title="No monitoring sessions yet"
            body="Start a camera or analyze a clip to create a timeline."
          >
            <Button asChild>
              <Link href="/monitor">Start monitoring</Link>
            </Button>
          </Empty>
        </section>
      ) : (
        !error && <Loading />
      )}
    </>
  );
}
export default function Page() {
  return (
    <Suspense fallback={<Loading />}>
      <Browser />
    </Suspense>
  );
}
