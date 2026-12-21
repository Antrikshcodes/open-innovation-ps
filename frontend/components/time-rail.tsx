import { frameLabel, moments, type Flag } from "@/lib/timeline";
export function TimeRail({
  items,
  index,
  pick,
}: {
  items: Flag[];
  index: number;
  pick: (n: number) => void;
}) {
  const groups = moments(items);
  const selected = items[index];
  return (
    <div className="time-track">
      <div className="row">
        <span>
          {selected.offset === null ? "Recorded time · UTC" : "Video offset"}
        </span>
        <strong>{frameLabel(selected)}</strong>
      </div>
      <div className="time-marks" aria-label="Flagged moments" role="group">
        {groups.map(({ time, indices }) => {
          const first = items[indices[0]];
          const chosen = indices.includes(index);
          const label =
            frameLabel(first) +
            " · " +
            indices.length +
            (indices.length === 1 ? " alert" : " alerts");
          return (
            <button
              type="button"
              key={time}
              title={label}
              aria-label={label}
              aria-pressed={chosen}
              onClick={() => pick(indices[0])}
            >
              <span>{indices.length > 1 ? "×" + indices.length : ""}</span>
              <i />
              <small>{frameLabel(first).split(".")[0]}</small>
            </button>
          );
        })}
      </div>
    </div>
  );
}
