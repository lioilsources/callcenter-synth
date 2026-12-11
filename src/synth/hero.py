"""Hand-written hero calls (scenario/hero/H*.yaml)."""

from __future__ import annotations

from pathlib import Path

import yaml

from .spoken import with_say

REPO = Path(__file__).resolve().parents[2]
HERO_DIR = REPO / "scenario" / "hero"


def load_heroes(hero_dir: Path = HERO_DIR) -> list[dict]:
    heroes = []
    for f in sorted(hero_dir.glob("H*.yaml")):
        h = yaml.safe_load(f.read_text())
        h["turns"] = [with_say(t) for t in h["turns"]]
        h["customer"]["firmware"] = None if h["customer"].get("firmware") is None else str(h["customer"]["firmware"])
        heroes.append(h)
    return heroes


def hero_row(h: dict, call_id: str, date: str) -> dict:
    """Contract call row (duration/audio filled later)."""
    return {
        "id": call_id, "date": date, "t_start": h["t_start"], "duration_s": 0, "agent_id": h["agent_id"],
        "customer": h["customer"], "topic": h["topic"], "incident": h.get("incident"), "phase": h.get("phase"),
        "resolved": h["resolved"], "resolution_type": h["resolution_type"],
        "sentiment": {"start": h["sentiment"]["start"], "end": h["sentiment"]["end"]},
        "truth": {"issue_signature": h["truth"]["issue_signature"], "steps": h["truth"]["steps"],
                  "cluster_key": h["truth"]["cluster_key"]},
        "turns": h["turns"], "audio": f"day/audio/{call_id}.wav", "hero": h["id"],
        "questions": [q["q"] for q in h["questions"]],
    }
