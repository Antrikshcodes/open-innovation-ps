"use client";
import { useState } from "react";
import Link from "next/link";
import { RotateCcw } from "lucide-react";
import { api, message } from "@/lib/api";
import { Dialog } from "./ui/dialog";
import { Button } from "./ui/button";
import { ErrorBox } from "./common";

export function DemoGuide({
  ready,
  session,
}: {
  ready: boolean;
  session?: string | null;
}) {
  const [confirm, show] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, fail] = useState("");
  async function reset() {
    setBusy(true);
    fail("");
    try {
      await api("/api/demo/reset", { method: "POST" });
      window.location.replace("/");
    } catch (e) {
      setBusy(false);
      fail(message(e));
    }
  }
  return (
    <section className="demo-guide panel" aria-label="Demo walkthrough">
      <div className="row w-full">
        <div className="eyebrow">Isolated demo · Local inference</div>
        <Button
          variant="ghost"
          size="sm"
          onClick={() => {
            fail("");
            show(true);
          }}
        >
          <RotateCcw /> Reset demo
        </Button>
      </div>
      <div>
        <h2>See the Risk. Prevent the Incident.</h2>
        <small>
          Find potential PPE and zone violations in site footage. Check the
          exact frame and record a response.
        </small>
      </div>
      <div className="actions">
        <Link
          aria-current={!session ? "step" : undefined}
          href={
            ready ? "/monitor?mode=upload&sample=1" : "/monitor?mode=upload"
          }
        >
          <b>1</b>
          {ready ? "Try synthetic reel" : "Analyze a clip"}
        </Link>
        <Link
          aria-current={session ? "step" : undefined}
          href={session ? "/timeline?session=" + session : "/timeline"}
        >
          <b>2</b>Review timeline
        </Link>
        <Link href="/reports">
          <b>3</b>Export report
        </Link>
      </div>
      {!ready && (
        <small>
          For the optional synthetic reel, run{" "}
          <code>bash scripts/rehearse.sh --synthetic</code> before presenting.
        </small>
      )}
      {confirm && (
        <Dialog
          title="Start a fresh demo?"
          description="This switches all connected demo tabs to an empty local workspace. Earlier evidence stays on this computer. Normal records are untouched."
          close={() => {
            if (!busy) show(false);
          }}
        >
          <ErrorBox error={error} />
          <div className="actions mt-5">
            <Button
              disabled={busy}
              variant="outline"
              onClick={() => show(false)}
            >
              Cancel
            </Button>
            <Button disabled={busy} onClick={reset}>
              {busy ? "Resetting…" : "Start fresh"}
            </Button>
          </div>
        </Dialog>
      )}
    </section>
  );
}
