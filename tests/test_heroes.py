import re

from synth.hero import load_heroes

SYMPTOMS = ["internet", "televize", "oranžově", "WX-300"]


def heroes():
    return {h["id"]: h for h in load_heroes()}


def test_all_heroes_have_four_questions_and_no_digits():
    for h in load_heroes():
        assert len(h["questions"]) == 4, h["id"]
        for t in h["turns"]:
            assert t["speaker"] in ("agent", "customer")
            assert not re.search(r"\d", re.sub(r"WX-300", "", t["text"])), (h["id"], t["text"])
        assert h["turns"][0]["speaker"] == "agent"


def test_h1_identity_after_disclosure():
    h = heroes()["H1"]
    t3 = h["turns"][2]["text"]
    assert "Jiskra Doma" in t3 and "WX-300" in t3
    first_dob = next(i for i, t in enumerate(h["turns"], 1) if "datum narození" in t["text"])
    assert first_dob > 3
    assert h["qa_expected"]["identity_check"]["pass"] is False


def test_h2_hint_trigger_by_second_customer_turn():
    h = heroes()["H2"]
    cust = [t["text"] for t in h["turns"] if t["speaker"] == "customer"][:2]
    words = " ".join(cust).split()
    assert len(words) >= 12
    second = cust[1]
    assert all(s in second for s in SYMPTOMS)


def test_say_for_device_names():
    for h in load_heroes():
        for t in h["turns"]:
            if "WX-300" in t["text"]:
                assert "vé iks tři sta" in t["say"]
