"""One UTC reporting window for charts, exports and assistant facts."""

from collections import Counter
from datetime import date, timedelta

from fastapi import HTTPException

from app.storage.repository import now


def period(days, end=None):
    today = date.fromisoformat(now()[:10])
    end = end or today
    if end > today:
        raise HTTPException(422, "Choose today or a past date.")
    if end.toordinal() < days:
        raise HTTPException(422, "Choose a later end date.")
    return end - timedelta(days=days - 1), end


def aggregate(repo, start, end, camera=None, zone=None):
    rows = repo.records(str(start), str(end + timedelta(days=1)), camera, zone)
    active = [r for r in rows if r["status"] != "Dismissed"]
    daily = {
        str(start + timedelta(days=i)): Counter() for i in range((end - start).days + 1)
    }
    weekly = {}
    for day_key in daily:
        day = date.fromisoformat(day_key)
        weekly.setdefault(str(day - timedelta(days=day.weekday())), Counter())
    labels = {r["id"]: r["name"] for r in repo.cameras()}
    labels.update(default="Browser webcam", upload="Uploaded video")
    cameras = Counter()
    zones = Counter()
    for r in active:
        day = date.fromisoformat(r["timestamp"][:10])
        daily[str(day)][r["type"]] += 1
        weekly[str(day - timedelta(days=day.weekday()))][r["type"]] += 1
        key = r["camera_id"]
        title = labels.get(key, r["source"])
        cameras[
            title if key in (None, "default", "upload") else f"{title} · {key[:8]}"
        ] += 1
        if r["zone_id"]:
            zones[f"{r['zone_name'] or 'Zone'} · {r['zone_id'][:8]}"] += 1

    def summary(groups):
        return [
            {
                "day": key,
                "total": sum(count.values()),
                "helmets": count["Helmet not detected"],
                "vests": count["Vest not detected"],
                "zones": count["Restricted zone entry"],
                "proximity": count["Potential proximity risk"],
            }
            for key, count in sorted(groups.items())
        ]

    review_count = sum(r["status"] in ("Reviewed", "Resolved") for r in active)
    data = {
        "start": str(start),
        "end": str(end),
        "total": len(active),
        "reviewed": review_count,
        "dismissed": len(rows) - len(active),
        "categories": dict(Counter(r["type"] for r in active)),
        "severity": dict(Counter(r["severity"] for r in active)),
        "status": dict(Counter(r["status"] for r in active)),
        "cameras": dict(cameras.most_common()),
        "zones": dict(zones.most_common()),
        "daily": summary(daily),
        "weekly": summary(weekly),
    }
    return data, active
