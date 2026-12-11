"""Assemble the dataset per contracts/dataset.md."""

from __future__ import annotations

import asyncio
import datetime as dt
import gzip
import hashlib
import json
import math
import shutil
import sys
from pathlib import Path

import yaml

from . import audio, day, history, kbase, llm, world
from .hero import load_heroes
from .spoken import with_say

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "cache"
CONTRACT = 1
VERSION = "2026-12-11.1"
ATTRIBUTION = [
    "Syntetická data – fiktivní operátor Jiskra Mobil, fiktivní osoby.",
    "Hlasy: Piper TTS (rhasspy/piper-voices) cs_CZ-kasandra-medium (CC BY 4.0) a cs_CZ-jirka-medium (licence k ověření).",
]


def log(msg: str) -> None:
    print(f"[build] {msg}", file=sys.stderr, flush=True)


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n")


def write_jsonl(path: Path, rows, gz: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode()
    if gz:
        path.write_bytes(gzip.compress(data, mtime=0))
    else:
        path.write_bytes(data)


def estimate_duration(turns: list[dict]) -> float:
    words = sum(len(t["text"].split()) for t in turns)
    return words / 2.4 + 0.4 * len(turns) + 1.4


# --- hero audio (cached per hero, keyed by spoken text + voices) ----------------

def hero_audio(h: dict, tts: audio.PiperTTS) -> Path:
    """Render hero audio into cache/audio/<H>/; returns that dir."""
    agent_g = world.agent_gender(h["agent_id"])
    key = hashlib.sha1(json.dumps([tts.voice(agent_g), tts.voice(h["customer_gender"]),
                                   [(t["speaker"], t.get("say") or t["text"], t["text"]) for t in h["turns"]],
                                   audio.PAUSE_S, audio.NOISE_DBFS, audio.MIX_GAIN], ensure_ascii=False).encode()).hexdigest()
    d = CACHE / "audio" / h["id"]
    stamp = d / "_key"
    if stamp.exists() and stamp.read_text() == key and (d / f"{h['id']}.wav").exists():
        return d
    if d.exists():
        shutil.rmtree(d)
    row = {"id": h["id"], "agent_id": h["agent_id"], "turns": h["turns"]}
    audio.render_call(row, h["customer_gender"], d, tts)
    stamp.write_text(key)
    return d


def hero_duration(d: Path, hid: str) -> float:
    return json.loads((d / f"{hid}.peaks.json").read_text())["duration_s"]


# --- LLM -------------------------------------------------------------------------

def llm_jobs(items: list[tuple[dict, dict]]) -> list[tuple[str, str]]:
    return [(row["id"], llm.build_prompt(row, meta)) for row, meta in items if not row.get("hero")]


def run_llm(jobs: list[tuple[str, str]], concurrency: int | None = None) -> dict:
    gen = llm.Generator(CACHE, concurrency)
    todo = [(c, p) for c, p in jobs if gen.cached(c, p) is None]
    log(f"LLM: {len(jobs)} dialogs, {len(todo)} to generate")
    if not todo:
        return {}
    return asyncio.run(gen.run(todo))


def fill_turns(items: list[tuple[dict, dict]]) -> int:
    gen = llm.Generator(CACHE, 1)
    missing = 0
    for row, meta in items:
        if row.get("hero"):
            continue
        turns = gen.cached(row["id"], llm.build_prompt(row, meta))
        if turns is None:
            missing += 1
            row["turns"] = []
        else:
            row["turns"] = [with_say(t) for t in turns]
    return missing


def plan(seed: int, seed_n: int, use_tts: bool):
    """Deterministic plan: history rows, heroes (+audio dirs), day items, seed items."""
    hist = history.generate(seed)
    heroes = load_heroes()
    tts = audio.PiperTTS(CACHE)
    audio_dirs: dict[str, Path] = {}
    durs: dict[str, float] = {}
    for h in heroes:
        if use_tts:
            audio_dirs[h["id"]] = hero_audio(h, tts)
            durs[h["id"]] = hero_duration(audio_dirs[h["id"]], h["id"])
        else:
            cached = CACHE / "audio" / h["id"] / f"{h['id']}.peaks.json"
            durs[h["id"]] = hero_duration(cached.parent, h["id"]) if cached.exists() else estimate_duration(h["turns"])
            if cached.exists():
                audio_dirs[h["id"]] = cached.parent
    day_items = day.generate(seed, heroes, durs)
    seed_items = kbase.seed_briefs(hist, seed_n, seed)
    return hist, heroes, audio_dirs, day_items, seed_items


def build(out: Path, seed: int = 7, seed_n: int = 600, use_llm: bool = True, use_tts: bool = True,
          concurrency: int | None = None) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    hist, heroes, audio_dirs, day_items, seed_items = plan(seed, seed_n, use_tts)
    log(f"history {len(hist)}, day {len(day_items)}, seed {len(seed_items)}, heroes {len(heroes)}")

    write_json(out / "taxonomy.json", world.taxonomy())
    write_json(out / "agents.json", world.AGENTS)
    kb_dir = out / "kb"
    if kb_dir.exists():
        shutil.rmtree(kb_dir)
    kb_dir.mkdir(parents=True)
    kb = kbase.load_kb()
    for f, _ in kb:
        shutil.copy2(f, kb_dir / f.name)
    write_jsonl(out / "history" / "calls.jsonl.gz", (history.public_row(r) for r in hist), gz=True)

    all_items = seed_items + day_items
    if use_llm:
        if llm.ping():
            run_llm(llm_jobs(all_items), concurrency)
        else:
            log(f"LLM endpoint {llm.llm_url()} not reachable → using cache only")
    missing = fill_turns(all_items)
    if missing:
        log(f"WARNING: {missing} calls without turns (LLM not run yet)")

    seed_rows = [r for r, _ in seed_items]
    day_rows = [r for r, _ in day_items]
    write_jsonl(out / "seed" / "calls.jsonl.gz", seed_rows, gz=True)

    audio_out = out / "day" / "audio"
    if audio_out.exists():
        shutil.rmtree(audio_out)
    audio_out.mkdir(parents=True)
    n_audio = 0
    for r in day_rows:
        if not r["hero"]:
            continue
        src = audio_dirs.get(r["hero"])
        if src is None:
            r["audio"] = None
            continue
        for ext in ("wav", "mp3", "peaks.json", "turns.json"):
            shutil.copy2(src / f"{r['hero']}.{ext}", audio_out / f"{r['id']}.{ext}")
        r["duration_s"] = math.ceil(hero_duration(src, r["hero"]))
        n_audio += 1
    write_jsonl(out / "day" / "calls.jsonl", day_rows)

    hints = kbase.eval_hints(day_rows, seed_rows, [m for _, m in kb], seed)
    write_jsonl(out / "eval" / "hints.jsonl", hints)
    (out / "scenario.yaml").write_text(yaml.safe_dump(kbase.scenario(day_rows), allow_unicode=True, sort_keys=False))

    tp = llm.Generator(CACHE, 1).throughput() or {}
    manifest = {
        "contract": CONTRACT, "version": VERSION, "seed": seed, "brand": world.BRAND, "day": world.DAY,
        "created": dt.datetime.now(dt.timezone(dt.timedelta(hours=1))).isoformat(timespec="seconds"),
        "counts": {"history": len(hist), "seed": len(seed_rows), "day": len(day_rows), "day_audio": n_audio,
                   "kb": len(kb)},
        "models": {"llm": llm.llm_model(), "tts": "piper-cs"},
        "throughput": {"seed_calls_per_h": tp.get("calls_per_h", 0), "gen_tokens_per_s": tp.get("gen_tokens_per_s", 0),
                       "wall_s": tp.get("wall_s", 0)},
        "attribution": ATTRIBUTION,
    }
    if missing:
        manifest["incomplete"] = {"calls_without_turns": missing}
    write_json(out / "manifest.json", manifest)
    log(f"done → {out}")
    return manifest
