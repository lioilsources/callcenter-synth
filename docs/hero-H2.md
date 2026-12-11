# H2 – Nápověda od kolegyně, vyřešeno za minutu

Čas scénáře 14:09:30 · délka 1:16 (Piper) · operátor **Petr Šimek** · zákazník **Hana Hrušková** (Zlín)

Výsledek: `fixed_on_call`, vyřešeno: ano · nálada -1 → 2

Zdroj pravdy je `scenario/hero/H2.yaml`; tento soubor se generuje (`uv run synth docs`).

## Hovor

1. **Petr Š.:** Jiskra Mobil, dobrý den, tady Petr Šimek. Co pro vás můžu udělat?
2. **Zákaznice:** Dobrý den, tady Hrušková. Mám problém s internetem doma.
3. **Petr Š.:** Dobře, paní Hrušková. Co přesně se děje?
4. **Zákaznice:** Od oběda mi nejde internet a nejde ani televize. Na modemu, je to ten WX-300, bliká oranžově kontrolka Internet. Restart jsem už zkoušela a nepomohl.
   <br>_TTS čte:_ Od oběda mi nejde internet a nejde ani televize. Na modemu, je to ten vé iks tři sta, bliká oranžově kontrolka Internet. Restart jsem už zkoušela a nepomohl.
5. **Petr Š.:** To mě mrzí, hned se na to podíváme. Nejdřív vás prosím ověřím, řekněte mi datum narození.
6. **Zákaznice:** Třetího března devatenáct set osmdesát čtyři.
7. **Petr Š.:** Děkuji. Ve Vzdálené správě vidím typ připojení Automaticky. Vracím ho na VDSL, ukládám a modem na dálku restartuji.
   <br>_TTS čte:_ Děkuji. Ve Vzdálené správě vidím typ připojení Automaticky. Vracím ho na vé dé es el, ukládám a modem na dálku restartuji.
8. **Zákaznice:** Aha. A mám něco dělat já?
9. **Petr Š.:** Nemusíte nic. Jen sledujte kontrolku Internet, za chvíli by měla svítit zeleně.
10. **Zákaznice:** Kontrolky zhasly. A teď, ano, svítí zeleně. A televize už taky jde.
11. **Petr Š.:** Výborně. Typ připojení přepnula dnešní aktualizace firmwaru. Můžu ještě s něčím pomoct?
12. **Zákaznice:** Ne, to je všechno. Děkuju, to bylo rychlé.
13. **Petr Š.:** Není zač. Hezký den, na shledanou.

## Otázky pro „Zeptej se hovoru“

- **Od kdy zákaznici nefunguje internet?** Od oběda [s4].
- **Jak svítila kontrolka na modemu?** Kontrolka Internet blikala oranžově [s4].
- **Co operátor ve Vzdálené správě změnil?** Přepnul typ připojení z Automaticky zpět na VDSL, uložil a modem na dálku restartoval [s7].
- **Jak operátor ověřil totožnost zákaznice?** Datem narození, ještě než začal s opravou [s5, s6].

## Očekávané QA

- greeting: ✔ (replika 1)
- identity_check: ✔ (replika 5)
- empathy: ✔ (replika 5)
- clear_steps: ✔ (replika 9)
- recap: ✔ (replika 11)
- closing: ✔ (replika 13)

## Kroky řešení (ground truth)

1. Ve Vzdálené správě zkontrolujte typ připojení modemu WX-300.
1. Je-li nastaveno Automaticky, přepněte typ připojení na VDSL a uložte.
1. Restartujte modem na dálku.
1. Ověřte, že kontrolka Internet svítí zeleně a jde internet i televize.
