"use client";
import { useState, useEffect, useRef, useCallback } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import Image from "next/image";
import {
  Video,
  Play,
  Square,
  Upload,
  ScanLine,
  RefreshCw,
  FileVideo,
  TriangleAlert,
} from "lucide-react";
import {
  api,
  API,
  cameraError,
  discover,
  message,
  pct,
  useData,
  type Camera,
  type Result,
  type Job,
} from "@/lib/api";
import { Assessment } from "./assessment";
import { useSystem } from "./shell";
import { Heading, ErrorBox, Badge } from "./common";
import { Button } from "./ui/button";
import { Blueprint } from "./blueprint";
import { Spotlight } from "./spotlight";
import { timecode } from "@/lib/timeline";
import ClipMoments from "./clip-moments";

const src = (result: Result) => "data:image/jpeg;base64," + result.preview;

export default function Monitor({ visible }: { visible: boolean }) {
  const query = useSearchParams();
  const router = useRouter();
  const { health, error: offline, reload } = useSystem();
  const { data: cameras } = useData<Camera[]>(
    visible ? "/api/cameras" : null,
    5000,
  );
  const [scanning, setScanning] = useState(false);
  const [devices, setDevices] = useState<MediaDeviceInfo[]>([]);
  const [choice, setChoice] = useState({ route: "", value: "" });
  const [phase, phaseSet] = useState("Idle"),
    [error, fail] = useState("");
  const [focus, highlight] = useState<number | null>(null);
  const [file, selectFile] = useState<File | null>(null);
  const [result, setResult] = useState<Result | null>(null);
  const [summary, summarize] = useState<Job["summary"] | null>(null);
  const [progress, setProgress] = useState<number | null>(0);
  const [running, run] = useState<"camera" | "upload" | null>(null);
  const [training, setTraining] = useState(false);
  const [sourceTab, rememberTab] = useState("");
  const [profile, setProfile] = useState("upload");
  const [threshold, distance] = useState(2.5);
  const [recheck, setRecheck] = useState(false);
  const [name, setName] = useState("");
  const active = useRef<AbortController | null>(null);
  const video = useRef<HTMLVideoElement>(null),
    stream = useRef<MediaStream | null>(null);
  const watchdog = useRef(0);
  const socket = useRef<WebSocket | null>(null),
    timer = useRef<number>(0),
    job = useRef("");
  const mode =
    running ?? (query.get("mode") === "upload" ? "upload" : "camera");
  const route = query.get("camera") || "";
  const selected =
    (choice.route === route ? choice.value : "") || route || "default";
  const busy = !!running;
  const requestedTab =
    query.get("mode") === "upload"
      ? query.get("sample") === "1"
        ? "sample"
        : "upload"
      : "camera:" + route;
  // Navigating with Back or a sidebar link bypasses the mode buttons.
  // Keep results on return to their source, never under a different input.
  if (visible && !busy && sourceTab !== requestedTab) {
    rememberTab(requestedTab);
    setResult(null);
    summarize(null);
    phaseSet("Idle");
    setName("");
    fail("");
    highlight(null);
  }
  const missing = health?.model.state === "missing";
  const release = useCallback(() => {
    active.current?.abort();
    active.current = null;
    clearTimeout(timer.current);
    clearTimeout(watchdog.current);
    socket.current?.close();
    socket.current = null;
    stream.current?.getTracks().forEach((t) => t.stop());
    stream.current = null;
    if (video.current) video.current.srcObject = null;
  }, []);
  useEffect(() => () => release(), [release]);
  function finish(status: string, reason = "") {
    release();
    run(null);
    phaseSet(status);
    fail(reason);
  }
  async function scan() {
    if (scanning || busy) return;
    setScanning(true);
    fail("");
    try {
      const found = await discover();
      setDevices(found);
      if (!found.length) fail("No video inputs found.");
    } catch (e) {
      fail(cameraError(e));
    } finally {
      setScanning(false);
    }
  }
  const cancelling = useRef(false);
  async function cancelVideo(id: string, signal: AbortSignal) {
    try {
      await api("/api/video/" + id, { method: "DELETE", signal });
    } catch (e) {
      if (!signal.aborted) {
        cancelling.current = false;
        fail("Cancellation unconfirmed. " + message(e));
      }
    }
  }
  function stop() {
    if (running === "camera") {
      finish("Stopped");
      return;
    }
    // The server may have accepted the upload even before we have a job ID.
    // Keep the request alive, then cancel that exact job and poll to completion.
    const signal = active.current?.signal;
    if (!signal || cancelling.current) return;
    cancelling.current = true;
    phaseSet("Cancelling");
    if (job.current) void cancelVideo(job.current, signal);
  }
  function begin(kind: "camera" | "upload") {
    release();
    const controller = new AbortController();
    active.current = controller;
    cancelling.current = false;
    highlight(null);
    job.current = "";
    setResult(null);
    summarize(null);
    setProgress(0);
    fail("");
    run(kind);
    return controller.signal;
  }
  async function start() {
    if (scanning || active.current) return;
    const signal = begin("camera");
    phaseSet("Connecting");
    const saved = cameras?.find((c) => c.id === selected);
    const device =
      saved?.device_id ??
      (selected.startsWith("device:") ? selected.slice(7) : undefined);
    setTraining(false);
    setName(saved?.name || "Browser webcam");
    watchdog.current = window.setTimeout(() => {
      if (!signal.aborted)
        finish(
          "Stopped",
          "Camera startup timed out. Check permission or use Video upload.",
        );
    }, 45000);
    try {
      if (selected !== "default" && !device)
        throw Error("Choose an available camera before starting.");
      if (!navigator.mediaDevices?.getUserMedia)
        throw Error("Camera access requires localhost or HTTPS.");
      const media = await navigator.mediaDevices.getUserMedia({
        video: {
          deviceId: device ? { exact: device } : undefined,
          width: { ideal: 960 },
          height: { ideal: 540 },
          frameRate: { ideal: 15 },
        },
        audio: false,
      });
      if (signal.aborted) {
        media.getTracks().forEach((t) => t.stop());
        return;
      }
      stream.current = media;
      const player = video.current!;
      player.srcObject = media;
      await player.play();
      if (signal.aborted) return;
      media.getVideoTracks()[0].onended = () => {
        if (!signal.aborted) finish("Stopped", "Camera disconnected.");
      };
      const ws = new WebSocket(
        API.replace(/^http/, "ws") +
          "/ws/monitor?threshold=" +
          threshold / 100 +
          (saved ? "&camera=" + saved.id : ""),
      );
      socket.current = ws;
      const watch = () => {
        clearTimeout(watchdog.current);
        watchdog.current = window.setTimeout(() => {
          if (!signal.aborted)
            finish(
              "Disconnected",
              "Camera response timed out. Check the API and restart monitoring.",
            );
        }, 45000);
      };
      watch();
      const canvas = document.createElement("canvas");
      const ctx = canvas.getContext("2d")!;
      const scale = Math.min(
        1,
        960 / Math.max(player.videoWidth, player.videoHeight),
      );
      canvas.width = Math.round(player.videoWidth * scale);
      canvas.height = Math.round(player.videoHeight * scale);
      let last = 0;
      const capture = () => {
        if (signal.aborted || ws.readyState !== WebSocket.OPEN) return;
        watch();
        last = performance.now();
        ctx.drawImage(player, 0, 0, canvas.width, canvas.height);
        canvas.toBlob(
          (blob) => {
            if (signal.aborted) return;
            if (!blob) {
              finish("Failed", "Camera frame encoding failed.");
              return;
            }
            if (ws.readyState === WebSocket.OPEN) {
              watch();
              ws.send(blob);
            }
          },
          "image/jpeg",
          0.8,
        );
      };
      ws.onmessage = (event) => {
        if (signal.aborted) return;
        clearTimeout(watchdog.current);
        const data = JSON.parse(event.data);
        if (data.error) {
          finish("Failed", data.error);
          return;
        }
        phaseSet(data.ready ? "Starting" : "Live");
        if (!data.ready) setResult(data);
        timer.current = window.setTimeout(
          capture,
          Math.max(
            0,
            last + 1000 / (health?.sample_fps || 2) - performance.now(),
          ),
        );
      };
      ws.onclose = () => {
        if (!signal.aborted)
          finish(
            "Stopped",
            "Connection closed. Check the API and restart monitoring.",
          );
      };
      ws.onerror = () => {
        if (!signal.aborted)
          finish(
            "Failed",
            "Cannot connect to the monitoring socket. Check the API.",
          );
      };
    } catch (e) {
      if (!signal.aborted)
        finish(
          stream.current ? "Failed" : "Camera unavailable",
          cameraError(e),
        );
    }
  }
  const { data: current } = useData<
    | (Pick<Job, "id" | "source" | "progress"> & {
        camera: string;
        threshold: number;
        recheck?: boolean;
      })
    | null
  >(visible && !busy ? "/api/video/current" : null, 4000);
  async function observe(id: string, signal: AbortSignal) {
    let errors = 0,
      samples = 0;
    job.current = id;
    if (cancelling.current) await cancelVideo(id, signal);
    if (signal.aborted) return;
    phaseSet(cancelling.current ? "Cancelling" : "Queued");
    async function poll() {
      try {
        const data = await api<Job>("/api/video/" + id + "?after=" + samples, {
          signal,
        });
        if (signal.aborted) return;
        errors = 0;
        phaseSet(
          cancelling.current
            ? "Cancelling"
            : data.state === "queued"
              ? "Queued"
              : "Processing",
        );
        samples = data.samples;
        setProgress(data.progress);
        summarize(data.summary);
        if (data.latest) setResult(data.latest);
        if (data.error) {
          finish("Failed", data.error);
          return;
        }
        if (data.state === "complete") {
          finish("Complete");
          return;
        }
        if (data.state === "cancelled") {
          finish("Stopped");
          return;
        }
        timer.current = window.setTimeout(poll, 450);
      } catch (e) {
        if (signal.aborted) return;
        if (++errors <= 3) {
          phaseSet("Reconnecting");
          timer.current = window.setTimeout(poll, errors * 1000);
        } else
          finish(
            "Disconnected",
            message(e) + " Open the active analysis to reconnect.",
          );
      }
    }
    await poll();
  }
  async function sample() {
    const signal = begin("upload");
    setTraining(true);
    setName("Synthetic reel · Training profile");
    phaseSet("Preparing");
    try {
      const { id } = await api<{ id: string }>("/api/demo/analyze", {
        method: "POST",
        signal,
      });
      if (!signal.aborted) await observe(id, signal);
    } catch (e) {
      if (!signal.aborted) finish("Failed", message(e));
    }
  }
  async function upload() {
    if (!file) return;
    const limit = health?.upload_mb ?? 200;
    if (!file.size || file.size > limit * 1048576) {
      fail("Select a non-empty video up to " + limit + " MB.");
      return;
    }
    if (!/\.(mp4|mov|webm|avi|mkv)$/i.test(file.name)) {
      fail("Unsupported video extension.");
      return;
    }
    const signal = begin("upload");
    setTraining(false);
    setName(file.name);
    const form = new FormData();
    form.append("file", file);
    phaseSet("Uploading");
    try {
      const { id } = await api<{ id: string }>(
        "/api/video/analyze?camera=" +
          encodeURIComponent(profile) +
          "&threshold=" +
          threshold / 100 +
          (recheck ? "&recheck=true" : ""),
        {
          method: "POST",
          body: form,
          signal,
        },
      );
      if (!signal.aborted) await observe(id, signal);
    } catch (e) {
      if (!signal.aborted) finish("Failed", message(e));
    }
  }
  if (!visible && !busy) return null;
  const uploadMode = mode === "upload";
  const sampleMode =
    uploadMode &&
    (busy ? training : health?.demo && query.get("sample") === "1");
  const focused = result?.workers.find((w) => w.track === focus);
  const switchMode = () => {
    highlight(null);
    setResult(null);
    summarize(null);
    phaseSet("Idle");
    fail("");
    setChoice({ route: "", value: "" });
    setName("");
  };
  return (
    <>
      {!visible && busy && (
        <div role="status" className="session-bar">
          <Link
            href={
              sampleMode
                ? "/monitor?mode=upload&sample=1"
                : uploadMode
                  ? "/monitor?mode=upload"
                  : "/monitor"
            }
          >
            <Video size={16} />
            {running === "camera" ? "Camera in use" : phase} ·{" "}
            {result?.count ?? 0} incidents
          </Link>
          <Button size="sm" variant="outline" onClick={stop}>
            <Square />
            Stop
          </Button>
        </div>
      )}
      <div hidden={!visible}>
        <Heading
          title="Live monitoring"
          subtitle="Check worker equipment, restricted areas and visual proximity in each sample."
        >
          {busy ? (
            <span role="status">
              <Badge value={phase} />
            </span>
          ) : (
            <div className="segmented">
              <Link
                aria-current={!uploadMode ? "page" : undefined}
                onClick={switchMode}
                href="/monitor"
              >
                <Video size={16} />
                Webcam
              </Link>
              <Link
                aria-current={uploadMode && !sampleMode ? "page" : undefined}
                onClick={switchMode}
                href="/monitor?mode=upload"
              >
                <Upload size={16} />
                Video upload
              </Link>
              {health?.demo && health.sample_ready && (
                <Link
                  href="/monitor?mode=upload&sample=1"
                  aria-current={sampleMode ? "page" : undefined}
                  onClick={switchMode}
                >
                  Synthetic reel
                </Link>
              )}
            </div>
          )}
        </Heading>
        {result && result.count > 0 && (
          <Link
            className="notice"
            href={"/timeline?session=" + result.session_id}
          >
            <TriangleAlert size={16} />
            {result.count} flagged · Open risk timeline →
          </Link>
        )}
        {phase === "Complete" && result && !result.count && (
          <div className="notice">
            No alerts from this run. Check the worker observations and active
            zones below. Uncertain PPE stays unassessed.
          </div>
        )}
        <ErrorBox error={offline} retry={reload} />
        <ErrorBox error={error} />
        {error && !uploadMode && !busy && (
          <div className="actions flex-wrap">
            <Button asChild variant="outline" size="sm">
              <Link onClick={switchMode} href="/monitor?mode=upload">
                Use a recording
              </Link>
            </Button>
            {health?.demo && health.sample_ready && (
              <Button asChild size="sm">
                <Link onClick={switchMode} href="/monitor?mode=upload&sample=1">
                  Use synthetic reel
                </Link>
              </Button>
            )}
          </div>
        )}
        {!busy && current && (
          <div className="notice row flex-wrap">
            <span>
              Active video · {current.source}{" "}
              {current.progress != null ? current.progress + "%" : ""}
            </span>
            <Button
              size="sm"
              onClick={() => {
                setName(current.source);
                const sampleJob = current.camera === "training";
                rememberTab(sampleJob ? "sample" : "upload");
                router.replace(
                  sampleJob
                    ? "/monitor?mode=upload&sample=1"
                    : "/monitor?mode=upload",
                );
                setTraining(sampleJob);
                setProfile(
                  current.camera === "training" ? "upload" : current.camera,
                );
                distance(current.threshold * 100);
                setRecheck(!!current.recheck);
                void observe(current.id, begin("upload"));
              }}
            >
              Open analysis
            </Button>
          </div>
        )}
        {missing && (
          <div className="notice">
            <TriangleAlert size={17} /> Install the PPE checkpoint before
            starting analysis. <Link href="/settings">Setup instructions</Link>
          </div>
        )}
        <div className="monitor-grid">
          <div className="stack">
            <section
              className="panel viewer min-w-0"
              aria-label="Detection viewer"
            >
              <div className="row panel-title">
                <h2 className="truncate" title={name}>
                  {name || (uploadMode ? "Video analysis" : "Camera feed")}
                </h2>
                <div className="inline">
                  {focused && (
                    <button
                      type="button"
                      className="clear-focus"
                      onClick={() => highlight(null)}
                      aria-label="Clear worker focus"
                    >
                      W{focused.track} ×
                    </button>
                  )}
                  <Badge value={phase} />
                </div>
              </div>
              <div className="screen">
                <video
                  ref={video}
                  autoPlay
                  muted
                  playsInline
                  hidden={running !== "camera" || !!result}
                />
                {result ? (
                  <Image
                    width={result.width}
                    height={result.height}
                    unoptimized
                    src={src(result)}
                    alt="Latest frame with worker and PPE detections"
                  />
                ) : (
                  running !== "camera" && (
                    <>
                      <Blueprint />
                      <div className="crosshair">
                        <ScanLine size={36} />
                        <strong>
                          {busy
                            ? phase + "…"
                            : uploadMode
                              ? sampleMode
                                ? health?.sample_ready
                                  ? "Synthetic reel ready"
                                  : "Prepare the synthetic reel"
                                : "Select footage to analyze"
                              : "Camera on standby"}
                        </strong>
                      </div>
                    </>
                  )
                )}
                {result && focused && (
                  <Spotlight
                    box={focused.bbox}
                    width={result.width}
                    height={result.height}
                  />
                )}
              </div>
              <div className="row feed-footer">
                <span>
                  {result
                    ? result.offset == null
                      ? new Date(result.timestamp).toLocaleTimeString()
                      : "Video " + timecode(result.offset)
                    : "Waiting for frames"}
                </span>
                <span>
                  {result
                    ? result.workers.length +
                      " workers · " +
                      result.machinery.length +
                      " machines"
                    : "Target " + (health?.sample_fps ?? "—") + " samples/s"}
                </span>
              </div>
              {phase === "Complete" && result && result.count > 0 && (
                <ClipMoments result={result} />
              )}
            </section>
            <div className="panel padded">
              <div className="row flex-wrap">
                <h2>Worker detections</h2>
                <small>Latest sample · IDs last one session</small>
              </div>
              {!result?.workers.length ? (
                <p className="muted">
                  {result
                    ? "No workers detected in this sample."
                    : "Worker tracks and PPE confidence will appear here."}
                </p>
              ) : (
                <>
                  <small>
                    Select a worker to focus. Each item needs three consecutive
                    samples. Scores describe individual detections.
                  </small>
                  {result.workers.map((w) => (
                    <div className="worker" key={w.track}>
                      <button
                        type="button"
                        className="track-id"
                        aria-label={"Focus worker W" + w.track}
                        aria-pressed={focus === w.track}
                        onClick={() =>
                          highlight(focus === w.track ? null : w.track)
                        }
                      >
                        <ScanLine size={15} /> W{w.track} · {pct(w.confidence)}
                      </button>
                      <Assessment
                        state={w.state}
                        helmet={w.helmet}
                        vest={w.vest}
                      />
                      {w.zones.map((id) => (
                        <Badge
                          key={id}
                          value={
                            result.zones.find((z) => z.id === id)?.name ||
                            "Inside zone"
                          }
                        />
                      ))}
                      {w.near.map((id) => (
                        <span key={id} className="badge medium">
                          Near M{id} · check
                        </span>
                      ))}
                    </div>
                  ))}
                </>
              )}
            </div>
          </div>
          <div className="stack">
            <section className="panel padded controls">
              <h2>
                {sampleMode
                  ? "Synthetic reel"
                  : uploadMode
                    ? "Analyze a video"
                    : "Camera controls"}
              </h2>
              {uploadMode ? (
                <>
                  {sampleMode ? (
                    <div className="observations">
                      <strong>24 seconds · 8 synthetic stills</strong>
                      <span>
                        Real detections on repeated images. Tracks restart at
                        each cut. The training profile starts with a restricted
                        area.
                      </span>
                      <small>
                        Simuletic · CC BY-NC 4.0 · Noncommercial use only
                      </small>
                      {!health?.sample_ready && (
                        <small>
                          Run bash scripts/rehearse.sh --synthetic first.
                        </small>
                      )}
                    </div>
                  ) : (
                    <>
                      <label>
                        Zone profile
                        <select
                          disabled={busy}
                          value={profile}
                          onChange={(e) => setProfile(e.target.value)}
                        >
                          <option value="upload">Uploaded video</option>
                          {cameras?.map((c) => (
                            <option key={c.id} value={c.id}>
                              {c.name}
                            </option>
                          ))}
                        </select>
                      </label>
                      <label>
                        PPE analysis
                        <select
                          disabled={busy}
                          value={recheck ? "recheck" : "standard"}
                          onChange={(e) => {
                            setRecheck(e.target.value === "recheck");
                            switchMode();
                          }}
                        >
                          <option value="standard">
                            Standard · full frame
                          </option>
                          <option value="recheck">
                            Recheck upper body · experimental
                          </option>
                        </select>
                        <small>
                          {recheck
                            ? "Rechecks unresolved gear on up to two people per frame. Slower and may add false alerts."
                            : "One full-frame pass per sample. Missing evidence stays uncertain."}
                        </small>
                      </label>
                      <label className="file">
                        <FileVideo size={26} />
                        <strong>{file?.name || "Choose a video"}</strong>
                        <small>
                          MP4, MOV, AVI, MKV or WebM
                          <br />
                          Up to {health?.upload_mb ?? 200} MB · 30 min · 4K
                        </small>
                        <input
                          aria-label="Choose a video"
                          type="file"
                          disabled={busy}
                          accept="video/*,.mkv,.avi"
                          onChange={(e) => {
                            switchMode();
                            selectFile(e.target.files?.[0] || null);
                            fail("");
                          }}
                        />
                      </label>
                    </>
                  )}
                  {(busy || phase === "Complete") && (
                    <div>
                      <progress
                        max={100}
                        value={
                          phase === "Uploading"
                            ? undefined
                            : (progress ?? undefined)
                        }
                      />
                      <small>
                        {phase}{" "}
                        {phase !== "Uploading" && progress != null
                          ? progress + "%"
                          : ""}
                      </small>
                    </div>
                  )}
                </>
              ) : (
                <>
                  <label>
                    Video input
                    <select
                      disabled={busy}
                      value={selected}
                      onChange={(e) => {
                        switchMode();
                        setChoice({ route, value: e.target.value });
                      }}
                    >
                      <option value="default">Default webcam</option>
                      {cameras?.map((c) => (
                        <option value={c.id} key={c.id}>
                          {c.name}
                        </option>
                      ))}
                      {devices
                        .filter(
                          (d) =>
                            !cameras?.some((c) => c.device_id === d.deviceId),
                        )
                        .map((d, i) => (
                          <option
                            value={"device:" + d.deviceId}
                            key={d.deviceId}
                          >
                            {d.label || "Webcam " + (i + 1)}
                          </option>
                        ))}
                    </select>
                  </label>
                  <Button
                    disabled={busy || scanning}
                    onClick={scan}
                    variant="outline"
                  >
                    <RefreshCw />
                    {scanning ? "Scanning…" : "Scan for cameras"}
                  </Button>
                </>
              )}
              {sampleMode ? (
                <small>
                  Visual gap · 2.5% of frame diagonal. Check proximity in the
                  image only.
                </small>
              ) : (
                <>
                  <label>
                    Visual gap · {threshold}% of frame diagonal
                    <input
                      type="range"
                      aria-label="Proximity threshold"
                      disabled={busy}
                      min={0}
                      max={20}
                      step={0.5}
                      value={threshold}
                      onChange={(e) => distance(+e.target.value)}
                    />
                  </label>
                  <small>
                    Zero flags visual overlap only. Review recommended. No
                    physical distance is inferred.
                  </small>
                </>
              )}
              <Link className="more" href="/zones">
                Edit restricted zones →
              </Link>
              {busy ? (
                <Button
                  variant="destructive"
                  disabled={phase === "Cancelling"}
                  onClick={stop}
                >
                  <Square size={14} />
                  {phase === "Cancelling"
                    ? "Cancelling…"
                    : uploadMode
                      ? "Cancel analysis"
                      : "Stop monitoring"}
                </Button>
              ) : (
                <Button
                  disabled={
                    (scanning && !uploadMode) ||
                    !!missing ||
                    !health ||
                    (uploadMode && (sampleMode ? !health?.sample_ready : !file))
                  }
                  onClick={sampleMode ? sample : uploadMode ? upload : start}
                >
                  <Play />
                  {sampleMode
                    ? "Run sample analysis"
                    : uploadMode
                      ? "Analyze video"
                      : "Start monitoring"}
                </Button>
              )}
              <small>
                {sampleMode
                  ? "The synthetic reel stays on this computer."
                  : uploadMode
                    ? "The server deletes uploaded footage after processing."
                    : "Your browser will request permission. Stopping releases the camera."}{" "}
                Incident images use the configured evidence store.
              </small>
            </section>
            <section className="panel padded controls">
              <h2>Session summary</h2>
              {summary && (
                <div className="observations">
                  <div className="row">
                    <strong>Worker samples</strong>
                    <b>{summary.workers}</b>
                  </div>
                  <div className="row">
                    Helmet detected<strong>{summary.helmets}</strong>
                  </div>
                  <div className="row">
                    Vest detected<strong>{summary.vests}</strong>
                  </div>
                  <div className="row">
                    PPE assessed
                    <strong>
                      {summary.violation + summary.compliant} of{" "}
                      {summary.workers}
                    </strong>
                  </div>
                  <div className="row">
                    Uncertain<strong>{summary.uncertain}</strong>
                  </div>
                  <div className="row">
                    PPE violation samples<strong>{summary.violation}</strong>
                  </div>
                  <small>
                    Counts include repeated observations. A worker needs three
                    consistent samples for a PPE decision.
                  </small>
                </div>
              )}
              {result && (
                <>
                  <small>
                    Session {result.session_id.slice(0, 8)} ·{" "}
                    {result.zones.length} active zones
                  </small>
                  <div className="row">
                    Machines in frame<strong>{result.machinery.length}</strong>
                  </div>
                  {result.machinery.map((m) => (
                    <div key={m.id} className="row">
                      M{m.id} · {m.label}
                      <small>{pct(m.confidence)}</small>
                    </div>
                  ))}
                </>
              )}
              <div className="row">
                Workers in frame<strong>{result?.workers.length ?? "—"}</strong>
              </div>
              <div className="row">
                Incidents generated<strong>{result?.count ?? "—"}</strong>
              </div>
              <Button variant="outline" asChild>
                <Link
                  href={
                    result
                      ? "/incidents?session_id=" + result.session_id
                      : "/incidents"
                  }
                >
                  Review incidents
                </Link>
              </Button>
            </section>
          </div>
        </div>
      </div>
    </>
  );
}
