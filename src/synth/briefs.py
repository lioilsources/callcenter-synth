"""Call briefs = ground truth sampled before the LLM writes the dialog."""

from __future__ import annotations

import random

from . import issues, world


def pick_resolution(rng: random.Random, issue: str, resolved: bool) -> str:
    if not resolved:
        res = issues.ISSUES[issue]["res"]
        if "escalated" in res or rng.random() < 0.4:
            return "escalated"
        return rng.choice(["callback", "unresolved"]) if "callback" in res else "unresolved"
    weights = {k: v for k, v in issues.ISSUES[issue]["res"].items() if k != "escalated"}
    if not weights:
        return "fixed_on_call"
    return rng.choices(list(weights), weights=list(weights.values()))[0]


def pick_sentiment(rng: random.Random, resolved: bool) -> dict:
    start = rng.choices([-2, -1, 0, 1], weights=[0.15, 0.4, 0.4, 0.05])[0]
    if resolved:
        end = min(2, start + rng.choice([1, 1, 2, 2, 3]))
    else:
        end = max(-2, min(1, start + rng.choice([-1, 0, 0, 1])))
    return {"start": start, "end": end}


def identity_mode(rng: random.Random, resolution_type: str) -> str:
    if resolution_type == "info_only" and rng.random() < 0.5:
        return "none"
    return "late" if rng.random() < 0.06 else "start"


def base_row(*, cid: str, date: str, t_start: int, duration_s: int, agent_id: str, customer: dict,
             topic: str, incident: str | None, phase: str | None, resolved: bool, resolution_type: str,
             sentiment: dict, issue_signature: str, steps: list[str], cluster_key: str) -> dict:
    return {
        "id": cid, "date": date, "t_start": t_start, "duration_s": duration_s, "agent_id": agent_id,
        "customer": customer, "topic": topic, "incident": incident, "phase": phase,
        "resolved": resolved, "resolution_type": resolution_type, "sentiment": sentiment,
        "truth": {"issue_signature": issue_signature, "steps": steps, "cluster_key": cluster_key},
        "turns": [], "audio": None, "hero": None, "questions": [],
    }


def normal_brief(rng: random.Random, *, cid: str, date: str, t_start: int, duration_s: int, agent_id: str,
                 topic: str, issue: str, resolved: bool, day: bool, region: str | None = None,
                 device: str | None = "keep") -> tuple[dict, dict]:
    """Returns (row, meta). meta carries prompt-only facts (gender, identity mode)."""
    customer, gender = world.fake_customer(rng, topic, None, day)
    if region:
        customer["region"] = region
        customer["address"] = customer["address"].rsplit(", ", 1)[0] + ", " + world.REGION_TOWN[region]
    if device != "keep":
        customer["device"] = device
        fws = world.DEVICE[device]["firmware"] if device else None
        customer["firmware"] = rng.choice(fws) if fws else None
    res_type = pick_resolution(rng, issue, resolved)
    info = issues.ISSUES[issue]
    row = base_row(cid=cid, date=date, t_start=t_start, duration_s=duration_s, agent_id=agent_id, customer=customer,
                   topic=topic, incident=None, phase=None, resolved=resolved, resolution_type=res_type,
                   sentiment=pick_sentiment(rng, resolved), issue_signature=info["sig"], steps=list(info["steps"]),
                   cluster_key=issue)
    return row, {"gender": gender, "identity": identity_mode(rng, res_type), "issue": issue}
