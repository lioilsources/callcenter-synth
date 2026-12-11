# callcenter-synth — syntetická datová sada pro Linku

Zdroj pravdy: plán Immerse (mimo repo), §6. Výstup podle `contracts/dataset.md`
(kopie z `../linka/contracts/dataset.md`; měnit jen se souhlasem Directora a v obou repech naráz).
Odchylka od lang.md: žádná. Texty dat česky, kód anglicky.

## Pravidla
- Jen syntetika. Fiktivní operátor Jiskra Mobil, žádné logo ani barvy T-Mobilu.
- Telefonní čísla jen z neúčastnického rozsahu (`+420 199 0xx xxx`), zákaznická čísla 8 číslic, jména z generovaného seznamu.
- Hero skripty (`scenario/hero/H*.yaml`) píše Opus ručně, čísla slovy. Schvaluje Olin.
- Hlasy z Pocket TTS (parlamentní řečníci) jen pro vývoj, ne v demu. OmniVoice nepoužívat (CC-BY-NC).
- Žádné shell skripty: vše přes `uv run synth <podpříkaz>`.
- LLM a TTS kroky se kešují po položkách v `cache/` (gitignore), takže `build` jde přerušit a navázat.

## Příkazy
```
uv run synth build --seed 7 --out ../dataset   # celá sada (--no-llm/--no-tts = jen keš)
uv run synth check --dataset ../dataset        # validace (gate); --partial = chybějící dialogy jen varují
uv run synth gen --wait-min 600 --build-out ../dataset   # LLM dialogy do cache/llm (navazuje), pak build
uv run synth samples                           # 30 s vzorky TTS do docs/tts-samples/
uv run synth docs                              # docs/hero-H*.md ze scenario/hero/*.yaml
uv run pytest
```
Dlouhé běhy (`gen`) přes `nohup` + `disown`, log a PID do `run/` (gitignore).

## Struktura
- `src/synth/world.py` svět (taxonomie, operátoři, fiktivní zákazníci), `issues.py` ground truth kroků.
- `history.py` 30 dní metadat, `day.py` den D + incidenty A/B a omezení příběhu, `kbase.py` KB, seed, eval, scénář.
- `llm.py` dialogy (json_object + validace + retry, keš podle hashe promptu), `audio.py` TTS → stereo → telefon.
- Ruční obsah: `kb/KB-NN.md`, `scenario/hero/H*.yaml`. Rozhodnutí o TTS: `docs/tts.md`.
- Historie: všední den ~1 650 hovorů (ne 1 900), aby tok dne 13:30–15:30 seděl na ~130/h (plán §6.4).

## Endpointy
Chat LLM a TTS na GPU stroji přes lokální ssh tunel; adresy v `.env` (vzor `.env.example`), výchozí `127.0.0.1`. GPU okno řídí Director.
Repo je veřejné: žádné IP kromě 127.0.0.1, domovské/svazkové cesty, ssh aliasy, klíče, e-maily ani jména skutečných operátorů. Výstup sady je argument CLI.
