"""Knowledge-base articles (kb/KB-NN.md, written by hand) + seed call briefs + eval set + scenario."""

from __future__ import annotations

import random
import re
from pathlib import Path

import yaml

from . import briefs, world

REPO = Path(__file__).resolve().parents[2]
KB_DIR = REPO / "kb"
FM = re.compile(r"^---\n(.*?)\n---\n(.*)$", re.S)


def parse_article(text: str) -> tuple[dict, str]:
    m = FM.match(text)
    if not m:
        raise ValueError("missing frontmatter")
    return yaml.safe_load(m.group(1)), m.group(2)


def load_kb(kb_dir: Path = KB_DIR) -> list[tuple[Path, dict]]:
    return [(f, parse_article(f.read_text())[0]) for f in sorted(kb_dir.glob("KB-*.md"))]


# --- seed ----------------------------------------------------------------------

def seed_briefs(history_rows: list[dict], n: int, seed: int) -> list[tuple[dict, dict]]:
    rng = random.Random(f"seed:{seed}")
    picked = sorted(rng.sample(history_rows, n), key=lambda r: (r["date"], r["t_start"]))
    out = []
    for i, h in enumerate(picked, 1):
        row, meta = briefs.normal_brief(
            rng, cid=f"s-{i:05d}", date=h["date"], t_start=h["t_start"], duration_s=h["duration_s"],
            agent_id=h["agent_id"], topic=h["topic"], issue=h["_issue"], resolved=h["resolved"], day=False,
            region=h["region"], device=h["device"])
        meta["history_id"] = h["id"]
        out.append((row, meta))
    return out


# --- eval ----------------------------------------------------------------------

def hint_query(turns: list[dict], min_words: int = 25, max_words: int = 60) -> str:
    """Customer words from the start until the problem is stated (≥ min_words), last max_words."""
    words: list[str] = []
    n_cust = 0
    for t in turns:
        if t["speaker"] != "customer":
            continue
        words += t["text"].split()
        n_cust += 1
        if len(words) >= min_words and n_cust >= 2:
            break
    return " ".join(words[-max_words:])


def eval_hints(day_rows: list[dict], seed_rows: list[dict], kb_meta: list[dict], seed: int, n_normal: int = 100) -> list[dict]:
    rng = random.Random(f"eval:{seed}")
    solved = {r["truth"]["cluster_key"] for r in seed_rows if r["resolved"]}
    solved |= {k for m in kb_meta for k in m.get("cluster_keys", [])}
    out = []
    for r in day_rows:
        if r["incident"] and not r["hero"] and r["turns"]:
            out.append({"call": r["id"], "query": hint_query(r["turns"]), "expected_cluster_key": r["incident"]})
    normal = [r for r in day_rows if not r["incident"] and not r["hero"] and r["turns"]]
    normal += [r for r in seed_rows if r["turns"]]
    for r in rng.sample(normal, min(n_normal, len(normal))):
        key = r["truth"]["cluster_key"]
        out.append({"call": r["id"], "query": hint_query(r["turns"]),
                    "expected_cluster_key": key if key in solved else None})
    return [{"id": f"e-{i:03d}", **e} for i, e in enumerate(out, 1)]


# --- scenario ------------------------------------------------------------------

def hhmm(st: int) -> str:
    return f"{st // 3600:02d}:{st % 3600 // 60:02d}"


def scenario(day_rows: list[dict]) -> dict:
    hero = {r["hero"]: r for r in day_rows if r["hero"]}
    end = {k: r["t_start"] + r["duration_s"] for k, r in hero.items()}
    h1, h2 = hero["H1"], hero["H2"]
    b6_from = max(14 * 3600 + 10 * 60, end["H2"])
    beats = [
        {"id": "B0", "title": "Klid", "kind": "fast", "st_from": 48600, "st_to": 50400, "wall_s": 30,
         "note": "Zeptej se zákaznického chatbota: Nejde mi internet, modem bliká oranžově."},
        {"id": "B1", "title": "Hovor H1", "kind": "realtime", "call": h1["id"], "st_from": h1["t_start"],
         "note": "Tohle je první člověk, který to dnes vyřešil."},
        {"id": "B2", "title": "Zeptej se", "kind": "static", "st_from": end["H1"],
         "note": "Publikum položí dvě až tři otázky k hovoru H1."},
        {"id": "B3", "title": "Zhodnocení", "kind": "static", "st_from": end["H1"],
         "note": "Vyřešila to, ale totožnost ověřila pozdě."},
        {"id": "B4", "title": "Co se stalo potom", "kind": "static", "st_from": end["H1"],
         "note": "Hovor je v indexu; interní asistent odpovídá, zákaznický ještě ne."},
        {"id": "B5", "title": "Hovor H2", "kind": "realtime", "call": h2["id"], "st_from": h2["t_start"],
         "note": "Petr tu poruchu nikdy neviděl. Po druhé replice zákaznice přijde nápověda z H1."},
        {"id": "B6", "title": "Vlna", "kind": "fast", "st_from": b6_from, "st_to": 52800, "wall_s": 30,
         "note": "Skok v grafu, karta incidentu, návrh runbooku; schválení runbooku do 14:40."},
        {"id": "B7", "title": "Po runbooku", "kind": "fast", "st_from": 52800, "st_to": 55800, "wall_s": 30,
         "note": "Hovory se zkracují (modelový dopad); zopakuj otázku z B0 zákaznickému chatbotu."},
        {"id": "B8", "title": "Velký obraz", "kind": "static", "st_from": 55800,
         "note": "Počitadla, Kč za hovor, hovory za hodinu na kartu."},
    ]
    return {
        "day": world.DAY,
        "beats": beats,
        "heroes": {k: {"call": r["id"], "st_from": r["t_start"], "st_to": end[k], "time": hhmm(r["t_start"])}
                   for k, r in sorted(hero.items())},
    }
