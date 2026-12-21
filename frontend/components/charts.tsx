"use client";
import { useState } from "react";
import {
  AreaChart,
  Area,
  ResponsiveContainer,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  PieChart,
  Pie,
} from "recharts";
import { PanelTitle } from "./common";
import type { Stats } from "@/lib/api";
const dayLabel = new Intl.DateTimeFormat("en-GB", {
  day: "numeric",
  month: "short",
  timeZone: "UTC",
});
const colors = ["#ff8a32", "#52667c", "#139778", "#bf5150"];
export function Range({
  days,
  set,
}: {
  days: number;
  set: (n: number) => void;
}) {
  return (
    <select
      aria-label="Analysis period"
      value={days}
      onChange={(e) => set(+e.target.value)}
    >
      {[7, 14, 30, 90].map((n) => (
        <option value={n} key={n}>
          {n} days
        </option>
      ))}
    </select>
  );
}
function Trend({
  s,
  metric,
}: {
  s: Stats;
  metric: "incidents" | "compliance";
}) {
  const rate = metric === "compliance";
  const data = s.trend.map((t) => ({
    ...t,
    day: dayLabel.format(new Date(t.day + "T00:00:00Z")),
  }));
  const empty = rate
    ? s.compliance === null
    : !Object.keys(s.distribution).length;
  return (
    <div className="plot">
      <ResponsiveContainer width="100%" height="100%" minWidth={0}>
        <AreaChart
          data={data}
          margin={{ top: 10, right: 20, left: -16, bottom: 0 }}
        >
          <CartesianGrid
            strokeDasharray="4 4"
            vertical={false}
            stroke="#e5e8ea"
          />
          <XAxis
            dataKey="day"
            tickLine={false}
            axisLine={false}
            tickMargin={10}
            minTickGap={15}
            tick={{ fontSize: 11, fill: "#77818a" }}
          />
          <YAxis
            axisLine={false}
            tickLine={false}
            allowDecimals={false}
            domain={rate ? [0, 100] : [0, empty ? 4 : "auto"]}
            unit={rate ? "%" : ""}
            tick={{ fontSize: 11, fill: "#77818a" }}
          />
          {!empty && (
            <Tooltip contentStyle={{ fontSize: 12, borderRadius: 8 }} />
          )}
          {!empty && (
            <Area
              type="linear"
              name={rate ? "PPE compliance" : "Incidents"}
              dataKey={metric}
              unit={rate ? "%" : ""}
              stroke={rate ? "#178464" : "#f47d27"}
              strokeWidth={2.5}
              fill={rate ? "#ebf7f1" : "#fff3e9"}
              dot={
                data.length < 15 || rate
                  ? { r: 3, fill: "white", strokeWidth: 2 }
                  : false
              }
            />
          )}
        </AreaChart>
      </ResponsiveContainer>
      {empty && (
        <span className="plot-note">
          {rate
            ? "No assessed workers in this period"
            : "No incidents in this period"}
        </span>
      )}
    </div>
  );
}
function Distribution({ s }: { s: Stats }) {
  const items = [
    "Helmet not detected",
    "Vest not detected",
    "Restricted zone entry",
    "Potential proximity risk",
  ].map((name, i) => ({
    name,
    value: s.distribution[name] || 0,
    fill: colors[i],
  }));
  const total = items.reduce((n, d) => n + d.value, 0);
  return (
    <section className="panel">
      <PanelTitle title="Violation distribution" />
      <div className="distribution">
        <div className={"donut" + (!total ? " ring-empty" : "")}>
          {!!total && (
            <PieChart width={144} height={144}>
              <Pie
                data={items}
                dataKey="value"
                nameKey="name"
                innerRadius={53}
                outerRadius={69}
                paddingAngle={2}
                stroke="none"
              />
            </PieChart>
          )}
          <div>
            <strong>{total}</strong>
            <small>Incidents</small>
          </div>
        </div>
        <div className="legend">
          {items.map((d) => (
            <div className="row" key={d.name}>
              <i style={{ background: d.fill }} />
              {d.name}
              <strong>{d.value}</strong>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
export function Charts({ s, full = false }: { s: Stats; full?: boolean }) {
  const [metric, choose] = useState<"incidents" | "compliance">("incidents");
  return (
    <>
      <div className="split">
        <section className="panel">
          <PanelTitle title={full ? "Incident trends" : "Safety trends"}>
            {!full && (
              <div className="segmented">
                <button
                  aria-pressed={metric === "incidents"}
                  onClick={() => choose("incidents")}
                >
                  Incidents
                </button>
                <button
                  aria-pressed={metric === "compliance"}
                  onClick={() => choose("compliance")}
                >
                  PPE compliance
                </button>
              </div>
            )}
          </PanelTitle>
          <Trend s={s} metric={metric} />
        </section>
        <Distribution s={s} />
      </div>
      {full && (
        <section className="panel">
          <PanelTitle title="PPE compliance">
            <small>Known observations only</small>
          </PanelTitle>
          <Trend s={s} metric="compliance" />
        </section>
      )}
    </>
  );
}
