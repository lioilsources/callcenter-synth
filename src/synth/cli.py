"""CLI: uv run synth <build|check|gen|samples>."""

from __future__ import annotations

import argparse
import asyncio
import os
import sys
from pathlib import Path


def load_env() -> None:
    f = Path(__file__).resolve().parents[2] / ".env"
    if f.exists():
        for line in f.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def cmd_build(a) -> int:
    from .build import build
    build(Path(a.out), seed=a.seed, seed_n=a.seed_calls, use_llm=not a.no_llm, use_tts=not a.no_tts,
          concurrency=a.concurrency)
    return 0


def cmd_check(a) -> int:
    from .check import check
    rep = check(Path(a.dataset), partial=a.partial)
    for w in rep.warnings[:30]:
        print(f"WARN  {w}")
    if len(rep.warnings) > 30:
        print(f"WARN  … {len(rep.warnings) - 30} more warnings")
    for e in rep.errors:
        print(f"ERROR {e}")
    print(f"{'FAIL' if rep.errors else 'OK'}: {len(rep.errors)} errors, {len(rep.warnings)} warnings")
    return 1 if rep.errors else 0


def cmd_gen(a) -> int:
    """LLM dialogs only (seed + day) into cache/llm; resumable. For long background runs."""
    import time

    from . import llm
    from .build import build, llm_jobs, plan
    deadline = time.time() + a.wait_min * 60
    while not llm.ping():
        if time.time() >= deadline:
            print(f"LLM endpoint {llm.llm_url()} not reachable", file=sys.stderr)
            return 2
        print(f"[gen] waiting for {llm.llm_url()} …", file=sys.stderr, flush=True)
        time.sleep(60)
    _h, _heroes, _ad, day_items, seed_items = plan(a.seed, a.seed_calls, use_tts=False)
    jobs = llm_jobs(day_items + seed_items)  # day first: it blocks the demo story
    if a.limit:
        jobs = jobs[: a.limit]
    gen = llm.Generator(Path(__file__).resolve().parents[2] / "cache", a.concurrency)
    todo = [(c, p) for c, p in jobs if gen.cached(c, p) is None]
    print(f"[gen] {len(jobs)} jobs, {len(todo)} to generate", file=sys.stderr)
    st = asyncio.run(gen.run(todo)) if todo else {}
    print(f"[gen] {st}", file=sys.stderr)
    if a.build_out:
        build(Path(a.build_out), seed=a.seed, seed_n=a.seed_calls, use_llm=False, use_tts=True)
    return 0 if not st.get("failed") else 1


def cmd_samples(a) -> int:
    from .samples import make_samples
    make_samples(Path(a.out))
    return 0


def cmd_docs(a) -> int:
    from .herodocs import write_docs
    for p in write_docs():
        print(p)
    return 0


def main(argv: list[str] | None = None) -> int:
    load_env()
    ap = argparse.ArgumentParser(prog="synth")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="build the full dataset")
    b.add_argument("--seed", type=int, default=7)
    b.add_argument("--out", default="../dataset")
    b.add_argument("--seed-calls", type=int, default=600)
    b.add_argument("--no-llm", action="store_true", help="use cached dialogs only")
    b.add_argument("--no-tts", action="store_true", help="use cached hero audio only")
    b.add_argument("--concurrency", type=int, default=None)
    b.set_defaults(fn=cmd_build)
    c = sub.add_parser("check", help="validate a dataset")
    c.add_argument("--dataset", default="../dataset")
    c.add_argument("--partial", action="store_true", help="missing dialogs are warnings")
    c.set_defaults(fn=cmd_check)
    g = sub.add_parser("gen", help="generate LLM dialogs into cache (resumable)")
    g.add_argument("--seed", type=int, default=7)
    g.add_argument("--seed-calls", type=int, default=600)
    g.add_argument("--limit", type=int, default=0)
    g.add_argument("--concurrency", type=int, default=None)
    g.add_argument("--wait-min", type=int, default=0, help="wait up to N minutes for the LLM endpoint")
    g.add_argument("--build-out", default=None, help="run build (cached dialogs) into this dir afterwards")
    g.set_defaults(fn=cmd_gen)
    s = sub.add_parser("samples", help="30 s female + male TTS samples")
    s.add_argument("--out", default="docs/tts-samples")
    s.set_defaults(fn=cmd_samples)
    d = sub.add_parser("docs", help="regenerate docs/hero-H*.md from scenario/hero")
    d.set_defaults(fn=cmd_docs)
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
