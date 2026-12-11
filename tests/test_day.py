from synth import build, day, history, hero


def _items():
    hs = hero.load_heroes()
    return day.generate(7, hs, {h["id"]: build.estimate_duration(h["turns"]) for h in hs})


def test_deterministic_and_size():
    a, b = _items(), _items()
    assert [r["id"] for r, _ in a] == [r["id"] for r, _ in b]
    assert [r["customer"] for r, _ in a] == [r["customer"] for r, _ in b]
    assert 280 <= len(a) <= 380


def test_story_constraints():
    rows = [r for r, _ in _items()]
    h = {r["hero"]: r for r in rows if r["hero"]}
    h1_end = h["H1"]["t_start"] + h["H1"]["duration_s"]
    h2_end = h["H2"]["t_start"] + h["H2"]["duration_s"]
    for r in rows:
        if r["incident"] == "A" and not r["hero"]:
            assert r["t_start"] >= day.INCIDENT_A_FROM
            assert r["t_start"] + r["duration_s"] > h1_end
            if r["resolved"]:
                assert r["t_start"] + r["duration_s"] > h2_end
    assert [r["t_start"] for r in rows] == sorted(r["t_start"] for r in rows)


def test_history_weekday_vs_weekend():
    rows = history.generate(7)
    by_date = {}
    for r in rows:
        by_date[r["date"]] = by_date.get(r["date"], 0) + 1
    assert by_date["2026-12-08"] > 1.5 * by_date["2026-12-06"]  # Tuesday vs Sunday
    assert not any(r["resolved"] for r in rows if r["_issue"] == "internet_porucha/technik")
