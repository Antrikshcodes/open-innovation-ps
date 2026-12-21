"use client";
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
  changed: () => void;
}) {
  const {
    data: item,
    error,
    reload,
  } = useData<Incident>("/api/incidents/" + encodeURIComponent(id));
  const [busy, set] = useState(false),
    [failure, fail] = useState(""),
    [broken, hide] = useState(false);
  async function review(status: string) {
    set(true);
    fail("");
    try {
      await save("/api/incidents/" + id, { status }, "PATCH");
      changed();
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
            <Image
              unoptimized
              alt="Annotated incident evidence"
              width={960}
              height={540}
              src={API + item.evidence}
              className="evidence"
              onError={() => hide(true)}
            />
          ) : (
            <p className="notice">No evidence image available.</p>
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
          <small>Incident ID · {item.id}</small>
          <p>{item.description}</p>
          <ErrorBox error={failure} />
          <div className="actions">
            {["Dismissed", "Open", "Reviewed"]
              .filter((s) => s !== item.status)
              .map((s) => (
                <Button
                  disabled={busy}
                  key={s}
                  variant={s === "Reviewed" ? "default" : "outline"}
                  onClick={() => review(s)}
                >
                  {s === "Reviewed"
                    ? "Mark reviewed"
                    : s === "Dismissed"
                      ? "Dismiss"
                      : "Reopen"}
                </Button>
              ))}
          </div>
        </>
      )}
    </Dialog>
  );
}
