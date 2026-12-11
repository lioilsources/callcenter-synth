"""30 days of call metadata without transcripts (programmatic, no LLM)."""

from __future__ import annotations

import datetime as dt
import math
import random

from . import world

HIST_FROM = dt.date(2026, 11, 15)
HIST_TO = dt.date(2026, 12, 14)
WEEKDAY_MEAN = 1650
WEEKEND_MEAN = 850
# Share of daily calls per hour 7..21; peaks 10–11 and 14–16.
HOUR_PROFILE = {7: .025, 8: .055, 9: .070, 10: .078, 11: .077, 12: .064, 13: .064, 14: .074,
                15: .075, 16: .073, 17: .066, 18: .060, 19: .050, 20: .040, 21: .029}
_HSUM = sum(HOUR_PROFILE.values())
HOUR_PROFILE = {h: v / _HSUM for h, v in HOUR_PROFILE.items()}
RESOLVED_RATE = (0.70, 0.85)
SIGMA = 0.45


def hourly_rate(date: dt.date, hour: int) -> float:
    mean = WEEKEND_MEAN if date.weekday() >= 5 else WEEKDAY_MEAN
    return mean * HOUR_PROFILE.get(hour, 0.0)


def lognormal_duration(rng: random.Random, median: float, sigma: float = SIGMA, lo: int = 40, hi: int = 1800) -> int:
    return int(min(hi, max(lo, round(median * math.exp(rng.gauss(0, sigma))))))


def pick_topic(rng: random.Random) -> str:
    return rng.choices(world.TOPIC_IDS, weights=[t["share"] for t in world.TOPICS])[0]


def poisson(rng: random.Random, lam: float) -> int:
    # Normal approximation is fine for lam > 30; exact Knuth otherwise.
    if lam > 30:
        return max(0, round(rng.gauss(lam, math.sqrt(lam))))
    L, k, p = math.exp(-lam), 0, 1.0
    while True:
        p *= rng.random()
        if p <= L:
            return k
        k += 1


def generate(seed: int) -> list[dict]:
    """Rows with internal `_issue` (stripped before writing)."""
    rng = random.Random(f"history:{seed}")
    topic_resolved = {t: rng.uniform(*RESOLVED_RATE) for t in world.TOPIC_IDS}
    rows: list[dict] = []
    d = HIST_FROM
    while d <= HIST_TO:
        day_rows = []
        for hour in HOUR_PROFILE:
            for _ in range(poisson(rng, hourly_rate(d, hour))):
                topic = pick_topic(rng)
                issue = rng.choice(world.issue_keys(topic))
                device, _fw = world.pick_device(rng, topic, None, day=False)
                day_rows.append({
                    "date": d.isoformat(),
                    "t_start": hour * 3600 + rng.randrange(3600),
                    "duration_s": lognormal_duration(rng, world.TOPIC[topic]["aht_median_s"]),
                    "agent_id": world.pick_agent(rng, topic),
                    "topic": topic,
                    "region": world.pick_region(rng),
                    "device": device,
                    "resolved": issue != "internet_porucha/technik" and rng.random() < topic_resolved[topic],
                    "incident": None,
                    "_issue": issue,
                })
        day_rows.sort(key=lambda r: r["t_start"])
        rows.extend(day_rows)
        d += dt.timedelta(days=1)
    for i, r in enumerate(rows, 1):
        r["id"] = f"h-{i:06d}"
    return rows


HISTORY_FIELDS = ["id", "date", "t_start", "duration_s", "agent_id", "topic", "region", "device", "resolved", "incident"]


def public_row(r: dict) -> dict:
    return {k: r[k] for k in HISTORY_FIELDS}
