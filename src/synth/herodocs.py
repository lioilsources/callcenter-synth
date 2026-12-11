"""Human-readable hero scripts (docs/hero-H*.md) for reading aloud and approval."""

from __future__ import annotations

import json
from pathlib import Path

from . import world
from .hero import load_heroes

REPO = Path(__file__).resolve().parents[2]


def mmss(s: float) -> str:
    return f"{int(s) // 60}:{int(s) % 60:02d}"


def render(h: dict) -> str:
    agent = world.AGENT[h["agent_id"]]
    c = h["customer"]
    st = h["t_start"]
    peaks = REPO / "cache" / "audio" / h["id"] / f"{h['id']}.peaks.json"
    dur = f"{mmss(json.loads(peaks.read_text())['duration_s'])} (Piper)" if peaks.exists() else "neměřeno"
    lines = [
        f"# {h['id']} – {h['title']}",
        "",
        f"Čas scénáře {st // 3600}:{st % 3600 // 60:02d}:{st % 60:02d} · délka {dur} · "
        f"operátor **{agent['name']}** · zákazník **{c['name']}** ({world.REGION_TOWN[c['region']]})",
        "",
        f"Výsledek: `{h['resolution_type']}`, vyřešeno: {'ano' if h['resolved'] else 'ne'} · "
        f"nálada {h['sentiment']['start']} → {h['sentiment']['end']}",
        "",
        "Zdroj pravdy je `scenario/hero/" + h["id"] + ".yaml`; tento soubor se generuje (`uv run synth docs`).",
        "",
        "## Hovor",
        "",
    ]
    for i, t in enumerate(h["turns"], 1):
        who = agent["short"] if t["speaker"] == "agent" else "Zákazník" if h["customer_gender"] == "m" else "Zákaznice"
        lines.append(f"{i}. **{who}:** {t['text']}")
        if t.get("say"):
            lines.append(f"   <br>_TTS čte:_ {t['say']}")
    lines += ["", "## Otázky pro „Zeptej se hovoru“", ""]
    for q in h["questions"]:
        lines.append(f"- **{q['q']}** {q['a']}")
    lines += ["", "## Očekávané QA", ""]
    for k, v in h["qa_expected"].items():
        lines.append(f"- {k}: {'✔' if v['pass'] else '✘ ČERVENĚ'} (replika {v['evidence_seq']})")
    lines += ["", "## Kroky řešení (ground truth)", ""] + [f"1. {s}" for s in h["truth"]["steps"]]
    return "\n".join(lines) + "\n"


def write_docs() -> list[Path]:
    out = []
    for h in load_heroes():
        p = REPO / "docs" / f"hero-{h['id']}.md"
        p.write_text(render(h))
        out.append(p)
    return out
