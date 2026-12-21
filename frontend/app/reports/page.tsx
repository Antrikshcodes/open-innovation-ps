"use client";
import { useState } from "react";
import { Download, FileText, Sheet, History } from "lucide-react";
import {
  API,
  dateTime,
  message,
  useData,
  type Camera,
  type Zone,
  type Analytics,
} from "@/lib/api";
import { Heading, PanelTitle, Empty, ErrorBox } from "@/components/common";
import { Ranking } from "@/components/breakdown";
import { Button } from "@/components/ui/button";
type Report = {
  id: string;
  created: string;
  kind: string;
  start_day: string;
  end_day: string;
  total: number;
  format: string;
};
export default function Reports() {
  const [kind, choose] = useState("daily"),
    [end, set] = useState(new Date().toISOString().slice(0, 10)),
    [days, range] = useState("7");
  const [scope, filter] = useState(""),
    [busy, work] = useState(""),
    [failure, fail] = useState("");
  const [downloaded, confirmDownload] = useState("");
  const { data: cameras, error: cameraError } =
    useData<Camera[]>("/api/cameras");
  const { data: zones, error: zoneError } = useData<Zone[]>("/api/zones");
  const {
    data: history,
    reload,
    error: historyError,
  } = useData<Report[]>("/api/reports");
  const needs = kind === "camera" || kind === "zone";
  const query = new URLSearchParams({
    days: kind === "daily" ? "1" : kind === "weekly" ? "7" : days,
    end,
  });
  if (needs) query.set(kind + "_id", scope);
  const { data, error } = useData<Analytics>(
    end && (!needs || scope) ? "/api/analytics?" + query : null,
  );
  async function download(format: string) {
    confirmDownload("");
    work(format);
    fail("");
    try {
      const r = await fetch(
        API +
          "/api/reports/export?kind=" +
          kind +
          "&format=" +
          format +
          "&" +
          query,
        {
          credentials: "include",
          cache: "no-store",
          signal: AbortSignal.timeout(60000),
        },
      );
      if (r.status === 401) window.dispatchEvent(new Event("siteguard:signin"));
      if (!r.ok)
        throw Error(
          "Report unavailable. Check the date, profile and API connection.",
        );
      const blob = await r.blob();
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "siteguard-" + kind + "-" + end + "." + format;
      a.click();
      confirmDownload("Download requested · " + a.download);
      setTimeout(() => URL.revokeObjectURL(a.href), 30000);
      reload();
    } catch (e) {
      fail(message(e));
    } finally {
      work("");
    }
  }
  return (
    <>
      <Heading
        title="Reports"
        subtitle="Prepare a safety briefing or export the incident register."
      />
      <div className="stack">
        <div className="split">
          <section className="panel padded controls">
            <h2>Report builder</h2>
            <div className="settings-grid">
              <label>
                Report type
                <select
                  value={kind}
                  onChange={(e) => {
                    choose(e.target.value);
                    filter("");
                    fail("");
                  }}
                >
                  {Object.entries({
                    daily: "Daily safety",
                    weekly: "Weekly safety",
                    incident: "Incident register",
                    camera: "Camera",
                    zone: "Restricted zone",
                  }).map(([key, label]) => (
                    <option key={key} value={key}>
                      {label}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                Ending on (UTC)
                <input
                  type="date"
                  max={new Date().toISOString().slice(0, 10)}
                  value={end}
                  onChange={(e) => set(e.target.value)}
                />
              </label>
              {kind !== "daily" && kind !== "weekly" && (
                <label>
                  Period
                  <select value={days} onChange={(e) => range(e.target.value)}>
                    {[1, 7, 14, 30, 90].map((n) => (
                      <option key={n} value={n}>
                        {n} days
                      </option>
                    ))}
                  </select>
                </label>
              )}
              {needs && (
                <label>
                  {kind === "camera" ? "Camera" : "Restricted zone"}
                  <select
                    value={scope}
                    onChange={(e) => filter(e.target.value)}
                  >
                    <option value="">Choose a profile</option>
                    {kind === "camera" ? (
                      <>
                        <option value="default">Default webcam</option>
                        <option value="upload">Uploaded video</option>
                        {zones?.some((z) => z.camera_id === "training") && (
                          <option value="training">Synthetic reel</option>
                        )}
                        {cameras?.map((c) => (
                          <option key={c.id} value={c.id}>
                            {c.name}
                          </option>
                        ))}
                      </>
                    ) : (
                      zones?.map((z) => (
                        <option key={z.id} value={z.id}>
                          {z.name} · {z.camera_id.slice(0, 8)}
                        </option>
                      ))
                    )}
                  </select>
                </label>
              )}
            </div>
            <small>
              Includes incident IDs, review details and private evidence
              references. Dismissed reports are excluded from totals.
            </small>
            <div className="actions">
              {["pdf", "csv"].map((fmt) => (
                <Button
                  key={fmt}
                  disabled={!data || !!busy}
                  onClick={() => download(fmt)}
                  variant={fmt === "pdf" ? "default" : "outline"}
                >
                  {fmt === "pdf" ? <FileText /> : <Sheet />}
                  {busy === fmt ? "Generating…" : "Export " + fmt.toUpperCase()}
                  <Download />
                </Button>
              ))}
            </div>
            <ErrorBox
              error={
                failure ||
                error ||
                (kind === "zone"
                  ? zoneError
                  : kind === "camera"
                    ? cameraError
                    : "")
              }
            />
            {downloaded && <small role="status">{downloaded}</small>}
          </section>
          <section className="panel padded controls">
            <h2>Export preview</h2>
            {data && (
              <small>
                {kind.charAt(0).toUpperCase() + kind.slice(1)} ·{" "}
                {scope
                  ? (kind === "zone" ? zones : cameras)?.find(
                      (v) => v.id === scope,
                    )?.name || scope
                  : "All sources"}
              </small>
            )}
            {end && (!needs || scope) && !data && !error ? (
              <small role="status">Preparing preview…</small>
            ) : data ? (
              <>
                <small>
                  {data.start} — {data.end} UTC
                </small>
                <div className="row">
                  Incidents<strong className="text-3xl">{data.total}</strong>
                </div>
                <div className="row">
                  Reviewed or resolved<strong>{data.reviewed}</strong>
                </div>
                <div className="row">
                  Dismissed<strong>{data.dismissed}</strong>
                </div>
              </>
            ) : (
              <small>
                {needs && !scope
                  ? "Select a source to preview this report."
                  : "Choose a valid date to load records."}
              </small>
            )}
          </section>
        </div>
        {data && (
          <div className="settings-grid">
            <Ranking items={data.categories} title="Incident categories" />
            <Ranking items={data.severity} title="Severity distribution" />
          </div>
        )}
        <section className="panel">
          <PanelTitle title="Recent exports" />
          <ErrorBox error={historyError} retry={reload} />
          {history?.length === 0 && (
            <Empty
              icon={History}
              title="No exports yet"
              body="Your export history will appear here."
            />
          )}
          {history?.map((r) => (
            <div className="entry flex-wrap" key={r.id}>
              <FileText size={17} />
              <div>
                <strong className="capitalize">
                  {r.kind} · {r.format.toUpperCase()}
                </strong>
                <small>
                  {r.start_day} — {r.end_day}
                </small>
              </div>
              <span>{r.total} incidents</span>
              <small>{dateTime(r.created)}</small>
            </div>
          ))}
        </section>
      </div>
    </>
  );
}
