import type { Incident } from "./api";
export type Flag = Pick<
  Incident,
  | "id"
  | "source"
  | "type"
  | "status"
  | "severity"
  | "timestamp"
  | "offset"
  | "worker_id"
  | "zone_name"
  | "machine"
  | "machine_id"
  | "description"
  | "confidence"
  | "bbox"
> & { evidence: string };
export type Session = {
  id: string;
  source: string;
  started: string;
  ended: string | null;
  camera_id: string;
  incidents: number;
};
export type Timeline = {
  active: boolean;
  session: Session;
  summary: {
    total: number;
    pending: number;
    tracks: number;
    high_open: number;
  };
  items: Flag[];
};

export function timecode(seconds: number) {
  const ms = Math.round(Math.max(0, seconds) * 1000);
  return (
    [Math.floor(ms / 60000), Math.floor(ms / 1000) % 60]
      .map((n) => String(n).padStart(2, "0"))
      .join(":") +
    "." +
    String(ms % 1000).padStart(3, "0")
  );
}
export function frameLabel(flag: Pick<Flag, "offset" | "timestamp">) {
  return flag.offset == null
    ? new Date(flag.timestamp).toISOString().slice(11, 23)
    : timecode(flag.offset);
}
export function moments(items: Flag[]) {
  const groups = new Map<number, number[]>();
  items.forEach((item, index) => {
    const time = item.offset ?? Date.parse(item.timestamp) / 1000;
    const bucket = groups.get(time) ?? [];
    bucket.push(index);
    groups.set(time, bucket);
  });
  return Array.from(groups, ([time, indices]) => ({ time, indices }));
}
