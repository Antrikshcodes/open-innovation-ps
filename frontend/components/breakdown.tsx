"use client";
import { useState } from "react";
import {
  ResponsiveContainer,
  CartesianGrid,
  XAxis,
  YAxis,
  BarChart,
  Bar,
  Tooltip,
  Legend,
} from "recharts";
import { ChartColumn } from "lucide-react";
import { useData, type Analytics } from "@/lib/api";
import { PanelTitle, Empty, ErrorBox } from "./common";
import { useSystem } from "./shell";

export function Ranking({
  items,
  title,
}: {
  items: Record<string, number>;
  title: string;
}) {
  const list = Object.entries(items).sort((a, b) => b[1] - a[1]);
  return (
    <section className="panel">
      <PanelTitle title={title} />
      {list.length ? (
        <div className="ranks">
          {list.map(([name, count]) => (
            <div key={name}>
              <div className="row">
                <span>{name}</span>
                <strong>{count}</strong>
              </div>
              <div className="rank-track">
                <div style={{ width: (100 * count) / list[0][1] + "%" }} />
              </div>
            </div>
          ))}
        </div>
      ) : (
        <Empty
          icon={ChartColumn}
          title="No records"
          body="No matching incidents in this period."
        />
      )}
    </section>
  );
}
export function Breakdown({ days, end }: { days: number; end: string }) {
  const [week, toggle] = useState(false);
  const { interval } = useSystem();
  const { data, error, reload } = useData<Analytics>(
    "/api/analytics?days=" + days + (end ? "&end=" + end : ""),
    interval,
  );
  if (!data) return <ErrorBox error={error} retry={reload} />;
  const rows = week ? data.weekly : data.daily;
  return (
    <>
      <section className="panel">
        <PanelTitle title="Incident categories">
          <div className="segmented">
            <button aria-pressed={!week} onClick={() => toggle(false)}>
              Daily
            </button>
            <button aria-pressed={week} onClick={() => toggle(true)}>
              Weekly
            </button>
          </div>
        </PanelTitle>
        {!data.total ? (
          <Empty
            icon={ChartColumn}
            title="No incidents in this period"
            body="Helmet, vest, zone and visual risk counts will appear here."
          />
        ) : (
          <div className="plot wide-chart">
            <ResponsiveContainer width="100%" height="100%" minWidth={0}>
              <BarChart data={rows} margin={{ left: -18, right: 18 }}>
                <CartesianGrid vertical={false} strokeDasharray="3 4" />
                <XAxis
                  dataKey="day"
                  tickFormatter={(d) => d.slice(5)}
                  minTickGap={18}
                  tick={{ fontSize: 11 }}
                />
                <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Legend iconType="circle" iconSize={8} />
                {["helmets", "vests", "zones", "proximity"].map((key, i) => (
                  <Bar
                    isAnimationActive={false}
                    dataKey={key}
                    key={key}
                    stackId="incidents"
                    name={["Helmet", "Vest", "Zones", "Proximity"][i]}
                    fill={["#ff8a32", "#52667c", "#139778", "#bf5150"][i]}
                    maxBarSize={38}
                  />
                ))}
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}
        <small className="px-5 pb-5">
          {week
            ? "Week starting Monday. Partial weeks include only dates in the selected period."
            : "UTC analysis dates."}{" "}
          {data.reviewed} reviewed or resolved · {data.dismissed} dismissed and
          excluded
        </small>
      </section>
      <div className="settings-grid">
        <Ranking items={data.cameras} title="Incidents by camera" />
        <Ranking items={data.zones} title="Restricted zones" />
        <Ranking items={data.severity} title="Severity" />
        <Ranking items={data.status} title="Review progress" />
      </div>
    </>
  );
}
