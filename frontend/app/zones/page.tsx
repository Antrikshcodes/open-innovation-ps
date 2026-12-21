"use client";
import { useState, useRef, useEffect } from "react";
import {
  Camera as Capture,
  FileVideo,
  Plus,
  Trash2,
  Undo2,
  MapPin,
} from "lucide-react";
import {
  api,
  save,
  cameraError,
  message,
  useData,
  type Camera,
  type Zone,
  type Point,
} from "@/lib/api";
import { useSystem } from "@/components/shell";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { Heading, ErrorBox, Badge, Empty } from "@/components/common";

export default function Page() {
  const { health } = useSystem();
  const { data: cameras } = useData<Camera[]>("/api/cameras");
  const [source, select] = useState("upload");
  const {
    data: zones,
    error,
    reload,
  } = useData<Zone[]>("/api/zones?camera_id=" + source);
  const [points, set] = useState<Point[]>([]),
    [vertex, pick] = useState<number | null>(null);
  const [name, rename] = useState(""),
    [severity, level] = useState("High"),
    [reference, anchor] = useState("feet");
  const [editing, edit] = useState<Zone | null>(null),
    [removing, remove] = useState<Zone | null>(null);
  const [failure, fail] = useState(""),
    [busy, wait] = useState(false),
    [notice, inform] = useState("");
  const [clip, setClip] = useState(""),
    [photo, setPhoto] = useState(false);
  const canvas = useRef<HTMLCanvasElement>(null);
  const [aspect, ratio] = useState("16/9");
  useEffect(
    () => () => {
      if (clip) URL.revokeObjectURL(clip);
    },
    [clip],
  );
  function load(z?: Zone) {
    edit(z || null);
    rename(z?.name || "");
    level(z?.severity || "High");
    anchor(z?.reference || "feet");
    set(z?.points || []);
    pick(null);
    fail("");
    inform("");
  }
  async function capture() {
    fail("");
    wait(true);
    let stream: MediaStream | undefined;
    try {
      const device = cameras?.find((c) => c.id === source);
      stream = await navigator.mediaDevices.getUserMedia({
        video: {
          deviceId: device ? { exact: device.device_id } : undefined,
          width: { ideal: 960 },
          height: { ideal: 540 },
        },
        audio: false,
      });
      const el = document.createElement("video");
      el.muted = true;
      el.srcObject = stream;
      await el.play();
      const frame = canvas.current;
      if (!frame) return;
      frame.width = el.videoWidth;
      frame.height = el.videoHeight;
      frame.getContext("2d")?.drawImage(el, 0, 0);
      setClip("");
      ratio(frame.width + "/" + frame.height);
      setPhoto(true);
    } catch (e) {
      fail(cameraError(e));
    } finally {
      stream?.getTracks().forEach((t) => t.stop());
      wait(false);
    }
  }
  function point(p: Point) {
    if (vertex !== null) {
      set(points.map((v, i) => (vertex === i ? p : v)));
      pick(null);
    } else if (points.length < 32) set([...points, p]);
    else fail("The boundary has 32 vertices. Move or undo an existing point.");
  }
  async function mutate(
    action: () => Promise<unknown>,
    note: string,
    clear = true,
  ) {
    wait(true);
    fail("");
    inform("");
    try {
      await action();
      if (clear) load();
      remove(null);
      reload();
      inform(note);
    } catch (e) {
      fail(message(e));
    } finally {
      wait(false);
    }
  }
  const update = (z: Zone) => {
    const { id, ...rest } = z;
    return save("/api/zones/" + id, { ...rest, enabled: !z.enabled }, "PUT");
  };
  const ready = photo || !!clip;
  return (
    <>
      <Heading
        title="Restricted zones"
        subtitle="Draw a boundary on a reference frame. Coordinates follow the selected camera."
      >
        <select
          aria-label="Zone profile"
          value={source}
          disabled={busy}
          onChange={(e) => {
            select(e.target.value);
            load();
            setClip("");
            setPhoto(false);
            ratio("16/9");
          }}
        >
          <option value="upload">Uploaded video</option>
          {health?.demo && <option value="training">Synthetic reel</option>}
          <option value="default">Default webcam</option>
          {cameras?.map((c) => (
            <option key={c.id} value={c.id}>
              {c.name}
            </option>
          ))}
        </select>
      </Heading>
      <ErrorBox error={error} retry={reload} />
      {!removing && <ErrorBox error={failure} />}
      {notice && (
        <p className="notice" role="status">
          {notice}
        </p>
      )}
      <div className="monitor-grid">
        <div className="stack">
          <section className="panel padded controls">
            <div className="row flex-wrap">
              <h2>Reference frame</h2>
              <div className="actions">
                <label className="btn outline-btn small relative overflow-hidden">
                  <FileVideo />
                  Open video
                  <input
                    aria-label="Open video"
                    type="file"
                    accept="video/*"
                    className="absolute inset-0 opacity-0 cursor-pointer"
                    onChange={(e) => {
                      const f = e.target.files?.[0];
                      if (f) {
                        setClip(URL.createObjectURL(f));
                        setPhoto(false);
                        fail("");
                      }
                    }}
                  />
                </label>
                {source !== "upload" && source !== "training" && (
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={capture}
                    disabled={busy}
                  >
                    <Capture />
                    Capture
                  </Button>
                )}
              </div>
            </div>
            <div className="zone-frame" style={{ aspectRatio: aspect }}>
              <canvas ref={canvas} hidden={!photo} />
              {clip && (
                <video
                  src={clip}
                  muted
                  playsInline
                  preload="auto"
                  onLoadedData={(e) => {
                    const v = e.currentTarget;
                    ratio(v.videoWidth + "/" + v.videoHeight);
                    v.currentTime = Math.min(0.1, v.duration / 2);
                  }}
                  onError={() => {
                    setClip("");
                    fail("Browser cannot preview this format. Try H.264 MP4.");
                  }}
                />
              )}
              {!ready && (
                <div>
                  <MapPin size={28} />
                  Choose a video frame or draw on the grid
                </div>
              )}
              <svg
                className="drawing"
                aria-label="Draw restricted polygon"
                viewBox="0 0 1000 1000"
                preserveAspectRatio="none"
                onClick={(e) => {
                  const r = e.currentTarget.getBoundingClientRect();
                  point([
                    (e.clientX - r.left) / r.width,
                    (e.clientY - r.top) / r.height,
                  ]);
                }}
              >
                {zones
                  ?.filter((z) => z.id !== editing?.id)
                  .map((z) => (
                    <polygon
                      key={z.id}
                      points={coords(z.points)}
                      stroke={z.enabled ? "#77cfdb" : "#aeb9c2"}
                      fill={z.enabled ? "#76ddeb20" : "none"}
                      strokeWidth={2}
                      strokeDasharray={z.enabled ? undefined : "6 4"}
                      vectorEffect="non-scaling-stroke"
                    />
                  ))}
                <polygon
                  points={coords(points)}
                  fill="#ff8a3238"
                  stroke="#ff8a32"
                  strokeWidth={2}
                  vectorEffect="non-scaling-stroke"
                />
              </svg>
              {points.map(([x, y], i) => (
                <button
                  type="button"
                  aria-label={"Move point " + (i + 1)}
                  aria-pressed={vertex === i}
                  key={i}
                  title="Select to relocate, use arrow keys to nudge, or Delete to remove"
                  onKeyDown={(e) => {
                    const step = e.shiftKey ? 0.05 : 0.005;
                    const clamp = (v: number) => Math.min(1, Math.max(0, v));
                    if (["Delete", "Backspace"].includes(e.key)) {
                      e.preventDefault();
                      set(points.filter((_, j) => j !== i));
                      pick(null);
                      return;
                    }
                    const dx =
                      Number(e.key === "ArrowRight") -
                      Number(e.key === "ArrowLeft");
                    const dy =
                      Number(e.key === "ArrowDown") -
                      Number(e.key === "ArrowUp");
                    if (dx || dy) {
                      e.preventDefault();
                      set(
                        points.map((v, j) =>
                          j === i
                            ? [clamp(x + dx * step), clamp(y + dy * step)]
                            : v,
                        ),
                      );
                    }
                  }}
                  onClick={() => pick(i === vertex ? null : i)}
                  style={{ left: x * 100 + "%", top: y * 100 + "%" }}
                >
                  {i + 1}
                </button>
              ))}
            </div>
            {clip && (
              <label>
                Reference time
                <input
                  aria-label="Reference time"
                  type="range"
                  min="0"
                  max="1000"
                  defaultValue="0"
                  onChange={(e) => {
                    const video = e.currentTarget
                      .closest("section")
                      ?.querySelector("video");
                    if (video && Number.isFinite(video.duration))
                      video.currentTime =
                        video.duration * (+e.target.value / 1000);
                  }}
                />
              </label>
            )}
            <small>
              {vertex === null
                ? "Click to add points. Select a numbered point and click elsewhere to move it. The final edge closes automatically."
                : "Click where point " + (vertex + 1) + " should move."}{" "}
              Use arrow keys to move a focused point or Delete to remove it.
              Reference frames stay in this browser.
            </small>
            <div className="actions">
              <Button
                size="sm"
                variant="outline"
                disabled={!points.length}
                onClick={() => {
                  set(points.slice(0, -1));
                  pick(null);
                }}
              >
                <Undo2 />
                Undo
              </Button>
              <Button
                size="sm"
                variant="outline"
                disabled={!points.length}
                onClick={() => {
                  set([]);
                  pick(null);
                }}
              >
                Redraw
              </Button>
              <small role="status">
                {points.length} / 32 vertices{" "}
                {points.length < 3 && "· Add at least three"}
              </small>
            </div>
            <details>
              <summary>Enter coordinates by keyboard</summary>
              <form
                className="actions mt-3"
                onSubmit={(e) => {
                  e.preventDefault();
                  const f = new FormData(e.currentTarget);
                  point([Number(f.get("x")) / 100, Number(f.get("y")) / 100]);
                }}
              >
                {["x", "y"].map((k) => (
                  <label key={k}>
                    {k.toUpperCase()} %
                    <input
                      type="number"
                      name={k}
                      min="0"
                      max="100"
                      step=".01"
                      required
                      className="w-24"
                    />
                  </label>
                ))}
                <Button
                  size="sm"
                  disabled={vertex === null && points.length >= 32}
                >
                  {vertex === null ? "Add point" : "Move point"}
                </Button>
              </form>
            </details>
          </section>
        </div>
        <div className="stack">
          <form
            className="panel padded controls"
            onSubmit={(e) => {
              e.preventDefault();
              mutate(
                () =>
                  save(
                    "/api/zones" + (editing ? "/" + editing.id : ""),
                    {
                      name,
                      severity,
                      reference,
                      points,
                      camera_id: source,
                      enabled: editing?.enabled ?? true,
                    },
                    editing ? "PUT" : "POST",
                  ),
                "Zone saved. Changes apply to the next sampled frame.",
              );
            }}
          >
            <div className="row">
              <h2>{editing ? "Edit zone" : "New zone"}</h2>
              {editing && (
                <Button
                  type="button"
                  variant="ghost"
                  size="sm"
                  onClick={() => load()}
                >
                  <Plus />
                  New
                </Button>
              )}
            </div>
            <label>
              Zone name
              <input
                required
                maxLength={120}
                placeholder="Excavation perimeter"
                value={name}
                onChange={(e) => rename(e.target.value)}
              />
            </label>
            <label>
              Severity
              <select value={severity} onChange={(e) => level(e.target.value)}>
                <option>High</option>
                <option>Medium</option>
              </select>
            </label>
            <label>
              Worker reference
              <select
                value={reference}
                onChange={(e) => anchor(e.target.value)}
              >
                <option value="feet">Bottom center · feet</option>
                <option value="center">Box center</option>
              </select>
            </label>
            <small>
              Boundary points count as inside. Use the same camera view and crop
              for monitoring.
            </small>
            <Button disabled={busy || points.length < 3 || !name.trim()}>
              {editing ? "Update zone" : "Save zone"}
            </Button>
          </form>
        </div>
      </div>
      <section className="panel mt-5">
        <div className="panel-title">
          <h2>Zones on this profile</h2>
        </div>
        {zones?.length === 0 && (
          <Empty
            icon={MapPin}
            title="No boundaries saved"
            body="Place three or more points on the reference frame to start."
          />
        )}
        {zones?.map((z) => (
          <div className="entry flex-wrap" key={z.id}>
            <div>
              <strong>{z.name}</strong>
              <small>
                {z.severity} · {z.reference} · {z.points.length} points
              </small>
            </div>
            <Badge value={z.enabled ? "Enabled" : "Disabled"} />
            <Button
              size="sm"
              variant="outline"
              disabled={busy}
              onClick={() => load(z)}
            >
              Edit
            </Button>
            <Button
              size="sm"
              variant="outline"
              disabled={busy}
              onClick={() =>
                mutate(() => update(z), "Zone updated.", editing?.id === z.id)
              }
            >
              {z.enabled ? "Disable" : "Enable"}
            </Button>
            <Button
              size="icon"
              aria-label={"Delete " + z.name}
              variant="ghost"
              onClick={() => remove(z)}
            >
              <Trash2 />
            </Button>
          </div>
        ))}
      </section>
      {removing && (
        <Dialog
          title={"Delete " + removing.name + "?"}
          description="Previous incidents will retain this zone’s name."
          close={() => remove(null)}
        >
          <ErrorBox error={failure} />
          <Button
            variant="destructive"
            disabled={busy}
            onClick={() =>
              mutate(
                () => api("/api/zones/" + removing.id, { method: "DELETE" }),
                "Zone deleted.",
              )
            }
          >
            Confirm deletion
          </Button>
        </Dialog>
      )}
    </>
  );
}
function coords(points: Point[]) {
  return points.map(([x, y]) => [1000 * x, 1000 * y].join(",")).join(" ");
}
