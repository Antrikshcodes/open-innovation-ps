import { Button } from "./ui/button";
import type { LucideIcon } from "lucide-react";
export function Heading({
  title,
  subtitle,
  children,
}: {
  title: string;
  subtitle: string;
  children?: React.ReactNode;
}) {
  return (
    <div className="heading row">
      <div>
        <h1>{title}</h1>
        <p className="muted">{subtitle}</p>
      </div>
      <div className="actions">{children}</div>
    </div>
  );
}
export function Empty({
  icon: Icon,
  title,
  body,
  children,
}: {
  icon: LucideIcon;
  title: string;
  body: string;
  children?: React.ReactNode;
}) {
  return (
    <div className="empty">
      <div className="empty-icon">
        <Icon size={23} />
      </div>
      <h3>{title}</h3>
      <p>{body}</p>
      {children}
    </div>
  );
}
export function ErrorBox({
  error,
  retry,
}: {
  error?: string;
  retry?: () => void;
}) {
  return error ? (
    <div role="alert" className="error">
      {error}
      {retry && (
        <Button size="sm" variant="outline" onClick={retry}>
          Retry
        </Button>
      )}
    </div>
  ) : null;
}
export function Badge({ value }: { value: string }) {
  return <span className={"badge " + value.toLowerCase()}>{value}</span>;
}
export function PanelTitle({
  title,
  children,
}: {
  title: string;
  children?: React.ReactNode;
}) {
  return (
    <div className="panel-title row">
      <h2>{title}</h2>
      {children}
    </div>
  );
}
