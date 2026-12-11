# callcenter-synth — syntetická datová sada pro Linku

Zdroj pravdy: `../Prompts/00-CALLCENTER_IMMERSE_PLAN.md` (§6). Výstup podle `contracts/dataset.md`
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
uv run synth build --seed 7 --out ../dataset   # celá sada
uv run synth check --dataset ../dataset        # validace (gate)
uv run pytest
```

## Endpointy
Chat LLM a TTS na L40S přes ssh tunel; adresy v `.env` (vzor `.env.example`). GPU okno jen přes `qctl` (profil B).
