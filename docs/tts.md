# TTS pro hero hovory – srovnání a návrh

Stav pá 11. 12. 2026 ráno. Rozhoduje Olin poslechem (plán §6.3, §15a).

## Vzorky k poslechu (`docs/tts-samples/`, audio je v gitignore)

| Soubor | Co to je |
|---|---|
| `piper-female.wav` | Piper `cs-kasandra-medium`, repliky Jany z H1, ~31 s, čisté 16 kHz |
| `piper-male.wav` | Piper `cs-jirka-medium`, repliky zákazníka z H1, ~31 s |
| `piper-female-telefon.wav`, `piper-male-telefon.wav` | totéž po telefonním zkreslení (300–3400 Hz, 8 kHz μ-law, šum −45 dB) – takhle to zní v demu |
| `pocket-female.wav` | Pocket TTS Czech, vývojový hlas `cs_f_nytrova`, ~27 s, 24 kHz |
| `pocket-male.wav` | Pocket TTS Czech, vývojový hlas `cs_m_zenisek`, ~29 s |

Celé hero hovory po zkreslení: `../dataset/day/audio/<id>.mp3` (id v `../dataset/scenario.yaml`, klíč `heroes`).

## Srovnání

| | Piper (kasandra / jirka) | Pocket TTS Czech |
|---|---|---|
| Kde běží | už běží na VM, CPU, kontejner `tts` | Mac (ověřeno), Linux x86 CPU neověřen; torch CPU, venv 1,3 GB, váhy 438 MB |
| Rychlost | ~15× rychleji než reálný čas | ~5× rychleji než reálný čas na M2 (RTF 0,17–0,20), na x86 odhad RTF 0,3–0,4 |
| Hlasy pro demo | 2 pevné hlasy (žena, muž) | klonuje z 15–30 s reference → hlasy kolegů se souhlasem; přibalené hlasy jsou skuteční poslanci → **jen vývoj** |
| Spolehlivost | stabilní | při syntéze celého odstavce občas vypustí větu (4 ze 7 běhů); po větách v pořádku |
| Výslovnost | „WX-300“ a zkratky špatně → pole `say` („vé iks tři sta“, „vé dé es el“) | podle ASR dobrá, „VDSL“ přečte správně |
| Tempo | žena rychlá (~2,8 slova/s), muž pomalý (~2,0 slova/s) | přirozenější, formální (parlamentní) intonace |
| Licence | kasandra CC BY 4.0; **jirka neověřená** | CC BY 4.0 + povinná atribuce ParCzech4Speech (ÚFAL MFF UK) |
| Úprava | žádná | normalizovat hlasitost (výstup kolem −37 dB) |

Atribuce pro Pocket TTS, kdyby se použil: „Hlas generován modelem Pocket TTS Czech
(vvolhejn/pocket-tts-czech, CC BY 4.0), postaveným na Kyutai Pocket TTS a trénovaným na korpusu
ParCzech4Speech (ÚFAL, Univerzita Karlova, CC BY 4.0).“

## Návrh

1. **Pro demo teď Piper.** Běží, je stabilní, hero H1–H5 jsou hotové. Pipeline je připravená
   na výměnu enginu (`synth.audio`, keš po replikách).
2. **Pocket TTS jen s referenčními hlasy kolegů (D5).** Pokud do pá 12:00 přijdou nahrávky,
   vyrobím H1 a H2 s klonovanými hlasy (po větách, normalizace) na Macu a Olin vybere.
   S parlamentními hlasy do dema nejde.
3. **Riziko licence `jirka`.** Do ověření licence je bezpečnější mužský hlas z Pocket TTS
   s hlasem kolegy, nebo namluvení lidmi (plán §6.3).
4. Když nic z toho Olin neschválí do pá 16:00 → hero hovory namluví lidé (podle `docs/hero-H*.md`).
