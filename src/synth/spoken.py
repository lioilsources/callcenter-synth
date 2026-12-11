"""Spoken form of written Czech text for TTS (Piper mispronounces abbreviations and model names)."""

from __future__ import annotations

import re

# Order matters: longer tokens first.
SPOKEN = [
    (r"\bWX-300\b", "vé iks tři sta"),
    (r"\bWX-200\b", "vé iks dvě stě"),
    (r"\bTB-10\b", "té bé deset"),
    (r"\bOrbit 5G\b", "Orbit pět gé"),
    (r"\bVDSL\b", "vé dé es el"),
    (r"\bDSL\b", "dé es el"),
    (r"\bWi-?Fi\b", "vajfaj"),
    (r"\beSIM\b", "í sim"),
    (r"\bSIM\b", "sim"),
    (r"\bSMS\b", "es em es"),
    (r"\bPUK\b", "puk"),
    (r"\bPIN\b", "pin"),
    (r"\bOKU\b", "ó ká ú"),
    (r"\bVoLTE\b", "volte"),
    (r"\bTV\b", "televize"),
    (r"\bKč\b", "korun"),
]
_COMPILED = [(re.compile(p), r) for p, r in SPOKEN]


def spoken(text: str) -> str:
    out = text
    for pat, rep in _COMPILED:
        out = pat.sub(rep, out)
    return out


def with_say(turn: dict) -> dict:
    """Return the turn with `say` set when the spoken form differs (explicit `say` wins)."""
    t = {"speaker": turn["speaker"], "text": turn["text"].strip()}
    say = turn.get("say") or spoken(t["text"])
    if say != t["text"]:
        t["say"] = say
    return t
