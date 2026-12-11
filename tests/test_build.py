from synth.build import build
from synth.check import check


def test_build_without_llm_passes_partial_check(tmp_path):
    out = tmp_path / "ds"
    build(out, seed=7, seed_n=600, use_llm=False, use_tts=False)
    rep = check(out, partial=True)
    assert rep.errors == []
