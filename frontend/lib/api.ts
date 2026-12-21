"use client";
import { useCallback, useEffect, useState } from "react";

const normalAPI = (
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000"
).replace(/\/$/, "");
// The rehearsal console always targets its companion loopback process.
export const API =
  typeof window !== "undefined" && window.location.port === "3100"
    ? "http://127.0.0.1:8100"
    : normalAPI;
export type Health = {
  sample_ready: boolean;
  demo: boolean;
  assistant: boolean;
  status: string;
  model: {
    state: "missing" | "installed" | "ready" | "error";
    device: string;
    error: string | null;
    engine: string;
    checkpoint: string;
    thresholds?: Record<string, number>;
  };
  upload_mb: number;
  sample_fps: number;
};
export type Camera = {
  id: string;
  device_id: string;
  name: string;
  location: string;
  status: string;
};
export type Incident = {
  camera_id: string | null;
  session_id: string | null;
  zone_id: string | null;
  zone_name: string | null;
  worker_id: number | null;
  machine_id: number | null;
  machine: string | null;
  notes: string | null;
  resolution: string | null;
  resolved_at: string | null;
  reviews?: {
    id: string;
    timestamp: string;
    notes: string;
    resolution: string;
    status: string;
  }[];
  id: string;
  timestamp: string;
  source: string;
  type: string;
  confidence: number;
  severity: string;
  status: string;
  description: string;
  evidence: string | null;
  offset: number | null;
  bbox: number[] | null;
};
export type List = { total: number; items: Incident[] };
export type Active = {
  id: string;
  source: string;
  camera: string;
  started: string;
  count: number;
  workers: number;
  machines: number;
  threshold: number;
};
export type Stats = {
  active: Active[];
  workers: number;
  sessions: number;
  total: number;
  pending: number;
  compliance: number | null;
  uncertain: number;
  compliant: number;
  violation: number;
  cameras: Camera[];
  distribution: Record<string, number>;
  recent: Incident[];
  events: { message: string; timestamp: string }[];
  trend: { day: string; incidents: number; compliance: number | null }[];
};
export type Match = {
  label: string;
  confidence: number | null;
  samples?: number;
  reason?: string | null;
  rechecked?: boolean;
  source_bbox?: number[] | null;
};
export type Result = {
  source_width?: number;
  source_height?: number;
  width: number;
  height: number;
  session_id: string;
  camera_id: string;
  machinery: { id: number; label: string; confidence: number }[];
  zones: Zone[];
  workers: {
    zones: string[];
    near: number[];
    track: number;
    source_bbox?: number[];
    bbox: number[];
    state: string;
    helmet: Match;
    vest: Match;
    confidence: number;
  }[];
  incidents: Incident[];
  count: number;
  preview: string;
  offset: number | null;
  timestamp: string;
};
export type Job = {
  id: string;
  source: string;
  state: string;
  latest: Result | null;
  progress: number | null;
  samples: number;
  summary: {
    workers: number;
    helmets: number;
    vests: number;
    uncertain: number;
    compliant: number;
    violation: number;
  };
  error: string | null;
};

export function message(e: unknown) {
  return e instanceof Error ? e.message : "Unexpected error. Please retry.";
}
export function dateTime(s: string) {
  return new Date(s).toLocaleString("en-GB", {
    day: "numeric",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
  });
}
export const pct = (n: number) => Math.round(n * 100) + "%";
export async function api<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  let r: Response;
  try {
    r = await fetch(API + path, {
      credentials: "include",
      cache: "no-store",
      ...options,
      signal: AbortSignal.any([
        AbortSignal.timeout(options.body instanceof FormData ? 180000 : 30000),
        ...(options.signal ? [options.signal] : []),
      ]),
    });
  } catch (e) {
    if (e instanceof TypeError)
      throw Error("API unavailable. Start FastAPI on " + API + " and retry.");
    throw e;
  }
  if (r.status === 401 && path !== "/api/auth/login")
    window.dispatchEvent(new Event("siteguard:signin"));
  if (!r.ok) {
    const d = (await r.json().catch(() => ({}))).detail;
    throw Error(
      typeof d === "string"
        ? d
        : d?.[0]?.msg || "Request failed (" + r.status + ")",
    );
  }
  return r.status === 204 ? (undefined as T) : r.json();
}
export function save<T>(path: string, data: unknown, method = "POST") {
  return api<T>(path, {
    method,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
}
export function useData<T>(path: string | null, interval = 0) {
  const [state, set] = useState<{ path?: string; data?: T; error?: string }>(
    {},
  );
  const [key, bump] = useState(0);
  const reload = useCallback(() => bump((k) => k + 1), []);
  useEffect(() => {
    if (!path) return;
    const controller = new AbortController();
    let closed = false,
      timer: number;
    async function read(url: string) {
      try {
        const data = await api<T>(url, { signal: controller.signal });
        if (!closed)
          set((prev) =>
            prev.path === url &&
            !prev.error &&
            JSON.stringify(prev.data) === JSON.stringify(data)
              ? prev
              : { path: url, data },
          );
      } catch (e) {
        if (!closed) set({ path: url, error: message(e) });
      } finally {
        if (!closed && interval)
          timer = window.setTimeout(() => read(url), interval);
      }
    }
    read(path);
    if (interval) window.addEventListener("siteguard:refresh", reload);
    return () => {
      window.removeEventListener("siteguard:refresh", reload);
      closed = true;
      controller.abort();
      clearTimeout(timer);
    };
  }, [key, path, interval, reload]);
  return { ...(state.path === path ? state : {}), reload };
}
export async function discover() {
  if (!navigator.mediaDevices?.getUserMedia)
    throw Error("Webcams require localhost or HTTPS and a supported browser.");
  const stream = await navigator.mediaDevices.getUserMedia({
    video: true,
    audio: false,
  });
  try {
    return (await navigator.mediaDevices.enumerateDevices()).filter(
      (c) => c.kind === "videoinput" && c.deviceId,
    );
  } finally {
    stream.getTracks().forEach((t) => t.stop());
  }
}
export function cameraError(error: unknown) {
  if (error instanceof DOMException) {
    if (error.name === "NotAllowedError")
      return "Camera access denied. Allow camera access for this site in browser and macOS settings.";
    if (["NotFoundError", "OverconstrainedError"].includes(error.name))
      return "Camera unavailable. Check its connection and scan again.";
    if (error.name === "NotReadableError")
      return "Camera busy or disconnected. Close other camera apps and retry.";
  }
  return message(error);
}
export type Point = [number, number];
export type Zone = {
  id: string;
  camera_id: string;
  name: string;
  enabled: boolean;
  severity: string;
  points: Point[];
  reference: string;
};
type Bucket = {
  day: string;
  total: number;
  helmets: number;
  vests: number;
  zones: number;
  proximity: number;
};
export type Analytics = {
  start: string;
  end: string;
  total: number;
  reviewed: number;
  dismissed: number;
  categories: Record<string, number>;
  severity: Record<string, number>;
  status: Record<string, number>;
  cameras: Record<string, number>;
  zones: Record<string, number>;
  daily: Bucket[];
  weekly: Bucket[];
};
