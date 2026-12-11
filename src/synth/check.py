"""Validate a dataset directory against contracts/dataset.md."""

from __future__ import annotations

import gzip
import json
import re
import wave
from pathlib import Path

import yaml

from . import world
from .kbase import parse_article

CALL_KEYS = {"id", "date", "t_start", "duration_s", "agent_id", "customer", "topic", "incident", "phase", "resolved",
             "resolution_type", "sentiment", "truth", "turns", "audio", "hero", "questions"}
CUSTOMER_KEYS = {"name", "customer_no", "region", "device", "firmware", "tariff", "phone", "birth_date", "address"}
HISTORY_KEYS = {"id", "date", "t_start", "duration_s", "agent_id", "topic", "region", "device", "resolved", "incident"}
RES_TYPES = {"fixed_on_call", "escalated", "callback", "unresolved", "info_only"}
PHASES = {None, "pre_fix", "post_hint", "post_runbook"}
TOPICS = {"vyuctovani", "tarif", "roaming", "sim_esim", "prenos_cisla", "internet_porucha", "sit_pokryti", "tv",
          "zarizeni_reklamace", "smlouva_vypoved", "upominky_blokace", "ostatni"}
QA = ["greeting", "identity_check", "empathy", "clear_steps", "recap", "closing"]
PHONE_OK = re.compile(r"^\+420 199 0\d{2} \d{3}$")
PHONE_ANY = re.compile(r"\+?420[\s\d]{9,12}|\b\d{3} \d{3} \d{3}\b")
KB_KEYS = {"id", "title", "topic", "audience", "cluster_keys", "steps"}


class Report:
    def __init__(self):
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def err(self, msg: str) -> None:
        if len(self.errors) < 200:
            self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)

    def need(self, cond: bool, msg: str) -> bool:
        if not cond:
            self.err(msg)
        return cond


def read_jsonl(path: Path) -> list[dict]:
    raw = gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes()
    return [json.loads(line) for line in raw.decode().splitlines() if line.strip()]


def check_call(rep: Report, r: dict, kind: str, partial: bool) -> None:
    cid = r.get("id", "?")
    if not rep.need(set(r) == CALL_KEYS, f"{cid}: keys {sorted(set(r) ^ CALL_KEYS)}"):
        return
    c = r["customer"]
    rep.need(set(c) == CUSTOMER_KEYS, f"{cid}: customer keys {sorted(set(c) ^ CUSTOMER_KEYS)}")
    rep.need(bool(PHONE_OK.match(c.get("phone") or "")), f"{cid}: phone {c.get('phone')!r} outside fake range")
    rep.need(bool(re.fullmatch(r"\d{8}", c.get("customer_no") or "")), f"{cid}: customer_no")
    rep.need(c.get("region") in {x["id"] for x in world.REGIONS}, f"{cid}: region {c.get('region')}")
    rep.need(c.get("device") is None or c["device"] in world.DEVICE, f"{cid}: device {c.get('device')}")
    rep.need(c.get("tariff") is None or c["tariff"] in {t["id"] for t in world.TARIFFS}, f"{cid}: tariff")
    rep.need(r["topic"] in TOPICS, f"{cid}: topic {r['topic']}")
    rep.need(r["agent_id"] in world.AGENT, f"{cid}: agent {r['agent_id']}")
    rep.need(r["resolution_type"] in RES_TYPES, f"{cid}: resolution_type")
    rep.need(isinstance(r["resolved"], bool), f"{cid}: resolved")
    rep.need(isinstance(r["t_start"], int) and isinstance(r["duration_s"], int) and r["duration_s"] > 0,
             f"{cid}: t_start/duration_s must be int > 0")
    s = r["sentiment"]
    rep.need(set(s) == {"start", "end"} and all(-2 <= s[k] <= 2 for k in s), f"{cid}: sentiment")
    t = r["truth"]
    rep.need(set(t) == {"issue_signature", "steps", "cluster_key"} and t["steps"], f"{cid}: truth")
    key = t["cluster_key"]
    rep.need(key in ("A", "B") or (key.split("/")[0] == r["topic"] and key in world.issue_keys(r["topic"])),
             f"{cid}: cluster_key {key}")
    if r["incident"]:
        rep.need(key == r["incident"], f"{cid}: cluster_key != incident")
    if not r["turns"]:
        (rep.warn if partial else rep.err)(f"{cid}: no turns")
    for tr in r["turns"]:
        if not (set(tr) <= {"speaker", "text", "say"} and tr.get("speaker") in ("agent", "customer") and tr.get("text")):
            rep.err(f"{cid}: bad turn {tr!r:.80}")
            break
    for tr in r["turns"]:
        for m in PHONE_ANY.finditer(tr["text"]):
            rep.need(bool(PHONE_OK.match(m.group(0).strip())), f"{cid}: phone-like text {m.group(0)!r}")
    if kind == "seed":
        rep.need(cid.startswith("s-") and r["incident"] is None and r["phase"] is None and r["audio"] is None
                 and r["hero"] is None, f"{cid}: seed row constraints")
    else:
        rep.need(bool(re.fullmatch(r"c-\d{5}", cid)) and r["date"] == world.DAY, f"{cid}: day id/date")
        rep.need(r["incident"] in (None, "A", "B"), f"{cid}: incident")
        rep.need(r["phase"] in PHASES and (r["phase"] is None) == (r["incident"] is None), f"{cid}: phase")


def check_audio(rep: Report, ds: Path, r: dict) -> None:
    cid = r["id"]
    stem = ds / "day" / "audio" / cid
    if not rep.need(r["audio"] == f"day/audio/{cid}.wav", f"{cid}: audio path {r['audio']}"):
        return
    for ext in ("wav", "mp3", "peaks.json", "turns.json"):
        if not rep.need(Path(f"{stem}.{ext}").exists(), f"{cid}: missing {ext}"):
            return
    with wave.open(f"{stem}.wav") as w:
        rep.need((w.getnchannels(), w.getframerate(), w.getsampwidth()) == (2, 16000, 2), f"{cid}: wav format")
        dur = w.getnframes() / w.getframerate()
    rep.need(abs(dur - r["duration_s"]) <= 1.0, f"{cid}: duration_s {r['duration_s']} vs wav {dur:.1f}")
    pk = json.loads(Path(f"{stem}.peaks.json").read_text())
    rep.need(pk.get("rate") == 20 and len(pk["agent"]) == len(pk["customer"]) and abs(len(pk["agent"]) - dur * 20) <= 2,
             f"{cid}: peaks shape")
    tj = json.loads(Path(f"{stem}.turns.json").read_text())
    rep.need(len(tj) == len(r["turns"]) and all(set(x) == {"seq", "speaker", "t0", "t1", "text"} for x in tj),
             f"{cid}: turns.json")
    prev = 0.0
    for x, tr in zip(tj, r["turns"]):
        rep.need(x["speaker"] == tr["speaker"] and x["text"] == tr["text"] and x["t0"] >= prev and x["t1"] > x["t0"],
                 f"{cid}: turns.json seq {x['seq']} mismatch/overlap")
        prev = x["t1"]


def check(ds: Path, partial: bool = False) -> Report:
    rep = Report()
    for p in ["manifest.json", "taxonomy.json", "agents.json", "history/calls.jsonl.gz", "seed/calls.jsonl.gz",
              "day/calls.jsonl", "scenario.yaml", "eval/hints.jsonl"]:
        rep.need((ds / p).exists(), f"missing {p}")
    if rep.errors:
        return rep

    tax = json.loads((ds / "taxonomy.json").read_text())
    rep.need([t["id"] for t in tax["topics"]] and {t["id"] for t in tax["topics"]} == TOPICS and len(tax["topics"]) == 12,
             "taxonomy: topic ids")
    for t in tax["topics"]:
        rep.need(2 <= len(t["issues"]) <= 5 and all(i["key"].startswith(t["id"] + "/") for i in t["issues"]),
                 f"taxonomy: issues of {t['id']}")
        rep.need(set(t) == {"id", "label", "share", "aht_median_s", "issues"}, f"taxonomy: keys of {t['id']}")
    rep.need([q["id"] for q in tax["qa_items"]] == QA, "taxonomy: qa_items")
    rep.need(len(tax["regions"]) == 14 and abs(sum(r["weight"] for r in tax["regions"]) - 1) < 0.01, "taxonomy: regions")
    rep.need(len(tax["devices"]) == 6 and any(d["id"] == "WX-300" for d in tax["devices"]), "taxonomy: devices")
    rep.need([i["key"] for i in tax["incidents"]] == ["A", "B"], "taxonomy: incidents")

    agents = json.loads((ds / "agents.json").read_text())
    rep.need([a["id"] for a in agents] == [f"a{i:02d}" for i in range(1, 13)], "agents: ids a01–a12")
    rep.need(all(set(a) == {"id", "name", "short", "team", "voice_id"} for a in agents), "agents: keys")
    rep.need(any(a["short"] == "Jana K." for a in agents) and any(a["name"].startswith("Petr ") for a in agents),
             "agents: hero agents")

    kb_files = sorted((ds / "kb").glob("KB-*.md"))
    issue_keys = {i["key"] for t in tax["topics"] for i in t["issues"]}
    for f in kb_files:
        try:
            fm, body = parse_article(f.read_text())
        except Exception as e:  # noqa: BLE001
            rep.err(f"{f.name}: {e}")
            continue
        rep.need(set(fm) == KB_KEYS, f"{f.name}: frontmatter keys {sorted(set(fm) ^ KB_KEYS)}")
        rep.need(fm.get("id") == f.stem and fm.get("topic") in TOPICS and fm.get("audience") in ("internal", "public"),
                 f"{f.name}: id/topic/audience")
        rep.need(3 <= len(fm.get("steps") or []) <= 6, f"{f.name}: 3–6 steps")
        rep.need(set(fm.get("cluster_keys") or []) <= issue_keys and fm.get("cluster_keys"), f"{f.name}: cluster_keys")
        rep.need("Vzdálen" not in body and "přeplat" not in body, f"{f.name}: must not describe incident A/B fix")
    rep.need(20 <= len(kb_files) <= 30, f"kb: {len(kb_files)} articles")

    hist = read_jsonl(ds / "history" / "calls.jsonl.gz")
    bad = [h["id"] for h in hist if set(h) != HISTORY_KEYS]
    rep.need(not bad, f"history: bad keys in {bad[:3]}")
    rep.need(len(hist) > 30000, f"history: only {len(hist)} rows")

    seed = read_jsonl(ds / "seed" / "calls.jsonl.gz")
    for r in seed:
        check_call(rep, r, "seed", partial)
    rep.need(len(seed) >= 600, f"seed: {len(seed)} < 600")

    dayrows = read_jsonl(ds / "day" / "calls.jsonl")
    for r in dayrows:
        check_call(rep, r, "day", partial)
    rep.need([r["t_start"] for r in dayrows] == sorted(r["t_start"] for r in dayrows), "day: not sorted by t_start")
    rep.need(len({r["id"] for r in dayrows}) == len(dayrows), "day: duplicate ids")
    rep.need(250 <= len(dayrows) <= 420, f"day: {len(dayrows)} calls")
    heroes = {r["hero"]: r for r in dayrows if r["hero"]}
    for hid in ("H1", "H2"):
        rep.need(hid in heroes, f"day: hero {hid} missing")
    for hid in ("H3", "H4", "H5"):
        if hid not in heroes:
            rep.warn(f"day: optional hero {hid} missing")
    for hid, r in heroes.items():
        rep.need(len(r["questions"]) == 4, f"{hid}: needs exactly 4 questions")
        check_audio(rep, ds, r)
    for r in dayrows:
        if r["audio"] and not r["hero"]:
            check_audio(rep, ds, r)
            rep.need(len(r["questions"]) <= 4, f"{r['id']}: ≤ 4 questions")

    # Story constraints.
    if "H1" in heroes and "H2" in heroes:
        h1_end = heroes["H1"]["t_start"] + heroes["H1"]["duration_s"]
        h2_end = heroes["H2"]["t_start"] + heroes["H2"]["duration_s"]
        for r in dayrows:
            if r["incident"] == "A" and not r["hero"]:
                end = r["t_start"] + r["duration_s"]
                rep.need(end > h1_end, f"{r['id']}: incident A call ends before H1 ends")
                if r["resolved"]:
                    rep.need(end > h2_end, f"{r['id']}: resolved incident A call ends before H2 ends")
    if "H4" in heroes:
        h4_end = heroes["H4"]["t_start"] + heroes["H4"]["duration_s"]
        for r in dayrows:
            if r["incident"] == "B" and not r["hero"] and r["resolved"]:
                rep.need(r["t_start"] + r["duration_s"] > h4_end, f"{r['id']}: resolved B before H4 ends")
    rep.need(not any(r["incident"] for r in seed), "seed: contains incident calls")

    sc = yaml.safe_load((ds / "scenario.yaml").read_text())
    ids = [b["id"] for b in sc.get("beats", [])]
    rep.need(ids == [f"B{i}" for i in range(9)], f"scenario: beats {ids}")
    by_id = {r["id"]: r for r in dayrows}
    for b in sc.get("beats", []):
        rep.need(b.get("kind") in ("fast", "realtime", "static") and isinstance(b.get("st_from"), int),
                 f"scenario {b.get('id')}: kind/st_from")
        if b.get("kind") == "realtime":
            rep.need(b.get("call") in by_id and by_id[b["call"]]["hero"], f"scenario {b['id']}: call {b.get('call')}")
        if b.get("kind") == "fast":
            rep.need(isinstance(b.get("st_to"), int) and isinstance(b.get("wall_s"), int), f"scenario {b['id']}: fast")

    hints = read_jsonl(ds / "eval" / "hints.jsonl")
    all_ids = by_id.keys() | {r["id"] for r in seed}
    for h in hints:
        rep.need(set(h) == {"id", "call", "query", "expected_cluster_key"} and h["call"] in all_ids,
                 f"eval {h.get('id')}: bad row")
    n_inc = sum(1 for r in dayrows if r["incident"] and not r["hero"] and r["turns"])
    if not partial:
        rep.need(len(hints) >= n_inc + 100, f"eval: {len(hints)} rows, expected ≥ {n_inc} incident + 100 normal")

    man = json.loads((ds / "manifest.json").read_text())
    rep.need({"contract", "version", "seed", "brand", "day", "created", "counts", "models", "throughput", "attribution"}
             <= set(man), "manifest: keys")
    cnt = man.get("counts", {})
    rep.need(cnt.get("history") == len(hist) and cnt.get("seed") == len(seed) and cnt.get("day") == len(dayrows)
             and cnt.get("kb") == len(kb_files)
             and cnt.get("day_audio") == sum(1 for r in dayrows if r["audio"]), f"manifest: counts {cnt}")

    # Global phone scan over every text file.
    for f in [ds / "day" / "calls.jsonl", *kb_files]:
        for m in re.finditer(r"\+420[ \d]{6,14}\d", f.read_text()):
            rep.need(bool(PHONE_OK.match(m.group(0))), f"{f.name}: phone {m.group(0)!r} outside fake range")
    return rep
