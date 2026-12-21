import Link from "next/link";
import { ArrowUpRight } from "lucide-react";
import { useData, type Result } from "@/lib/api";
import { moments, frameLabel, type Flag, type Timeline } from "@/lib/timeline";
import { ErrorBox } from "./common";

export function ClipLinks({
  items,
  session,
  total,
}: {
  items: Flag[];
  session: string;
  total: number;
}) {
  if (!items.length) return null;
  const groups = moments(items);
  return (
    <div className="clip-links">
      <div className="row flex-wrap">
        <strong>Review by video time</strong>
        <small>
          {total > items.length
            ? "First " + items.length + " of " + total + " alerts"
            : "Select a time to inspect the evidence"}
        </small>
      </div>
      <div
        role="group"
        className="moment-list"
        aria-label="Flagged video moments"
      >
        {groups.map(({ time, indices }) => {
          const first = items[indices[0]];
          const label = frameLabel(first);
          return (
            <Link
              key={time}
              prefetch={false}
              aria-label={
                "Review " +
                label +
                " · " +
                indices.length +
                (indices.length === 1 ? " alert" : " alerts")
              }
              href={
                "/timeline?session=" +
                encodeURIComponent(session) +
                "&alert=" +
                encodeURIComponent(first.id)
              }
            >
              <span>{label.replace(/\.000$/, "")}</span>
              <b>×{indices.length}</b>
              <ArrowUpRight size={13} aria-hidden />
            </Link>
          );
        })}
      </div>
    </div>
  );
}
export default function ClipMoments({ result }: { result: Result }) {
  // Fetch one bounded page of metadata. Only the timeline loads a saved JPEG.
  const { data, error, reload } = useData<Timeline>(
    "/api/sessions/" +
      encodeURIComponent(result.session_id) +
      "/timeline?limit=60",
  );
  if (error) return <ErrorBox error={error} retry={reload} />;
  return data ? (
    <ClipLinks
      items={data.items}
      session={result.session_id}
      total={data.summary.total}
    />
  ) : (
    <p className="p-4 muted" role="status">
      Loading flagged moments…
    </p>
  );
}
