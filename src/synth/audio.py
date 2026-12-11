"""TTS per turn (cached) → stereo mix → telephone distortion → wav/mp3/peaks/turns (contract day/audio)."""

from __future__ import annotations

import hashlib
import io
import json
import os
import random
import subprocess
import tempfile
import wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx
import numpy as np

from . import world

PIPER_VOICES = {"f": "piper-cs-kasandra-medium", "m": "piper-cs-jirka-medium"}
OUT_SR = 16000
LEAD_S = 0.6
TAIL_S = 0.8
PAUSE_S = (0.2, 0.6)
NOISE_DBFS = -45.0
MIX_GAIN = 0.6
PEAK_RATE = 20


def tts_url() -> str:
    return os.environ.get("SYNTH_TTS_URL", "http://127.0.0.1:18102/synthesize")


def read_wav(data: bytes) -> tuple[np.ndarray, int]:
    with wave.open(io.BytesIO(data)) as w:
        sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(w.getnframes())
    if sw != 2:
        raise ValueError(f"unsupported sample width {sw}")
    a = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    if ch > 1:
        a = a.reshape(-1, ch).mean(axis=1)
    return a, sr


def write_wav(path: Path, data: np.ndarray, sr: int) -> None:
    """data: float32 (n,) or (n, ch) in [-1, 1] → PCM s16."""
    d = data if data.ndim == 2 else data[:, None]
    pcm = (np.clip(d, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(d.shape[1])
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


class PiperTTS:
    name = "piper-cs"

    def __init__(self, cache_dir: Path, url: str | None = None):
        self.cache = cache_dir / "tts" / "piper"
        self.cache.mkdir(parents=True, exist_ok=True)
        self.url = url or tts_url()

    def voice(self, gender: str) -> str:
        return PIPER_VOICES[gender]

    def synth(self, text: str, gender: str) -> tuple[np.ndarray, int]:
        model = self.voice(gender)
        key = hashlib.sha1(f"{model}\n{text}".encode()).hexdigest()
        f = self.cache / f"{key}.wav"
        if not f.exists():
            req = json.dumps({"text": text, "language": "cs", "model": model}, ensure_ascii=False)
            r = httpx.post(self.url, files={"request": (None, req)}, timeout=300)
            if r.status_code != 200:
                raise RuntimeError(f"TTS HTTP {r.status_code}: {r.text[:500]}")
            tmp = f.with_suffix(".part")
            tmp.write_bytes(r.content)
            tmp.rename(f)
        return read_wav(f.read_bytes())


def trim(a: np.ndarray, sr: int, thr: float = 0.01, pad_s: float = 0.03) -> np.ndarray:
    idx = np.flatnonzero(np.abs(a) > thr)
    if idx.size == 0:
        return a[:0]
    pad = int(pad_s * sr)
    return a[max(0, idx[0] - pad): min(len(a), idx[-1] + pad)]


def resample(a: np.ndarray, sr: int, out_sr: int) -> np.ndarray:
    if sr == out_sr:
        return a
    n = int(round(len(a) * out_sr / sr))
    x = np.linspace(0, len(a) - 1, n)
    return np.interp(x, np.arange(len(a)), a).astype(np.float32)


def telephone(stereo: np.ndarray, sr: int, seed: int) -> np.ndarray:
    """300–3400 Hz band, 8 kHz μ-law round trip, line noise, back to 16 kHz float."""
    with tempfile.TemporaryDirectory() as td:
        src, mu = Path(td) / "in.wav", Path(td) / "mu.wav"
        write_wav(src, stereo, sr)
        af = "highpass=f=300,highpass=f=300,lowpass=f=3400,lowpass=f=3400"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-af", af,
                        "-ar", "8000", "-c:a", "pcm_mulaw", str(mu)], check=True)
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(mu), "-ar", str(OUT_SR),
                              "-c:a", "pcm_s16le", "-f", "s16le", "-"], check=True, capture_output=True).stdout
    out = np.frombuffer(raw, dtype="<i2").astype(np.float32).reshape(-1, 2) / 32768.0
    noise_rms = 10 ** (NOISE_DBFS / 20)
    out = out + np.random.default_rng(seed).normal(0, noise_rms, out.shape).astype(np.float32)
    return np.clip(out, -1, 1)


def peaks(stereo: np.ndarray, sr: int) -> dict:
    hop = sr // PEAK_RATE
    n = int(np.ceil(len(stereo) / hop))
    padded = np.zeros((n * hop, 2), np.float32)
    padded[: len(stereo)] = np.abs(stereo)
    p = padded.reshape(n, hop, 2).max(axis=1)
    m = float(p.max()) or 1.0
    p = p / m
    return {"rate": PEAK_RATE, "duration_s": round(len(stereo) / sr, 2),
            "agent": [round(float(v), 3) for v in p[:, 0]],
            "customer": [round(float(v), 3) for v in p[:, 1]]}


def render_call(call: dict, customer_gender: str, out_dir: Path, tts: PiperTTS) -> dict:
    """Render one call. Writes <id>.wav/.mp3/.peaks.json/.turns.json; returns {duration_s, turns}."""
    cid = call["id"]
    agent_g = world.agent_gender(call["agent_id"])
    gender = {"agent": agent_g, "customer": customer_gender}
    texts = [(t["speaker"], t.get("say") or t["text"]) for t in call["turns"]]
    with ThreadPoolExecutor(4) as ex:
        clips = list(ex.map(lambda st: tts.synth(st[1], gender[st[0]]), texts))
    clips = [trim(resample(a, sr, OUT_SR), OUT_SR) for a, sr in clips]

    rng = random.Random(f"pause:{cid}")
    t = LEAD_S
    spans = []
    for (spk, _), a in zip(texts, clips):
        t0 = t
        t1 = t0 + len(a) / OUT_SR
        spans.append((spk, t0, t1, a))
        t = t1 + rng.uniform(*PAUSE_S)
    total = spans[-1][2] + TAIL_S
    mix = np.zeros((int(np.ceil(total * OUT_SR)), 2), np.float32)
    for spk, t0, _, a in spans:
        i = int(round(t0 * OUT_SR))
        mix[i: i + len(a), 0 if spk == "agent" else 1] += a * MIX_GAIN

    seed = int(hashlib.sha1(cid.encode()).hexdigest()[:8], 16)
    final = telephone(mix, OUT_SR, seed)
    out_dir.mkdir(parents=True, exist_ok=True)
    wav = out_dir / f"{cid}.wav"
    write_wav(wav, final, OUT_SR)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-ac", "2", "-b:a", "64k",
                    str(out_dir / f"{cid}.mp3")], check=True)
    (out_dir / f"{cid}.peaks.json").write_text(json.dumps(peaks(final, OUT_SR)))
    turns = [{"seq": i + 1, "speaker": spk, "t0": round(t0, 2), "t1": round(t1, 2), "text": call["turns"][i]["text"]}
             for i, (spk, t0, t1, _) in enumerate(spans)]
    (out_dir / f"{cid}.turns.json").write_text(json.dumps(turns, ensure_ascii=False, indent=1))
    return {"duration_s": round(len(final) / OUT_SR, 2), "turns": turns}
