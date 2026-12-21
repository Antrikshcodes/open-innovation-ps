"use client";
import { useState } from "react";
import {
  RefreshCw,
  Cpu,
  Server,
  SlidersHorizontal,
  BookOpen,
} from "lucide-react";
import { useSystem } from "@/components/shell";
import { Button } from "@/components/ui/button";
import { Heading, Badge, ErrorBox } from "@/components/common";
import type { Access } from "@/components/auth";
import { API, message, api, useData } from "@/lib/api";

export default function Settings() {
  const {
    data: access,
    error: storageError,
    reload: retryStorage,
  } = useData<Access>("/api/auth/status");
  const { health, error, reload, interval, setRefresh } = useSystem();
  const [busy, set] = useState(false),
    [failure, fail] = useState("");
  async function check() {
    set(true);
    fail("");
    try {
      await api("/api/model/load", { method: "POST" });
    } catch (e) {
      fail(message(e));
    } finally {
      set(false);
      reload();
    }
  }
  return (
    <>
      <Heading
        title="Settings"
        subtitle="Configure this workspace and check the detection engine."
      >
        <Button
          variant="outline"
          onClick={() => {
            fail("");
            retryStorage();
            reload();
          }}
        >
          <RefreshCw />
          Refresh status
        </Button>
      </Heading>
      <ErrorBox error={error || storageError} />
      <div className="settings-grid">
        <section className="panel padded controls">
          <h2>
            <Server size={19} />
            Backend
          </h2>
          <div className="row">
            FastAPI
            <Badge value={health ? "Online" : error ? "Offline" : "Checking"} />
          </div>
          <code>{API}</code>
          <div className="row">
            Storage
            <strong>
              {!access
                ? storageError
                  ? "Unavailable"
                  : "Checking…"
                : access.storage === "supabase"
                  ? "Supabase"
                  : "Local SQLite"}
            </strong>
          </div>
          <div className="row">
            Upload limit
            <strong>{health ? health.upload_mb + " MB" : "—"}</strong>
          </div>
          <div className="row">
            Target sample rate
            <strong>{health ? health.sample_fps + " fps" : "—"}</strong>
          </div>
          <a
            className="more"
            href={API + "/docs"}
            target="_blank"
            rel="noreferrer"
          >
            Open API reference ↗
          </a>
        </section>
        <section className="panel padded controls">
          {health?.demo && (
            <small role="status">
              Isolated demo · OpenCV CPU · Local questions only
            </small>
          )}
          <h2>
            <Cpu size={19} />
            PPE detector
          </h2>
          <div className="row">
            YOLOv8s · {health?.model.checkpoint || "BuildVision"}
            <Badge value={health?.model.state || "Unknown"} />
          </div>
          <div className="row">
            Inference runtime
            <strong>
              {health?.model.state === "ready"
                ? health.model.engine +
                  " · " +
                  health.model.device.toUpperCase()
                : "Awaiting load"}
            </strong>
          </div>
          <small>
            Checks for helmets and safety vests. Only repeated explicit negative
            detections trigger incidents.
          </small>
          {health?.model.thresholds && (
            <details>
              <summary className="cursor-pointer">
                Confidence thresholds
              </summary>
              {Object.entries(health.model.thresholds).map(([name, n]) => (
                <div key={name} className="row">
                  <span className="capitalize">
                    {name === "negative" ? "Explicit missing PPE" : name}
                  </span>
                  <strong>{Math.round(100 * n)}%</strong>
                </div>
              ))}
              <small>
                Set thresholds in the root .env file and restart FastAPI. Device
                selection alone does not verify inference.
              </small>
            </details>
          )}
          <ErrorBox error={failure || health?.model.error || ""} />
          <Button variant="outline" disabled={!health || busy} onClick={check}>
            {busy ? "Loading…" : "Load and verify model"}
          </Button>
        </section>
        <section className="panel padded controls">
          <h2>
            <SlidersHorizontal size={19} />
            Preferences
          </h2>
          <label>
            Dashboard refresh
            <select
              value={interval}
              onChange={(e) => setRefresh(+e.target.value)}
            >
              {[2, 5, 10, 30].map((n) => (
                <option value={n * 1000} key={n}>
                  Every {n} seconds
                </option>
              ))}
            </select>
          </label>
          <small>
            Saved in this browser. The live stream has its own sampling rate.
          </small>
          <Button
            variant="outline"
            onClick={() => setRefresh(5000)}
            disabled={interval === 5000}
          >
            Restore default
          </Button>
        </section>
        <section className="panel padded controls">
          <h2>Workspace access</h2>
          {access?.storage === "supabase" ? (
            <>
              <p>
                Supabase Auth, PostgreSQL and private evidence storage are
                active.
              </p>
              <Button
                variant="outline"
                onClick={async () => {
                  try {
                    await api("/api/auth/logout", { method: "POST" });
                    window.location.reload();
                  } catch (e) {
                    fail(message(e));
                  }
                }}
              >
                Sign out
              </Button>
            </>
          ) : (
            <>
              <p>
                SQLite and local evidence are active. This workspace has no
                sign-in.
              </p>
              <small>
                To enable cloud storage, apply all four migrations, add the
                Supabase URL, publishable key, server database URL and operator
                ID in the root .env file, then set SITEGUARD_STORAGE=supabase
                and restart.
              </small>
            </>
          )}
          <a
            className="more"
            href="https://github.com/Antrikshcodes/open-innovation-ps/blob/main/docs/CLOUD.md"
            target="_blank"
            rel="noreferrer"
          >
            Cloud setup guide ↗
          </a>
        </section>
        <section className="panel padded controls">
          <h2>
            <BookOpen size={19} />
            Local setup
          </h2>
          <p>
            From the backend directory with your Python environment active,
            install the checkpoint and start the API.
          </p>
          <code>
            python download_model.py
            <br />
            python -m uvicorn app.main:app --host 127.0.0.1
          </code>
          <small>
            Set SITEGUARD_ENGINE, SITEGUARD_DEVICE, SITEGUARD_UPLOAD_MB and
            SITEGUARD_SAMPLE_FPS in the root .env file. Restart FastAPI after
            changing them.
          </small>
        </section>
      </div>
    </>
  );
}
