"use client";
import Link from "next/link";
import Image from "next/image";
import { useState } from "react";
import { API, save, message, useData, type Incident } from "@/lib/api";
import { Dialog } from "./ui/dialog";
import { Button } from "./ui/button";
import { Badge, ErrorBox } from "./common";

export default function IncidentDetail({
  id,
  close,
  changed,
}: {
  id: string;
  close: () => void;
  changed: (status: string) => void;
}) {
  const {
    data: item,
    error,
    reload,
  } = useData<Incident>("/api/incidents/" + encodeURIComponent(id));
  const [busy, set] = useState(false),
    [failure, fail] = useState(""),
    [broken, hide] = useState(false);
  const [notes, write] = useState<string | null>(null),
    [resolution, resolve] = useState("");
  async function review(status: string) {
    set(true);
    fail("");
    try {
      await save(
        "/api/incidents/" + encodeURIComponent(id),
        { status, notes: notes ?? item?.notes ?? "", resolution },
        "PATCH",
      );
      changed(status);
      close();
    } catch (e) {
      fail(message(e));
    } finally {
      set(false);
    }
  }
  return (
    <Dialog
      title={item?.type || "Incident details"}
      description={
        item
          ? "Recorded " + new Date(item.timestamp).toLocaleString()
          : "Loading incident…"
      }
      close={close}
    >
      <ErrorBox error={error} retry={reload} />
      {item && (
        <>
          {item.evidence && !broken ? (
            <a
              href={API + item.evidence}
              target="_blank"
              rel="noopener noreferrer"
              title="Open full-size evidence in a new tab"
            >
              <Image
                crossOrigin="use-credentials"
                unoptimized
                alt="Annotated incident evidence"
                width={960}
                height={540}
                src={API + item.evidence}
                className="evidence"
                loading="eager"
                onError={() => hide(true)}
              />
            </a>
          ) : (
            <p className="notice">
              {item.evidence
                ? "Evidence could not load. Check access and reopen this record."
                : "No evidence was attached."}
            </p>
          )}
          <div className="details">
            <div>
              Source<strong>{item.source}</strong>
            </div>
            <div>
              Confidence<strong>{(item.confidence * 100).toFixed(1)}%</strong>
            </div>
            <div>
              Severity
              <Badge value={item.severity} />
            </div>
            <div>
              Status
              <Badge value={item.status} />
            </div>
            {item.offset != null && (
              <div>
                Video offset<strong>{item.offset.toFixed(2)} seconds</strong>
              </div>
            )}
            {item.bbox && (
              <div>
                Worker box (px)<strong>{item.bbox.join(", ")}</strong>
              </div>
            )}
          </div>
          {item.zone_name && <strong>Zone · {item.zone_name}</strong>}
          {item.session_id && (
            <Link
              className="more"
              onClick={close}
              href={
                "/incidents?session_id=" +
                item.session_id +
                (item.worker_id ? "&worker_id=" + item.worker_id : "")
              }
            >
              Session {item.session_id.slice(0, 8)} · Worker #{item.worker_id} ·
              View related →
            </Link>
          )}
          {item.machine && (
            <p>
              {item.machine} · M{item.machine_id}
            </p>
          )}
          {item.camera_id && <small>Camera · {item.camera_id}</small>}
          <small>Incident ID · {item.id}</small>
          <p>{item.description}</p>
          <label>
            Review notes
            <textarea
              rows={3}
              value={notes ?? item.notes ?? ""}
              maxLength={2000}
              placeholder="Record what you saw and any follow-up."
              onChange={(e) => write(e.target.value)}
            />
          </label>
          {item.status !== "Resolved" ? (
            <label>
              Resolution
              <input
                value={resolution}
                maxLength={1000}
                placeholder="Required to resolve"
                onChange={(e) => resolve(e.target.value)}
              />
            </label>
          ) : (
            <p>Resolved · {item.resolution}</p>
          )}
          {!!item.reviews?.length && (
            <details>
              <summary>Review history ({item.reviews.length})</summary>
              {item.reviews.map((r) => (
                <div key={r.id} className="py-2">
                  <strong>{r.status}</strong>
                  <small>{new Date(r.timestamp).toLocaleString()}</small>
                  <p>{r.notes}</p>
                  <p>{r.resolution}</p>
                </div>
              ))}
            </details>
          )}
          <ErrorBox error={failure} />
          <div className="actions">
            {["Dismissed", "Open", "Acknowledged", "Reviewed", "Resolved"]
              .filter((s) => s !== item.status)
              .map((s) => (
                <Button
                  disabled={busy || (s === "Resolved" && !resolution.trim())}
                  key={s}
                  variant={s === "Reviewed" ? "default" : "outline"}
                  onClick={() => review(s)}
                >
                  {s === "Resolved"
                    ? "Resolve"
                    : s === "Acknowledged"
                      ? "Acknowledge"
                      : s === "Reviewed"
                        ? "Mark reviewed"
                        : s === "Dismissed"
                          ? "Dismiss"
                          : "Reopen"}
                </Button>
              ))}
            {notes !== null && item.status !== "Resolved" && (
              <Button
                variant="outline"
                disabled={busy}
                onClick={() => review(item.status)}
              >
                Save notes
              </Button>
            )}
          </div>
        </>
      )}
    </Dialog>
  );
}
