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
import { API, message, api } from "@/lib/api";

export default function Settings() {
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
            reload();
          }}
        >
          <RefreshCw />
          Refresh status
        </Button>
      </Heading>
      <ErrorBox error={error} />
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
            Storage<strong>Local SQLite</strong>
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
          <h2>
            <Cpu size={19} />
            PPE detector
          </h2>
          <div className="row">
            YOLOv8n · Construction
            <Badge value={health?.model.state || "Unknown"} />
          </div>
          <div className="row">
            Compute device
            <strong>{health?.model.device.toUpperCase() || "—"}</strong>
          </div>
          <small>
            Checks for helmets and safety vests. Only repeated explicit negative
            detections trigger incidents.
          </small>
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
            Set SITEGUARD_DEVICE, SITEGUARD_UPLOAD_MB and SITEGUARD_SAMPLE_FPS
            in the root .env file. Restart FastAPI after changing them.
          </small>
        </section>
      </div>
    </>
  );
}
