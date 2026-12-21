"use client";
import Link from "next/link";
import { Suspense, useEffect, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { ChevronRight, Search, ShieldCheck } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Heading, Empty, Badge, ErrorBox } from "@/components/common";
import { useSystem } from "@/components/shell";
import IncidentDetail from "@/components/incident-detail";
import {
  type Camera,
  type Zone,
  type List,
  dateTime,
  pct,
  useData,
} from "@/lib/api";

function Register() {
  const router = useRouter(),
    params = useSearchParams();
  const { interval } = useSystem();
  const [q, query] = useState("");
  const [term, setTerm] = useState("");
  useEffect(() => {
    const t = setTimeout(() => setTerm(q.trim()), 220);
    return () => clearTimeout(t);
  }, [q]);
  const [notice, notify] = useState("");
  const id = params.get("id");
  const limit = 15,
    offset = Number(params.get("offset")) || 0;
  const request = new URLSearchParams(params);
  request.delete("id");
  request.set("q", term);
  request.set("limit", String(limit));
  const { data, error, reload } = useData<List>(
    "/api/incidents?" + request,
    interval,
  );
  function change(key: string, value: string) {
    const url = new URLSearchParams(params);
    if (key === "session_id") url.delete("worker_id");
    if (key !== "id") url.delete("offset");
    if (value) url.set(key, value);
    else url.delete(key);
    router.replace("/incidents?" + url, { scroll: false });
  }
  const { data: zones } = useData<Zone[]>("/api/zones");
  const { data: cameras } = useData<Camera[]>("/api/cameras");
  const { data: sessions } = useData<{
    history: { id: string; source: string; started: string }[];
  }>("/api/sessions", interval);
  const filters = {
    type: [
      "Helmet not detected",
      "Vest not detected",
      "Restricted zone entry",
      "Potential proximity risk",
    ],
    severity: ["High", "Medium"],
    status: ["Open", "Reviewed", "Dismissed", "Acknowledged", "Resolved"],
  };
  return (
    <>
      <Heading
        title="Incidents"
        subtitle="Review PPE, zone and proximity alerts with their evidence."
      >
        <Button asChild variant="outline">
          <Link
            href={
              params.get("session_id")
                ? "/timeline?session=" +
                  encodeURIComponent(params.get("session_id")!)
                : "/timeline"
            }
          >
            View timeline
          </Link>
        </Button>
      </Heading>
      {notice && (
        <div role="status" className="notice row">
          {notice}
          <Button size="sm" variant="ghost" onClick={() => notify("")}>
            Dismiss
          </Button>
        </div>
      )}
      <section className="panel register">
        <div className="filters">
          <label className="search">
            <Search size={17} />
            <input
              value={q}
              maxLength={120}
              placeholder="Search ID, camera or incident"
              aria-label="Search incidents"
              onChange={(e) => {
                query(e.target.value);
                if (offset) change("offset", "");
              }}
            />
          </label>
          {Object.entries(filters).map(([key, options]) => (
            <select
              key={key}
              aria-label={key}
              value={params.get(key) || ""}
              onChange={(e) => change(key, e.target.value)}
            >
              <option value="">
                All{" "}
                {key === "status"
                  ? "statuses"
                  : key === "severity"
                    ? "severities"
                    : "types"}
              </option>
              {options.map((o) => (
                <option key={o}>{o}</option>
              ))}
            </select>
          ))}
          <select
            aria-label="Zone filter"
            value={params.get("zone_id") || ""}
            onChange={(e) => change("zone_id", e.target.value)}
          >
            <option value="">All zones</option>
            {zones?.map((z) => (
              <option key={z.id} value={z.id}>
                {z.name} · {z.camera_id.slice(0, 8)}
              </option>
            ))}
          </select>
          <select
            aria-label="Camera filter"
            value={params.get("camera_id") || ""}
            onChange={(e) => change("camera_id", e.target.value)}
          >
            <option value="">All cameras</option>
            <option value="default">Default webcam</option>
            <option value="upload">Uploaded videos</option>
            {zones?.some((z) => z.camera_id === "training") && (
              <option value="training">Synthetic reel</option>
            )}
            {cameras?.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>
          <select
            aria-label="Session group"
            value={params.get("session_id") || ""}
            onChange={(e) => change("session_id", e.target.value)}
          >
            <option value="">All sessions</option>
            {sessions?.history.map((s) => (
              <option key={s.id} value={s.id}>
                {s.source} · {dateTime(s.started)} · {s.id.slice(0, 6)}
              </option>
            ))}
          </select>
          {params.get("worker_id") && (
            <Button variant="outline" onClick={() => change("worker_id", "")}>
              Worker #{params.get("worker_id")} ×
            </Button>
          )}
          <Button
            variant="ghost"
            onClick={() => {
              query("");
              router.replace("/incidents");
            }}
          >
            Reset
          </Button>
        </div>
        <ErrorBox error={error} retry={reload} />
        {!data && !error && <div className="loading">Loading incidents…</div>}
        {data && (
          <>
            <div className="table-scroll">
              <table aria-label="Incident register">
                <thead>
                  <tr>
                    {[
                      "Incident",
                      "Source",
                      "Timestamp",
                      "Confidence",
                      "Severity",
                      "Status",
                      "",
                    ].map((n) => (
                      <th scope="col" key={n}>
                        {n}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {data.items.map((i) => (
                    <tr key={i.id} onClick={() => change("id", i.id)}>
                      <td>
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            change("id", i.id);
                          }}
                        >
                          {i.type}
                          <small>
                            #{i.id.slice(0, 8)}{" "}
                            {i.worker_id ? " · W" + i.worker_id : ""}{" "}
                            {i.zone_name || i.machine || ""}
                          </small>
                        </button>
                      </td>
                      <td>
                        {i.source}
                        <small>{i.session_id?.slice(0, 8)}</small>
                      </td>
                      <td>{dateTime(i.timestamp)}</td>
                      <td>{pct(i.confidence)}</td>
                      <td>
                        <Badge value={i.severity} />
                      </td>
                      <td>
                        <Badge value={i.status} />
                      </td>
                      <td>
                        <ChevronRight size={16} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            {!data.items.length && (
              <Empty
                icon={ShieldCheck}
                title="No incidents found"
                body={
                  q || params.size
                    ? "Try clearing the filters or changing your search."
                    : "Incidents will appear here when the detector flags repeated evidence."
                }
              />
            )}
            <div className="row pagination">
              <small>
                {data.total} {data.total === 1 ? "record" : "records"}
              </small>
              <div className="actions">
                <Button
                  size="sm"
                  variant="outline"
                  disabled={!offset}
                  onClick={() => change("offset", String(offset - limit))}
                >
                  Previous
                </Button>
                <Button
                  size="sm"
                  variant="outline"
                  disabled={offset + limit >= data.total}
                  onClick={() => change("offset", String(offset + limit))}
                >
                  Next
                </Button>
              </div>
            </div>
          </>
        )}
      </section>
      {id && (
        <IncidentDetail
          key={id}
          id={id}
          changed={(status) => {
            notify("Review saved · " + status);
            reload();
            window.dispatchEvent(new Event("siteguard:refresh"));
          }}
          close={() => change("id", "")}
        />
      )}
    </>
  );
}
export default function Page() {
  return (
    <Suspense>
      <Register />
    </Suspense>
  );
}
