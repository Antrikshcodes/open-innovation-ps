"use client";
import { Suspense, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { ChevronRight, Search, ShieldCheck } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Heading, Empty, Badge, ErrorBox } from "@/components/common";
import { useSystem } from "@/components/shell";
import IncidentDetail from "@/components/incident-detail";
import { type List, dateTime, pct, useData } from "@/lib/api";

function Register() {
  const router = useRouter(),
    params = useSearchParams();
  const { interval } = useSystem();
  const [q, query] = useState("");
  const id = params.get("id");
  const limit = 15,
    offset = Number(params.get("offset")) || 0;
  const request = new URLSearchParams(params);
  request.delete("id");
  request.set("q", q);
  request.set("limit", String(limit));
  const { data, error, reload } = useData<List>(
    "/api/incidents?" + request,
    interval,
  );
  function change(key: string, value: string) {
    const url = new URLSearchParams(params);
    if (key !== "id") url.delete("offset");
    if (value) url.set(key, value);
    else url.delete(key);
    router.replace("/incidents?" + url, { scroll: false });
  }
  const filters = {
    type: ["Helmet not detected", "Vest not detected"],
    severity: ["High", "Medium"],
    status: ["Open", "Reviewed", "Dismissed"],
  };
  return (
    <>
      <Heading
        title="Incidents"
        subtitle="Investigate PPE alerts and review supporting evidence."
      />
      <section className="panel register">
        <div className="filters">
          <label className="search">
            <Search size={17} />
            <input
              value={q}
              maxLength={120}
              placeholder="Search ID, camera or incident"
              aria-label="Search incidents"
              onChange={(e) => {
                query(e.target.value);
                if (offset) change("offset", "");
              }}
            />
          </label>
          {Object.entries(filters).map(([key, options]) => (
            <select
              key={key}
              aria-label={key}
              value={params.get(key) || ""}
              onChange={(e) => change(key, e.target.value)}
            >
              <option value="">
                All{" "}
                {key === "status"
                  ? "statuses"
                  : key === "severity"
                    ? "severities"
                    : "types"}
              </option>
              {options.map((o) => (
                <option key={o}>{o}</option>
              ))}
            </select>
          ))}
          <Button
            variant="ghost"
            onClick={() => {
              query("");
              router.replace("/incidents");
            }}
          >
            Reset
          </Button>
        </div>
        <ErrorBox error={error} retry={reload} />
        {!data && !error && <div className="loading">Loading incidents…</div>}
        {data && (
          <>
            <div className="table-scroll">
              <table>
                <thead>
                  <tr>
                    {[
                      "Incident",
                      "Source",
                      "Timestamp",
                      "Confidence",
                      "Severity",
                      "Status",
                      "",
                    ].map((n) => (
                      <th key={n}>{n}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {data.items.map((i) => (
                    <tr key={i.id} onClick={() => change("id", i.id)}>
                      <td>
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            change("id", i.id);
                          }}
                        >
                          {i.type}
                          <small>#{i.id.slice(0, 8)}</small>
                        </button>
                      </td>
                      <td>{i.source}</td>
                      <td>{dateTime(i.timestamp)}</td>
                      <td>{pct(i.confidence)}</td>
                      <td>
                        <Badge value={i.severity} />
                      </td>
                      <td>
                        <Badge value={i.status} />
                      </td>
                      <td>
                        <ChevronRight size={16} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            {!data.items.length && (
              <Empty
                icon={ShieldCheck}
                title="No incidents found"
                body={
                  q || params.size
                    ? "Try clearing the filters or changing your search."
                    : "Incidents will appear here when the detector flags repeated evidence."
                }
              />
            )}
            <div className="row pagination">
              <small>{data.total} records</small>
              <div className="actions">
                <Button
                  size="sm"
                  variant="outline"
                  disabled={!offset}
                  onClick={() => change("offset", String(offset - limit))}
                >
                  Previous
                </Button>
                <Button
                  size="sm"
                  variant="outline"
                  disabled={offset + limit >= data.total}
                  onClick={() => change("offset", String(offset + limit))}
                >
                  Next
                </Button>
              </div>
            </div>
          </>
        )}
      </section>
      {id && (
        <IncidentDetail
          key={id}
          id={id}
          changed={reload}
          close={() => change("id", "")}
        />
      )}
    </>
  );
}
export default function Page() {
  return (
    <Suspense>
      <Register />
    </Suspense>
  );
}
