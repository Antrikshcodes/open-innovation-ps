"use client";
import {
  useEffect,
  useRef,
  useState,
  createContext,
  useContext,
  Suspense,
} from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  History,
  Video,
  TriangleAlert,
  Cctv,
  MapPinned,
  MessagesSquare,
  FileChartColumn,
  ChartNoAxesCombined,
  Settings2,
  ChevronRight,
  PanelLeft,
  CalendarDays,
  Bell,
  HardHat,
  ChevronUp,
  Server,
  Menu,
  X,
} from "lucide-react";
import { Button } from "./ui/button";
import { useData, type Health, type List } from "@/lib/api";
import { Live } from "./live";
import Monitor from "./monitor";

const routes = [
  { href: "/", label: "Overview", icon: LayoutDashboard },
  { href: "/monitor", label: "Live monitoring", icon: Video },
  { href: "/incidents", label: "Incidents", icon: TriangleAlert },
  { href: "/timeline", label: "Risk timeline", icon: History },
  { href: "/cameras", label: "Cameras", icon: Cctv },
  { href: "/zones", label: "Restricted zones", icon: MapPinned },
  { href: "/analytics", label: "Analytics", icon: ChartNoAxesCombined },
  { href: "/reports", label: "Reports", icon: FileChartColumn },
  { href: "/assistant", label: "Safety assistant", icon: MessagesSquare },
  { href: "/settings", label: "Settings", icon: Settings2 },
];
const Context = createContext<{
  health?: Health;
  error?: string;
  reload: () => void;
  interval: number;
  setRefresh: (value: number) => void;
}>({ reload: () => {}, interval: 5000, setRefresh: () => {} });
export const useSystem = () => useContext(Context);
export default function Shell({ children }: { children: React.ReactNode }) {
  const path = usePathname();
  const [collapsed, collapse] = useState(false),
    [open, show] = useState(false),
    [date, setDate] = useState("");
  const menu = useRef<HTMLButtonElement>(null);
  const sidebar = useRef<HTMLElement>(null);
  useEffect(() => {
    if (!open) return;
    const trigger = menu.current;
    sidebar.current?.querySelector<HTMLElement>("[aria-current=page]")?.focus();
    const dismiss = (e: KeyboardEvent) => {
      if (e.key === "Escape") show(false);
    };
    const desktop = window.matchMedia("(min-width:961px)");
    const resize = () => {
      if (desktop.matches) show(false);
    };
    document.addEventListener("keydown", dismiss);
    desktop.addEventListener("change", resize);
    return () => {
      document.removeEventListener("keydown", dismiss);
      desktop.removeEventListener("change", resize);
      trigger?.focus();
    };
  }, [open]);
  const [interval, setIntervalMs] = useState(5000);
  useEffect(() => {
    const refresh = () => {
      setDate(
        new Date().toLocaleDateString("en-GB", {
          weekday: "short",
          day: "numeric",
          month: "short",
          year: "numeric",
        }),
      );
    };
    const id = window.setInterval(refresh, 60000);
    const load = window.setTimeout(() => {
      refresh();
      setIntervalMs(Number(localStorage.getItem("refresh")) || 5000);
    }, 0);
    return () => {
      clearTimeout(load);
      clearInterval(id);
    };
  }, []);
  function setRefresh(value: number) {
    localStorage.setItem("refresh", String(value));
    setIntervalMs(value);
  }
  const { data: health, error, reload } = useData<Health>("/health", interval);
  const { data: pending } = useData<List>(
    "/api/incidents?status=Open&limit=1",
    interval,
  );
  return (
    <Context.Provider value={{ health, error, reload, interval, setRefresh }}>
      <div
        className={
          "shell" + (collapsed ? " collapsed" : "") + (open ? " open" : "")
        }
      >
        <a className="skip-link" href="#workspace">
          Skip to content
        </a>
        {open && (
          <button
            className="mobile-backdrop"
            onClick={() => show(false)}
            aria-label="Dismiss menu"
          />
        )}
        <aside ref={sidebar} id="sidebar" aria-label="SiteGuard navigation">
          {open && (
            <Button
              variant="ghost"
              className="mobile close-nav"
              aria-label="Close menu"
              onClick={() => show(false)}
            >
              <X />
            </Button>
          )}
          <Link href="/" className="brand" onClick={() => show(false)}>
            <svg
              width="32"
              height="37"
              viewBox="0 0 36 40"
              aria-label="SiteGuard"
            >
              <path fill="#ff8a32" d="M18 1 34 7v13q-1 11-16 19Q3 31 2 20V7z" />
              <path
                d="m10 19 6 6 11-13"
                stroke="#15191e"
                strokeWidth="4"
                fill="none"
              />
            </svg>
            <strong>
              SiteGuard <b>AI</b>
            </strong>
          </Link>
          <nav aria-label="Primary">
            {routes.map(({ href, label, icon: Icon }, i) => (
              <div key={href}>
                {(i === 0 || i === 4 || i === 6) && (
                  <div className="nav-title">
                    {i === 0
                      ? "Operations"
                      : i === 4
                        ? "Site setup"
                        : "Insights & settings"}
                  </div>
                )}
                <Link
                  title={label}
                  href={href}
                  aria-current={path === href ? "page" : undefined}
                  onClick={() => show(false)}
                >
                  <Icon size={19} />
                  <span>{label}</span>
                  {i === 2 && !!pending?.total && <em>{pending.total}</em>}
                </Link>
              </div>
            ))}
          </nav>
          <div className="sidebar-bottom">
            <Link
              href="/settings"
              className="server"
              onClick={() => show(false)}
              title="System status"
            >
              <Server size={17} />
              <span>{health?.demo ? "Demo workspace" : "Local server"}</span>
              <i className={"dot " + (health ? "green" : error ? "red" : "")} />
            </Link>
            <Link
              href="/settings"
              className="profile"
              onClick={() => show(false)}
              title="Preferences"
            >
              <span className="avatar">
                <HardHat size={20} />
              </span>
              <div>
                <strong>Site operator</strong>
                <small>Safety workspace</small>
              </div>
              <ChevronUp size={15} />
            </Link>
          </div>
        </aside>
        <div className="content" inert={open}>
          <header className="row">
            <div className="inline">
              <Button
                variant="ghost"
                size="icon"
                className="desktop"
                aria-label="Toggle sidebar"
                aria-expanded={!collapsed}
                aria-controls="sidebar"
                onClick={() => collapse(!collapsed)}
              >
                <PanelLeft />
              </Button>
              <Button
                variant="ghost"
                size="icon"
                className="mobile"
                aria-label="Toggle menu"
                ref={menu}
                aria-expanded={open}
                aria-controls="sidebar"
                onClick={() => show(!open)}
              >
                {open ? <X /> : <Menu />}
              </Button>
              <span className="crumb">
                {health?.demo ? "Local demo" : "Workspace"}
              </span>
              <ChevronRight className="crumb" size={14} />
              <strong>{routes.find((r) => r.href === path)?.label}</strong>
            </div>
            <div className="inline">
              {health?.demo && <span className="demo-tag">Demo</span>}
              <Live reviewing={path === "/timeline" || path === "/monitor"} />
              <span className="calendar">
                <CalendarDays size={16} />
                {date}
              </span>
              <Button asChild variant="ghost" size="icon">
                <Link
                  className="bell"
                  href="/incidents?status=Open"
                  aria-label="Open incidents"
                  title="Open incidents"
                >
                  <Bell />
                  {!!pending?.total && <i />}
                </Link>
              </Button>
            </div>
          </header>
          <main id="workspace" tabIndex={-1}>
            {children}
            <Suspense>
              <Monitor visible={path === "/monitor"} />
            </Suspense>
          </main>
        </div>
      </div>
    </Context.Provider>
  );
}
