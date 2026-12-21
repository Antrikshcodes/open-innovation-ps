"use client";
import Link from "next/link";
import { useState, useEffect, useRef } from "react";
import {
  Send,
  ShieldCheck,
  ArrowUpRight,
  ListRestart,
  Database,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Heading, ErrorBox } from "@/components/common";
import { useSystem } from "@/components/shell";
import { dateTime, message, save, type Incident } from "@/lib/api";

const prompts = [
  ["summary", "Summarize today’s incidents", 1],
  ["helmet", "How many helmet alerts today?", 1],
  ["categories", "Most common incidents this week", 7],
  ["camera", "Which camera had the most incidents?", 7],
  ["zone", "Which zone had the most entries?", 7],
  ["compliance", "What is the PPE compliance rate?", 7],
  ["latest", "Show the latest incidents", 7],
  ["proximity", "Potential proximity risks today", 1],
] as const;
type Turn = {
  question: string;
  answer: string;
  start?: string;
  end?: string;
  references: Pick<Incident, "id" | "type" | "timestamp" | "source">[];
};
export default function Assistant() {
  const { health, error, reload } = useSystem();
  const [turns, set] = useState<Turn[]>([]),
    [text, write] = useState(""),
    [waiting, wait] = useState(""),
    [failure, fail] = useState("");
  const [retry, remember] = useState<{
    question: string;
    topic?: string;
    days?: number;
  } | null>(null);
  const end = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (turns.length || waiting)
      end.current?.scrollIntoView({ block: "nearest" });
  }, [turns, waiting]);
  async function ask(question: string, topic?: string, days?: number) {
    if (waiting || !question.trim()) return;
    fail("");
    remember(null);
    wait(question);
    try {
      const reply = await save<Turn>(
        topic ? "/api/assistant/facts" : "/api/assistant",
        topic ? { topic, days } : { question },
      );
      set((old) => [...old.slice(-29), { ...reply, question }]);
      if (!topic) write("");
    } catch (e) {
      remember({ question, topic, days });
      fail(message(e));
    } finally {
      wait("");
    }
  }
  return (
    <>
      <Heading
        title="Safety assistant"
        subtitle="Ask about incident patterns and assessed PPE samples."
      >
        <Button
          variant="outline"
          disabled={!turns.length || !!waiting}
          onClick={() => {
            set([]);
            fail("");
          }}
        >
          <ListRestart />
          Clear chat
        </Button>
      </Heading>
      <ErrorBox error={error} retry={reload} />
      <div className="split assistant-layout">
        <section className="panel chat">
          <div className="row panel-title">
            <h2>Safety log</h2>
            <span className="badge">
              <Database size={13} className="mr-1" />
              {health?.assistant ? "AI queries enabled" : "Local queries"}
            </span>
          </div>
          <div
            className="dialogue"
            role="log"
            aria-label="Safety conversation"
            aria-live="polite"
          >
            {!turns.length && !waiting && (
              <div className="empty">
                <div className="empty-icon">
                  <ShieldCheck />
                </div>
                <h3>Explore your safety records</h3>
                <p>
                  Choose a question to see real counts and links to supporting
                  reports.
                </p>
              </div>
            )}
            {turns.map((t, index) => (
              <article key={index}>
                <p className="question">{t.question}</p>
                <div className="reply">
                  <small>
                    SiteGuard{" "}
                    {t.start ? " · " + t.start + " to " + t.end + " UTC" : ""}
                  </small>
                  <p>{t.answer}</p>
                  {t.references.length > 0 && (
                    <h3 className="mt-3">
                      Supporting incidents · {t.references.length}
                    </h3>
                  )}
                  {t.references.map((r) => (
                    <Link
                      key={r.id}
                      href={"/incidents?id=" + r.id}
                      className="entry"
                    >
                      <div>
                        <strong>{r.type}</strong>
                        <small>
                          {dateTime(r.timestamp)} · {r.source}
                        </small>
                      </div>
                      <ArrowUpRight size={15} />
                    </Link>
                  ))}
                </div>
              </article>
            ))}
            {waiting && (
              <>
                <p className="question">{waiting}</p>
                <small role="status">Checking records…</small>
              </>
            )}
            <div ref={end} />
          </div>
          <div className="composer">
            <ErrorBox
              error={failure}
              retry={
                retry
                  ? () => ask(retry.question, retry.topic, retry.days)
                  : undefined
              }
            />
            {health?.assistant ? (
              <>
                <form
                  className="row"
                  onSubmit={(e) => {
                    e.preventDefault();
                    ask(text);
                  }}
                >
                  <input
                    disabled={!!waiting}
                    aria-label="Question"
                    placeholder="Ask about this week’s incidents…"
                    maxLength={400}
                    className="flex-1"
                    value={text}
                    onChange={(e) => write(e.target.value)}
                  />
                  <Button
                    aria-label="Send question"
                    disabled={!!waiting || text.trim().length < 3}
                  >
                    <Send />
                  </Button>
                </form>
                <small>
                  Each free-text question goes to OpenAI for classification.
                  Omit personal information. The backend calculates answers
                  independently.
                </small>
              </>
            ) : (
              <small>
                Preset questions work locally. To enable free-text questions,
                set OPENAI_API_KEY in the root .env file and restart the API.
              </small>
            )}
          </div>
        </section>
        <section className="panel padded controls">
          <h2>Suggested questions</h2>
          <small>
            Today or the last 7 UTC days, excluding dismissed incidents.
          </small>
          {prompts.map(([topic, prompt, days]) => (
            <button
              className="suggestion"
              key={topic}
              disabled={!health || !!waiting}
              onClick={() => ask(prompt, topic, days)}
            >
              {prompt}
              <ArrowUpRight size={15} />
            </button>
          ))}
          <Link className="more" href="/reports">
            Generate safety report →
          </Link>
        </section>
      </div>
    </>
  );
}
