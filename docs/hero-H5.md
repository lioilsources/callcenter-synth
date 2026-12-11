# H5 – Modem offline, eskalace na techniky

Čas scénáře 14:15:00 · délka 1:27 (Piper) · operátor **Veronika Holubová** · zákazník **Milan Šafránek** (Olomouc)

Výsledek: `escalated`, vyřešeno: ne · nálada -1 → -1

Zdroj pravdy je `scenario/hero/H5.yaml`; tento soubor se generuje (`uv run synth docs`).

## Hovor

1. **Veronika H.:** Jiskra Mobil, dobrý den, Veronika Holubová. Co pro vás můžu udělat?
2. **Zákazník:** Dobrý den. Nejde mi internet ani televize. Na modemu WX-300 bliká oranžově kontrolka Internet. Restartoval jsem ho třikrát.
   <br>_TTS čte:_ Dobrý den. Nejde mi internet ani televize. Na modemu vé iks tři sta bliká oranžově kontrolka Internet. Restartoval jsem ho třikrát.
3. **Veronika H.:** To mě mrzí. Nejdřív vás ověřím, řekněte mi prosím datum narození.
4. **Zákazník:** Třicátého ledna devatenáct set šedesát šest.
5. **Veronika H.:** Děkuji, pane Šafránku. Tohle dnes řešíme častěji, zkusím změnit nastavení ve Vzdálené správě. Hm. Váš modem se ve Vzdálené správě vůbec nehlásí.
6. **Zákazník:** A co to znamená?
7. **Veronika H.:** Bez spojení s modemem nastavení na dálku nezměním. Zkuste ho prosím vypnout, deset vteřin počkat a zase zapnout. Já to tu sleduji.
8. **Zákazník:** Tak. Zase bliká oranžově.
9. **Veronika H.:** Pořád se nepřipojil. Bohužel to dnes po telefonu nevyřeším. Předám to technické podpoře a technik vám zavolá zítra dopoledne.
10. **Zákazník:** Zítra? Takže budu celý den bez internetu? To je teda služba.
11. **Veronika H.:** Rozumím, že je to nepříjemné. Za dny bez připojení vám poznačím kompenzaci na příští fakturu.
12. **Zákazník:** No dobře. A co mám dělat do té doby?
13. **Veronika H.:** Nechte modem zapnutý. Kdyby se kontrolka mezitím rozsvítila zeleně, zavolejte nám a eskalaci zrušíme. Shrnu to. Případ je předaný technické podpoře a technik vám zavolá zítra dopoledne.
14. **Zákazník:** Tak jo. Na shledanou.
15. **Veronika H.:** Na shledanou, hezký den.

## Otázky pro „Zeptej se hovoru“

- **Proč operátorka nemohla změnit nastavení modemu na dálku?** Modem se ve Vzdálené správě nehlásil, byl úplně offline [s5, s7].
- **Kolikrát zákazník modem restartoval, než zavolal?** Třikrát [s2].
- **Co se s případem stane dál?** Je předaný technické podpoře, technik zavolá zítra dopoledne [s9, s13].
- **Co má zákazník udělat, když se kontrolka mezitím rozsvítí zeleně?** Zavolat na linku, eskalace se zruší [s13].

## Očekávané QA

- greeting: ✔ (replika 1)
- identity_check: ✔ (replika 3)
- empathy: ✔ (replika 11)
- clear_steps: ✔ (replika 7)
- recap: ✔ (replika 13)
- closing: ✔ (replika 15)

## Kroky řešení (ground truth)

1. Ověřte totožnost zákazníka.
1. Pokuste se změnit typ připojení ve Vzdálené správě.
1. Modem je offline, nechte zákazníka modem restartovat.
1. Eskalujte případ technické podpoře, technik zavolá další den dopoledne.
