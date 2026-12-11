import random
import re

from synth import world
from synth.num2words import cardinal, spell_digits
from synth.spoken import spoken, with_say


def test_taxonomy_shape():
    tax = world.taxonomy()
    assert len(tax["topics"]) == 12
    assert abs(sum(t["share"] for t in tax["topics"]) - 1) < 1e-6
    assert all(2 <= len(t["issues"]) <= 5 for t in tax["topics"])
    assert len(tax["regions"]) == 14
    assert len(tax["devices"]) == 6


def test_fake_phone_range():
    rng = random.Random(1)
    for _ in range(500):
        assert re.fullmatch(r"\+420 199 0\d{2} \d{3}", world.fake_phone(rng))  # devconv:allow-ip


def test_customer_fields():
    rng = random.Random(2)
    c, g = world.fake_customer(rng, "internet_porucha", "A", True)
    assert c["device"] == "WX-300" and c["firmware"] == "3.2.1" and g in "mf"
    assert re.fullmatch(r"\d{8}", c["customer_no"])


def test_spoken_forms():
    assert spoken("modem WX-300 a VDSL") == "modem vé iks tři sta a vé dé es el"
    assert with_say({"speaker": "agent", "text": "Dobrý den."}) == {"speaker": "agent", "text": "Dobrý den."}
    assert "say" in with_say({"speaker": "agent", "text": "Modem WX-300."})


def test_numbers():
    assert cardinal(1290) == "tisíc dvě stě devadesát"
    assert cardinal(2480) == "dva tisíce čtyři sta osmdesát"
    assert spell_digits("platba 500 Kč za WX-300", re.compile("WX-300")) == "platba pět set Kč za WX-300"
