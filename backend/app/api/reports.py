import csv
from datetime import date
from io import BytesIO, StringIO
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Query, Response
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen.canvas import Canvas

from app.schemas import ResourceId
from app.services.analytics import aggregate, period
from app.storage.repository import now

FIELDS = (
    "id",
    "timestamp",
    "type",
    "severity",
    "source",
    "camera_id",
    "zone_name",
    "zone_id",
    "session_id",
    "worker_id",
    "machine",
    "machine_id",
    "status",
    "confidence",
    "offset",
    "evidence",
    "description",
    "notes",
    "resolution",
    "resolved_at",
)


def safe(value):
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def spreadsheet(meta, rows):
    output = StringIO(newline="")
    writer = csv.writer(output)
    for k in ("kind", "start", "end", "scope", "total", "reviewed", "dismissed"):
        writer.writerow([k, safe(meta[k])])
    for key in ("categories", "severity", "status", "cameras", "zones"):
        for name, count in meta[key].items():
            writer.writerow([key, safe(name), count])
    writer.writerow([])
    writer.writerow(FIELDS)
    for row in rows:
        writer.writerow([safe(row[k]) for k in FIELDS])
    return output.getvalue().encode("utf-8-sig")


def document(meta, rows):
    output = BytesIO()
    c = Canvas(output, pagesize=A4)
    c.setTitle("SiteGuard AI safety report")

    def header():
        c.setFillColorRGB(0.08, 0.1, 0.12)
        c.rect(0, 758, 596, 84, fill=1, stroke=0)
        c.setFillColorRGB(1, 0.55, 0.2)
        c.setFont("Helvetica-Bold", 17)
        c.drawString(38, 805, "SiteGuard AI")
        c.setFont("Helvetica", 11)
        c.setFillColorRGB(1, 1, 1)
        c.drawString(
            38,
            779,
            f"{meta['kind'].title()} report    /    {meta['start']} to {meta['end']} UTC",
        )
        c.setFillColorRGB(0.3, 0.35, 0.4)
        c.setFont("Helvetica", 9)
        c.drawString(
            38,
            26,
            "Human review required. Visual proximity does not measure physical distance.",
        )
        c.drawRightString(555, 26, str(c.getPageNumber()))
        return 728

    y = header()

    def line(text, bold=False):
        nonlocal y
        font = "Helvetica-Bold" if bold else "Helvetica"
        for part in simpleSplit(str(text), font, 10, 517):
            if y < 54:
                c.showPage()
                y = header()
            c.setFillColorRGB(0.09, 0.12, 0.15)
            c.setFont(font, 10)
            c.drawString(38, y, part)
            y -= 16

    line("Scope   /   " + meta["scope"])
    line(
        f"{len(rows)} incidents    /    {meta['reviewed']} reviewed or resolved    /    {meta['dismissed']} dismissed and excluded",
        True,
    )
    for group in ("categories", "severity", "status", "cameras", "zones"):
        if meta[group]:
            line(
                group.title()
                + "   /   "
                + "   |   ".join(f"{k} ({v})" for k, v in meta[group].items())
            )
    for r in rows:
        y -= 10
        if y < 145:
            c.showPage()
            y = header()
        line(
            f"{r['type']}    /    {r['severity']}    /    {r['status']}    /    {r['confidence']:.1%}",
            True,
        )
        line(f"{r['timestamp']}   {r['source']}   {r['zone_name'] or ''}")
        line(r["description"])
        line("ID " + r["id"])
        if r["evidence"]:
            line("Evidence " + r["evidence"])
        for k in ("notes", "resolution"):
            if r[k]:
                line(k.title() + "   /   " + r[k])
    c.save()
    return output.getvalue()


def report_routes(repo):
    routes = APIRouter()

    @routes.get("/api/reports")
    def list_reports():
        with repo.connection() as db:
            return [
                dict(r)
                for r in db.execute(
                    "SELECT * FROM reports ORDER BY created DESC LIMIT 20"
                )
            ]

    @routes.get("/api/reports/export")
    def export(
        kind: Literal["daily", "weekly", "incident", "camera", "zone"],
        format: Literal["pdf", "csv"],
        end: date | None = None,
        days: int = Query(7, ge=1, le=90),
        camera_id: ResourceId | None = None,
        zone_id: ResourceId | None = None,
    ):
        camera = camera_id if kind == "camera" else None
        zone = zone_id if kind == "zone" else None
        if (kind == "camera" and not camera) or (kind == "zone" and not zone):
            raise HTTPException(422, "Select a specific camera or zone.")
        days = {"daily": 1, "weekly": 7}.get(kind, days)
        data, rows = aggregate(repo, *period(days, end), camera, zone)
        data.update(kind=kind, scope=camera or zone or "All sources")
        body = document(data, rows) if format == "pdf" else spreadsheet(data, rows)
        with repo.connection() as db:
            db.execute(
                "INSERT INTO reports (id,created,kind,start_day,end_day,scope,total,format) VALUES (?,?,?,?,?,?,?,?)",
                (
                    uuid4().hex,
                    now(),
                    kind,
                    data["start"],
                    data["end"],
                    data["scope"],
                    len(rows),
                    format,
                ),
            )
        return Response(
            body,
            media_type="application/pdf" if format == "pdf" else "text/csv",
            headers={
                "Cache-Control": "no-store",
                "Content-Disposition": f'attachment; filename="siteguard-{kind}-{data["end"]}.{format}"',
            },
        )

    return routes
