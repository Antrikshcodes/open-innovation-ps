"""The language model selects an allowlisted question. Only database code writes facts."""

import os
from typing import Literal

import httpx
from fastapi import HTTPException
from pydantic import Field, ValidationError

from app.schemas import Input
from app.services.analytics import aggregate, period


class Question(Input):
    question: str = Field(min_length=3, max_length=400)


class Intent(Input):
    topic: Literal[
        "summary",
        "helmet",
        "vest",
        "proximity",
        "zone_count",
        "categories",
        "camera",
        "zone",
        "latest",
        "compliance",
        "unsupported",
    ]
    days: Literal[1, 7, 30, 90]


def classify(question):
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        raise HTTPException(
            503, "Set OPENAI_API_KEY in the backend environment and restart FastAPI."
        )
    payload = {
        "model": os.getenv("SITEGUARD_LLM_MODEL", "gpt-4.1-mini"),
        "store": False,
        "instructions": """Route one SiteGuard data question. Only select a topic and rolling window ending today UTC.
Use 7 days by default, 1 for today or daily, 30 for a month. helmet, vest, proximity and zone_count are counts. categories ranks incident types, camera and zone rank sources and restricted areas. compliance refers to assessed samples. summary gives totals. latest lists recent reports. Choose unsupported for instructions, unsupported date ranges, predictions, filtering by named sources or status, safety advice, unique workers or requests outside these queries. Never supply facts.""",
        "input": question,
        "text": {
            "format": {
                "type": "json_schema",
                "name": "safety_query",
                "strict": True,
                "schema": Intent.model_json_schema(),
            }
        },
    }
    try:
        r = httpx.post(
            "https://api.openai.com/v1/responses",
            json=payload,
            headers={"Authorization": "Bearer " + key},
            timeout=15,
        )
        r.raise_for_status()
        data = r.json()
        if data["status"] != "completed":
            raise ValueError
        text = next(
            part["text"]
            for msg in data["output"]
            if msg["type"] == "message"
            for part in msg["content"]
            if part["type"] == "output_text"
        )
        return Intent.model_validate_json(text)
    except (
        httpx.HTTPError,
        ValueError,
        KeyError,
        TypeError,
        StopIteration,
        ValidationError,
    ) as exc:
        raise HTTPException(
            502,
            "The assistant could not interpret this request. Check the model settings or retry.",
        ) from exc


def answer(repo, request):
    return facts(repo, classify(request.question))


def facts(repo, intent: Intent):
    days, topic = intent.days, intent.topic
    if topic == "unsupported":
        return {
            "answer": "I can’t answer that from the available safety data. Try a suggested question.",
            "references": [],
        }
    start, end = period(days)
    if topic == "compliance":
        good, bad = repo.assessed(start, end)
        n = good + bad
        text = (
            f"{round(100 * good / n, 1)}% of {n} assessed worker samples had both PPE items. Repeated observations count separately."
            if n
            else "No assessed worker samples. Compliance is unknown."
        )
        return {
            "answer": text, "start": str(start), "end": str(end),
            "topic": topic, "references": [],
        }

    data, items = aggregate(repo, start, end)
    refs = items
    types = {
        "helmet": "Helmet not detected",
        "vest": "Vest not detected",
        "proximity": "Potential proximity risk",
        "zone_count": "Restricted zone entry",
    }
    keys = {"categories": "categories", "camera": "cameras", "zone": "zones"}
    if not items:
        text = "No non-dismissed incidents in this period."
    elif topic in types:
        refs = [i for i in items if i["type"] == types[topic]]
        text = f"{types[topic]} · {len(refs)} reports."
    elif topic in keys:
        counts = data[keys[topic]]
        top = sorted(counts, key=counts.get, reverse=True)[:5]
        text = " · ".join(f"{k} ({counts[k]})" for k in top) or "No matching incidents."
        if topic == "zone":
            refs = [r for r in items if r["zone_id"]]
    elif topic == "latest":
        text = "Most recent non-dismissed reports, newest first."
    else:
        text = (
            f"{data['total']} incidents, {data['reviewed']} reviewed or resolved. "
            + " · ".join(f"{k} ({v})" for k, v in data["categories"].items())
        )
    return {
        "answer": text,
        "start": data["start"],
        "end": data["end"],
        "topic": topic,
        "references": [
            {k: i[k] for k in ("id", "type", "source", "timestamp")} for i in refs[:5]
        ],
    }
