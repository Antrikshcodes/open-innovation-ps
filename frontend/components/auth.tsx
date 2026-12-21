"use client";
import { useEffect, useState } from "react";
import { LockKeyhole } from "lucide-react";
import { useData, save, message } from "@/lib/api";
import { Button } from "./ui/button";
import { ErrorBox } from "./common";
export type Access = { storage: "local" | "supabase"; authenticated: boolean };
export default function Auth({ children }: { children: React.ReactNode }) {
  const { data, error, reload } = useData<Access>("/api/auth/status", 30000);
  const [pending, set] = useState(false),
    [failure, fail] = useState("");
  useEffect(() => {
    window.addEventListener("siteguard:signin", reload);
    return () => window.removeEventListener("siteguard:signin", reload);
  }, [reload]);
  if (!data && !error)
    return <main className="loading">Connecting to SiteGuard…</main>;
  if (!data)
    return (
      <main className="loading">
        <ErrorBox
          error={error || "Unable to check workspace access."}
          retry={reload}
        />
      </main>
    );
  if (data.authenticated) return children;
  return (
    <div className="grid min-h-dvh place-items-center p-5">
      <form
        className="panel controls padded w-full max-w-sm"
        onSubmit={async (e) => {
          e.preventDefault();
          const fields = Object.fromEntries(new FormData(e.currentTarget));
          set(true);
          fail("");
          try {
            await save("/api/auth/login", fields);
            reload();
          } catch (e) {
            fail(message(e));
          } finally {
            set(false);
          }
        }}
      >
        <span className="tile-icon orange">
          <LockKeyhole size={20} />
        </span>
        <h1>SiteGuard AI</h1>
        <p className="muted">
          Sign in with the Supabase operator account assigned to this
          workstation.
        </p>
        <label>
          Email
          <input name="email" type="email" autoComplete="username" required />
        </label>
        <label>
          Password
          <input
            name="password"
            type="password"
            autoComplete="current-password"
            required
          />
        </label>
        <ErrorBox error={failure} />
        <Button disabled={pending}>
          {pending ? "Signing in…" : "Sign in"}
        </Button>
      </form>
    </div>
  );
}
