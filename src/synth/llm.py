"""LLM dialog generation: brief → JSON turns. Async, cached per call, resumable."""

from __future__ import annotations

import asyncio
import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path

import httpx

from . import world
from .num2words import spell_digits

SYSTEM = (
    "Píšeš realistické přepisy telefonních hovorů na zákaznickou linku fiktivního operátora Jiskra Mobil. "
    "Piš přirozenou mluvenou češtinou, krátké věty, bez scénických poznámek, bez emotikonů a bez odrážek. "
    "Všechna čísla, částky, data a časy piš slovy (např. „tisíc dvě stě korun“, „čtrnáctého června“). "
    "Piš gramaticky správně, data řekni běžně („devatenáctého května devatenáct set osmdesát devět“). "
    "Nevymýšlej žádná telefonní čísla ani čísla bankovních účtů; když je potřeba, řekni třeba „to číslo, které jste mi poslal“. "
    "Názvy zařízení piš přesně (WX-300, WX-200, TB-10, Orbit 5G, Lumio S8, Kvant 12). "
    "Vrať jen JSON objekt tvaru {\"turns\": [{\"speaker\": \"agent\"|\"customer\", \"text\": \"…\"}]}."
)

RES_DESC = {
    "fixed_on_call": "problém se během hovoru vyřeší",
    "info_only": "zákazník dostane jen informaci, nic se nemění",
    "callback": "domluví se zpětné volání nebo reklamace, výsledek přijde později",
    "escalated": "operátor problém nevyřeší a předá ho technické podpoře nebo specialistovi",
    "unresolved": "problém zůstane nevyřešený, zákazník zavolá jindy",
}
SENT = {-2: "velmi rozzlobený", -1: "nespokojený", 0: "neutrální", 1: "spokojený", 2: "velmi spokojený"}

INCIDENT_A_CTX = {
    "pre": ("Volajícímu nejde internet ani televize, na modemu WX-300 bliká oranžově kontrolka Internet. "
            "Operátor o žádné hromadné poruše neví. Zkouší restart modemu a kontrolu kabelů, nic nepomůže, "
            "a tak případ předá technické podpoře. O typu připojení ani o Vzdálené správě se v hovoru nemluví."),
    "self_found": ("Volajícímu nejde internet ani televize, na modemu WX-300 bliká oranžově kontrolka Internet. "
                   "Restart nepomůže. Operátor dlouho hledá a nakonec ve Vzdálené správě najde typ připojení "
                   "přepnutý na Automaticky, přepne ho na VDSL, uloží a modem restartuje na dálku."),
    "fix": ("Volajícímu nejde internet ani televize, na modemu WX-300 bliká oranžově kontrolka Internet. "
            "Operátor ví, že dnes jde o známý problém po aktualizaci firmwaru: ve Vzdálené správě přepne typ "
            "připojení z Automaticky na VDSL, uloží, restartuje modem na dálku a ověří zelenou kontrolku."),
    "offline": ("Volajícímu nejde internet ani televize, na modemu WX-300 bliká oranžově kontrolka Internet. "
                "Operátor chce změnit typ připojení ve Vzdálené správě, ale modem se tam nehlásí. Restart nepomůže, "
                "operátor případ eskaluje technické podpoře."),
}
INCIDENT_B_CTX = {
    "pre": ("Volajícímu dnes ráno odešlo inkaso za fakturu dvakrát. Operátor obě platby vidí, "
            "ale neví, jak postupovat, slíbí prověření a zpětné volání oddělení plateb."),
    "fix": ("Volajícímu dnes ráno odešlo inkaso za fakturu dvakrát. Operátor ověří duplicitu, "
            "založí žádost o vrácení přeplatku, zákazník dostane potvrzení v SMS a peníze přijdou do pěti pracovních dnů."),
}


def llm_url() -> str:
    return os.environ.get("SYNTH_LLM_URL", "http://127.0.0.1:18000/v1").rstrip("/")


def llm_model() -> str:
    return os.environ.get("SYNTH_LLM_MODEL", "qwen3-30b-a3b")


REGION_LABEL = {r["id"]: r["label"] for r in world.REGIONS}


def _date_cs(iso: str) -> str:
    y, m, d = (int(x) for x in iso.split("-"))
    return f"{d}. {m}. {y}"


def target_turns(duration_s: int) -> int:
    return max(8, min(28, round(duration_s / 16)))


def build_prompt(row: dict, meta: dict) -> str:
    agent = world.AGENT[row["agent_id"]]
    ag = "operátorka" if agent["voice_id"].startswith("f") else "operátor"
    cg = meta.get("gender", "m")
    c = row["customer"]
    lines = [
        f"Hovor proběhl {_date_cs(row['date'])}; data v hovoru (faktury, termíny) vztahuj k tomuto dni.",
        f"Hovor na linku Jiskra Mobil. {ag.capitalize()} se jmenuje {agent['name']} a představí se celým jménem.",
        f"Volá {'zákaznice' if cg == 'f' else 'zákazník'} {c['name']} "
        f"({'mluví v ženském rodě' if cg == 'f' else 'mluví v mužském rodě'}), {REGION_LABEL[c['region']]}.",
        f"Údaje pro ověření: datum narození {_date_cs(c['birth_date'])}, zákaznické číslo {c['customer_no']} "
        f"(vyslovuje se po číslicích, piš slovy), adresa {c['address']}. Jiné osobní údaje si nevymýšlej.",
    ]
    if c.get("device"):
        dev = world.DEVICE[c["device"]]["label"]
        lines.append(f"Zařízení: {dev}" + (f", firmware {c['firmware']}" if c.get("firmware") else "") + ".")
    tariff = next(t["label"] for t in world.TARIFFS if t["id"] == c["tariff"]) if c.get("tariff") else None
    if tariff:
        lines.append(f"Tarif: {tariff}.")
    if row["incident"] == "A":
        lines.append("Situace: " + INCIDENT_A_CTX[meta.get("variant", "fix")])
    elif row["incident"] == "B":
        lines.append("Situace: " + INCIDENT_B_CTX[meta.get("variant", "fix")])
    else:
        topic = world.TOPIC[row["topic"]]["label"]
        lines.append(f"Téma: {topic} – {world.issue_label(row['truth']['cluster_key'])}.")
    lines.append("Operátor v hovoru provede tyto kroky v tomto pořadí (vlastními slovy):")
    lines += [f"- {s}" for s in row["truth"]["steps"]]
    lines.append(f"Výsledek: {RES_DESC[row['resolution_type']]}.")
    ident = meta.get("identity", "start")
    if ident == "start":
        lines.append("Na začátku operátor ověří totožnost (datum narození nebo zákaznické číslo); zákazník ho řekne slovy.")
    elif ident == "late":
        lines.append("Operátor nejdřív sdělí údaje o smlouvě a totožnost ověří až později v hovoru.")
    else:
        lines.append("Totožnost se neověřuje, jde jen o obecnou informaci.")
    lines.append(f"Nálada zákazníka na začátku: {SENT[row['sentiment']['start']]}, na konci: {SENT[row['sentiment']['end']]}.")
    lines.append(f"Hovor má přibližně {target_turns(row['duration_s'])} replik, střídají se agent a customer, začíná agent. "
                 "Na konci operátor krátce shrne výsledek a rozloučí se.")
    return "\n".join(lines)


ALLOWED_DIGIT_TOKENS = re.compile(r"WX-300|WX-200|TB-10|Orbit 5G|Kvant 12|Lumio S8|3\.2\.1|5G")


def validate(obj: object) -> list[dict]:
    if not isinstance(obj, dict) or not isinstance(obj.get("turns"), list):
        raise ValueError("missing turns")
    turns = []
    for t in obj["turns"]:
        if not isinstance(t, dict) or t.get("speaker") not in ("agent", "customer"):
            raise ValueError(f"bad turn {t!r:.80}")
        text = str(t.get("text", "")).strip()
        if len(text) < 2:
            continue
        turns.append({"speaker": t["speaker"], "text": text})
    if len(turns) < 6:
        raise ValueError(f"too few turns ({len(turns)})")
    if turns[0]["speaker"] != "agent":
        raise ValueError("first turn not agent")
    if not any(t["speaker"] == "customer" for t in turns):
        raise ValueError("no customer turn")
    return turns


def postprocess(turns: list[dict]) -> list[dict]:
    """Spell remaining digits as words (outside device names)."""
    out = []
    for t in turns:
        text = t["text"]
        if re.search(r"\d", ALLOWED_DIGIT_TOKENS.sub("", text)):
            text = spell_digits(text, keep=ALLOWED_DIGIT_TOKENS)
        out.append({"speaker": t["speaker"], "text": text})
    return out


def prompt_hash(prompt: str) -> str:
    return hashlib.sha1((SYSTEM + "\n" + prompt).encode()).hexdigest()[:16]


class Generator:
    def __init__(self, cache_dir: Path, concurrency: int | None = None, max_attempts: int = 4):
        self.dir = cache_dir / "llm"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.conc = concurrency or int(os.environ.get("SYNTH_LLM_CONCURRENCY", "48"))
        self.max_attempts = max_attempts
        self.first_error_logged = False
        self.stats = {"ok": 0, "failed": 0, "cached": 0, "completion_tokens": 0, "prompt_tokens": 0, "retries": 0}

    def path(self, cid: str) -> Path:
        return self.dir / f"{cid}.json"

    def cached(self, cid: str, prompt: str) -> list[dict] | None:
        f = self.path(cid)
        if f.exists():
            d = json.loads(f.read_text())
            if d.get("prompt_hash") == prompt_hash(prompt):
                return d["turns"]
        return None

    def _log_error(self, msg: str) -> None:
        if not self.first_error_logged:
            print(f"[llm] FIRST ERROR: {msg}", file=sys.stderr, flush=True)
            self.first_error_logged = True

    async def one(self, client: httpx.AsyncClient, sem: asyncio.Semaphore, cid: str, prompt: str) -> bool:
        if self.cached(cid, prompt) is not None:
            self.stats["cached"] += 1
            return True
        seed = int(hashlib.sha1(cid.encode()).hexdigest()[:8], 16)
        for attempt in range(self.max_attempts):
            body = {"model": llm_model(), "temperature": 0.8, "top_p": 0.95, "max_tokens": 3000,
                    "seed": seed + attempt, "response_format": {"type": "json_object"},
                    "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}]}
            async with sem:
                try:
                    r = await client.post(f"{llm_url()}/chat/completions", json=body)
                except httpx.HTTPError as e:
                    self._log_error(f"{cid}: {type(e).__name__}: {e}")
                    self.stats["retries"] += 1
                    await asyncio.sleep(2 + attempt * 3)
                    continue
            if r.status_code != 200:
                self._log_error(f"{cid}: HTTP {r.status_code}: {r.text[:1000]}")
                self.stats["retries"] += 1
                await asyncio.sleep(1 + attempt * 2)
                continue
            data = r.json()
            usage = data.get("usage") or {}
            self.stats["completion_tokens"] += usage.get("completion_tokens", 0)
            self.stats["prompt_tokens"] += usage.get("prompt_tokens", 0)
            ch = data["choices"][0]
            try:
                if ch.get("finish_reason") != "stop":
                    raise ValueError(f"finish_reason={ch.get('finish_reason')}")
                turns = postprocess(validate(json.loads(ch["message"]["content"])))
            except (ValueError, json.JSONDecodeError, KeyError, TypeError) as e:
                self._log_error(f"{cid}: invalid output: {e}: {str(ch.get('message', {}).get('content'))[:300]}")
                self.stats["retries"] += 1
                continue
            tmp = self.path(cid).with_suffix(".part")
            tmp.write_text(json.dumps({"prompt_hash": prompt_hash(prompt), "turns": turns, "usage": usage,
                                       "attempts": attempt + 1}, ensure_ascii=False))
            tmp.rename(self.path(cid))
            self.stats["ok"] += 1
            return True
        self.stats["failed"] += 1
        print(f"[llm] {cid} FAILED after {self.max_attempts} attempts", file=sys.stderr, flush=True)
        return False

    async def run(self, jobs: list[tuple[str, str]], progress_every: int = 50) -> dict:
        sem = asyncio.Semaphore(self.conc)
        t0 = time.time()
        done = 0
        limits = httpx.Limits(max_connections=self.conc + 4, max_keepalive_connections=self.conc + 4)
        async with httpx.AsyncClient(timeout=httpx.Timeout(600, connect=15), limits=limits) as client:
            async def wrapped(cid: str, prompt: str):
                nonlocal done
                await self.one(client, sem, cid, prompt)
                done += 1
                if done % progress_every == 0 or done == len(jobs):
                    el = time.time() - t0
                    print(f"[llm] {done}/{len(jobs)} ok={self.stats['ok']} cached={self.stats['cached']} "
                          f"failed={self.stats['failed']} retries={self.stats['retries']} "
                          f"{self.stats['completion_tokens'] / max(el, 1e-6):.0f} gen tok/s", file=sys.stderr, flush=True)
            await asyncio.gather(*(wrapped(c, p) for c, p in jobs))
        wall = time.time() - t0
        st = dict(self.stats, wall_s=round(wall, 1), concurrency=self.conc, model=llm_model())
        if self.stats["ok"]:
            st["gen_tokens_per_s"] = round(self.stats["completion_tokens"] / wall, 1)
            st["calls_per_h"] = round(self.stats["ok"] / wall * 3600)
            (self.dir / "_throughput.json").write_text(json.dumps(st, indent=1))
        return st

    def throughput(self) -> dict | None:
        f = self.dir / "_throughput.json"
        return json.loads(f.read_text()) if f.exists() else None


def ping() -> str | None:
    try:
        r = httpx.get(f"{llm_url()}/models", timeout=5)
        r.raise_for_status()
        return ",".join(m["id"] for m in r.json()["data"])
    except Exception:
        return None
