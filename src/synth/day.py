"""Day D (2026-12-15) 13:30–15:30: background calls + incident A/B + hero calls."""

from __future__ import annotations

import datetime as dt
import math
import random

from . import briefs, history, issues, world
from .hero import hero_row

DAY_FROM = 13 * 3600 + 30 * 60   # 13:30
DAY_TO = 15 * 3600 + 30 * 60     # 15:30
INCIDENT_A_FROM = 14 * 3600 + 3 * 60   # 14:03
INCIDENT_A_PEAK = 14 * 3600 + 40 * 60  # 14:40
RUNBOOK_ST = 14 * 3600 + 40 * 60       # runbook approved in B6 → post_runbook afterwards
INCIDENT_A_N = 60                      # incl. heroes
INCIDENT_B_FROM = 14 * 3600 + 25 * 60
INCIDENT_B_N = 8                       # incl. H4
PHASE_MEDIAN = {"pre_fix": 420, "post_hint": 120, "post_runbook": 90}
ID_OFFSET = 400


def _a_density(t: float) -> float:
    if t < INCIDENT_A_FROM:
        return 0.0
    if t <= INCIDENT_A_PEAK:
        return 0.4 + 0.6 * (t - INCIDENT_A_FROM) / (INCIDENT_A_PEAK - INCIDENT_A_FROM)
    return math.exp(-(t - INCIDENT_A_PEAK) / 1500)


def _sample_times(rng: random.Random, n: int, lo: int, hi: int, density) -> list[int]:
    out = []
    while len(out) < n:
        t = rng.uniform(lo, hi)
        if rng.random() < density(t):
            out.append(int(t))
    return sorted(out)


class AgentPool:
    """Avoid giving one agent two overlapping calls (best effort)."""

    def __init__(self):
        self.busy: dict[str, list[tuple[int, int]]] = {a["id"]: [] for a in world.AGENTS}

    def free(self, aid: str, t0: int, t1: int) -> bool:
        return all(t1 <= b0 or t0 >= b1 for b0, b1 in self.busy[aid])

    def take(self, aid: str, t0: int, t1: int) -> None:
        self.busy[aid].append((t0, t1))

    def pick(self, rng: random.Random, topic: str, t0: int, t1: int) -> str:
        for _ in range(20):
            aid = world.pick_agent(rng, topic)
            if self.free(aid, t0, t1):
                break
        self.take(aid, t0, t1)
        return aid


def _incident_sentiment(rng: random.Random, resolved: bool) -> dict:
    start = rng.choice([-2, -1, -1])
    end = rng.choice([1, 2]) if resolved else rng.choice([-2, -1, -1, 0])
    return {"start": start, "end": end}


def generate(seed: int, heroes: list[dict], hero_dur: dict[str, float]) -> list[tuple[dict, dict]]:
    """Returns [(row, meta)] sorted by t_start with ids assigned. Hero rows have meta['hero']."""
    rng = random.Random(f"day:{seed}")
    date = world.DAY
    pool = AgentPool()
    H = {h["id"]: h for h in heroes}
    hero_end = {hid: H[hid]["t_start"] + math.ceil(hero_dur[hid]) for hid in H}
    h1_end = hero_end.get("H1", INCIDENT_A_FROM + 300)
    h2_start = H["H2"]["t_start"] if "H2" in H else h1_end
    h2_end = hero_end.get("H2", h1_end)
    h4_start = H["H4"]["t_start"] if "H4" in H else INCIDENT_B_FROM
    h4_end = hero_end.get("H4", h4_start)

    items: list[tuple[dict, dict]] = []
    for h in heroes:
        row = hero_row(h, "", date)
        row["duration_s"] = math.ceil(hero_dur[h["id"]])
        pool.take(h["agent_id"], h["t_start"], h["t_start"] + row["duration_s"])
        items.append((row, {"hero": h["id"], "gender": h["customer_gender"]}))

    # Background flow from the Tuesday hourly profile.
    d = dt.date.fromisoformat(date)
    times: list[int] = []
    for hour in (13, 14, 15):
        lo, hi = max(DAY_FROM, hour * 3600), min(DAY_TO, (hour + 1) * 3600)
        if hi <= lo:
            continue
        lam = history.hourly_rate(d, hour) * (hi - lo) / 3600
        times += [rng.randint(lo, hi - 1) for _ in range(history.poisson(rng, lam))]
    for t in sorted(times):
        topic = history.pick_topic(rng)
        issue = rng.choice(world.issue_keys(topic))
        dur = history.lognormal_duration(rng, world.TOPIC[topic]["aht_median_s"])
        resolved = issue != "internet_porucha/technik" and rng.random() < 0.78
        agent = pool.pick(rng, topic, t, t + dur)
        row, meta = briefs.normal_brief(rng, cid="", date=date, t_start=t, duration_s=dur, agent_id=agent,
                                        topic=topic, issue=issue, resolved=resolved, day=True)
        items.append((row, meta))

    # Incident A background calls.
    n_hero_a = sum(1 for h in heroes if h.get("incident") == "A")
    for t in _sample_times(rng, INCIDENT_A_N - n_hero_a, INCIDENT_A_FROM, DAY_TO, _a_density):
        phase = "pre_fix" if t < h2_start else ("post_hint" if t < RUNBOOK_ST else "post_runbook")
        dur = history.lognormal_duration(rng, PHASE_MEDIAN[phase], sigma=0.25, lo=45)
        variant = "fix"
        if phase == "pre_fix":
            r = rng.random()
            res_type = "escalated" if r < 0.75 else ("unresolved" if r < 0.85 else "fixed_on_call")
            if res_type == "fixed_on_call" and t + dur < h2_end + 30:
                res_type = "escalated"
            variant = "self_found" if res_type == "fixed_on_call" else "pre"
        else:
            fail = 0.15 if phase == "post_hint" else 0.07
            res_type = "escalated" if rng.random() < fail else "fixed_on_call"
            if res_type == "escalated":
                variant = "offline"
        resolved = res_type == "fixed_on_call"
        # Constraints: nothing ends before H1 ends; nothing resolved ends before H2 ends.
        if t + dur < h1_end + 5:
            dur = h1_end + 5 - t + rng.randint(10, 90)
        if resolved and t + dur < h2_end + 5:
            dur = h2_end + 5 - t + rng.randint(5, 40)
        steps = {"pre": issues.INCIDENT_A_PRE, "offline": issues.INCIDENT_A_OFFLINE}.get(variant, issues.INCIDENT_A_FIX)
        customer, gender = world.fake_customer(rng, "internet_porucha", "A", True)
        agent = pool.pick(rng, "internet_porucha", t, t + dur)
        row = briefs.base_row(cid="", date=date, t_start=t, duration_s=dur, agent_id=agent, customer=customer,
                              topic="internet_porucha", incident="A", phase=phase, resolved=resolved,
                              resolution_type=res_type, sentiment=_incident_sentiment(rng, resolved),
                              issue_signature=issues.INCIDENT_A_SIG, steps=list(steps), cluster_key="A")
        items.append((row, {"gender": gender, "identity": "start", "variant": variant}))

    # Incident B background calls.
    n_hero_b = sum(1 for h in heroes if h.get("incident") == "B")
    for t in _sample_times(rng, INCIDENT_B_N - n_hero_b, INCIDENT_B_FROM, DAY_TO, lambda _t: 1.0):
        phase = "pre_fix" if t < h4_start else "post_hint"
        resolved = phase == "post_hint" and rng.random() < 0.9
        res_type = "fixed_on_call" if resolved else "callback"
        dur = history.lognormal_duration(rng, 330 if phase == "pre_fix" else 170, sigma=0.25, lo=60)
        if resolved and t + dur < h4_end + 5:
            dur = h4_end + 5 - t + rng.randint(5, 40)
        customer, gender = world.fake_customer(rng, "vyuctovani", "B", True)
        agent = pool.pick(rng, "vyuctovani", t, t + dur)
        steps = issues.INCIDENT_B_FIX if resolved else issues.INCIDENT_B_PRE
        row = briefs.base_row(cid="", date=date, t_start=t, duration_s=dur, agent_id=agent, customer=customer,
                              topic="vyuctovani", incident="B", phase=phase, resolved=resolved,
                              resolution_type=res_type, sentiment=_incident_sentiment(rng, resolved),
                              issue_signature=issues.INCIDENT_B_SIG, steps=list(steps), cluster_key="B")
        items.append((row, {"gender": gender, "identity": "start", "variant": "fix" if resolved else "pre"}))

    items.sort(key=lambda it: (it[0]["t_start"], it[0]["hero"] or ""))
    for i, (row, _meta) in enumerate(items, 1):
        cid = f"c-{ID_OFFSET + i:05d}"
        row["id"] = cid
        if row["hero"]:
            row["audio"] = f"day/audio/{cid}.wav"
    return items
