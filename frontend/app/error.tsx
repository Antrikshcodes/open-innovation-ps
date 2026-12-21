"use client";
import Link from "next/link";
import { Button } from "@/components/ui/button";
export default function ErrorPage({ reset }: { reset: () => void }) {
  return (
    <section className="panel padded controls" role="alert">
      <h2>This view could not load</h2>
      <p>
        Retry this page or return to the safety overview. Check monitoring
        status before starting another session.
      </p>
      <div className="actions">
        <Button onClick={reset}>Retry view</Button>
        <Button variant="outline" asChild>
          <Link href="/">Overview</Link>
        </Button>
      </div>
    </section>
  );
}
