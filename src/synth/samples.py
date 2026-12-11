"""30 s female + male Piper samples (raw and telephone-distorted) from hero lines."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from . import audio
from .hero import load_heroes

REPO = Path(__file__).resolve().parents[2]


def _collect(turns: list[tuple[str, str]], gender: str, tts: audio.PiperTTS, target_s: float = 30.0) -> np.ndarray:
    parts, total = [], 0.0
    for _spk, text in turns:
        a, sr = tts.synth(text, gender)
        a = audio.trim(audio.resample(a, sr, audio.OUT_SR), audio.OUT_SR)
        parts += [a, np.zeros(int(0.4 * audio.OUT_SR), np.float32)]
        total += len(a) / audio.OUT_SR + 0.4
        if total >= target_s:
            break
    return np.concatenate(parts)


def make_samples(out: Path) -> None:
    out = out if out.is_absolute() else REPO / out
    out.mkdir(parents=True, exist_ok=True)
    tts = audio.PiperTTS(REPO / "cache")
    h = {x["id"]: x for x in load_heroes()}
    female = [(t["speaker"], t.get("say") or t["text"]) for t in h["H1"]["turns"] if t["speaker"] == "agent"]
    male = [(t["speaker"], t.get("say") or t["text"]) for t in h["H1"]["turns"] if t["speaker"] == "customer"]
    for name, lines, g in (("piper-female", female, "f"), ("piper-male", male, "m")):
        a = _collect(lines, g, tts)
        audio.write_wav(out / f"{name}.wav", a, audio.OUT_SR)
        tel = audio.telephone(np.stack([a, a], axis=1), audio.OUT_SR, seed=1)[:, 0]
        audio.write_wav(out / f"{name}-telefon.wav", tel, audio.OUT_SR)
        print(f"{out / name}.wav  {len(a) / audio.OUT_SR:.1f} s")
