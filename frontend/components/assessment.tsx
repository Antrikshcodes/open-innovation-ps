import { pct, type Match } from "@/lib/api";

function Cue({ item, gear }: { item: Match; gear: string }) {
  const pending = item.samples !== undefined && item.samples < 3;
  const negative = item.label.includes(" not detected");
  return (
    <div className="cue">
      <b>
        {item.confidence === null
          ? gear + " uncertain"
          : negative && pending
            ? "Possible missing " + gear.toLowerCase()
            : item.label}
      </b>
      <small>
        {item.confidence === null ? (
          item.reason || "No matching cue"
        ) : (
          <>
            {pct(item.confidence)} ·{" "}
            {pending ? item.samples + "/3 samples" : "Model score"}
            {item.rechecked && " · Upper-body crop"}
          </>
        )}
      </small>
    </div>
  );
}

export function Assessment({
  state,
  helmet,
  vest,
}: {
  state: string;
  helmet: Match;
  vest: Match;
}) {
  const status =
    state === "compliant"
      ? "compliant"
      : state === "violation"
        ? "violation"
        : "uncertain";
  return (
    <>
      <span className={"badge " + status}>
        {status === "uncertain" ? "Unable to determine" : "PPE " + status}
      </span>
      <div className="cue-pair">
        <Cue gear="Helmet" item={helmet} />
        <Cue gear="Vest" item={vest} />
      </div>
    </>
  );
}
