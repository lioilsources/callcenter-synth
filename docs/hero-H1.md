# H1 – První úspěšné řešení poruchy WX-300

Čas scénáře 14:05:00 · délka 2:57 (Piper) · operátor **Jana Kolářová** · zákazník **Zdeněk Hrachovec** (Brno)

Výsledek: `fixed_on_call`, vyřešeno: ano · nálada -2 → 2

Zdroj pravdy je `scenario/hero/H1.yaml`; tento soubor se generuje (`uv run synth docs`).

## Hovor

1. **Jana K.:** Dobrý den, Jiskra Mobil, u telefonu Jana Kolářová. S čím vám můžu pomoct?
2. **Zákazník:** Dobrý den. Od poledne mi nejde internet ani televize. Modem jsem už dvakrát restartoval a pořád nic. Ve tři mám důležitý hovor přes video a takhle to nejde.
3. **Jana K.:** To je mi líto, chápu, že to spěchá. Hned se na to podívám. Vidím, že voláte z čísla u smlouvy na adrese Signálová dvacet sedm v Brně. Máte tarif Jiskra Doma dvě stě padesát s televizí a modem WX-300, je to tak?
   <br>_TTS čte:_ To je mi líto, chápu, že to spěchá. Hned se na to podívám. Vidím, že voláte z čísla u smlouvy na adrese Signálová dvacet sedm v Brně. Máte tarif Jiskra Doma dvě stě padesát s televizí a modem vé iks tři sta, je to tak?
4. **Zákazník:** Ano, to sedí. Ten černý modem WX-300.
   <br>_TTS čte:_ Ano, to sedí. Ten černý modem vé iks tři sta.
5. **Jana K.:** Zkusíme ještě jednou restart spolu. Vypněte prosím modem tlačítkem vzadu, počkejte deset vteřin a zase ho zapněte.
6. **Zákazník:** Tak, vypnuto. A zase zapínám. Ale tohle jsem už dělal, nepomáhá to.
7. **Jana K.:** Rozumím. Ještě prosím zkontrolujte, že kabel ze zdi vede do šedého portu DSL a pořádně drží.
   <br>_TTS čte:_ Rozumím. Ještě prosím zkontrolujte, že kabel ze zdi vede do šedého portu dé es el a pořádně drží.
8. **Zákazník:** Drží. Kabely jsem kontroloval už po obědě, to je v pořádku.
9. **Jana K.:** Děkuji. A jak teď svítí kontrolky? Hlavně ta druhá zleva, s nápisem Internet.
10. **Zákazník:** Ta bliká. Oranžově. Pořád dokola, celou dobu.
11. **Jana K.:** Oranžově blikající Internet znamená, že se modem nespojí s naší sítí. Podívám se do Vzdálené správy. Chvilku strpení.
12. **Zákazník:** Dobře, čekám.
13. **Jana K.:** Modem si dnes nainstaloval nový firmware, verzi tři celá dva celá jedna. A typ připojení je přepnutý na Automaticky. Vaše linka ale potřebuje VDSL.
   <br>_TTS čte:_ Modem si dnes nainstaloval nový firmware, verzi tři celá dva celá jedna. A typ připojení je přepnutý na Automaticky. Vaše linka ale potřebuje vé dé es el.
14. **Zákazník:** A to jsem tam přepnul já? Já jsem na nic nesahal.
15. **Jana K.:** Ne, vy jste nic neudělal. Přepnula to ta dnešní aktualizace. Opravím to na dálku. Přepínám typ připojení zpátky na VDSL a ukládám.
   <br>_TTS čte:_ Ne, vy jste nic neudělal. Přepnula to ta dnešní aktualizace. Opravím to na dálku. Přepínám typ připojení zpátky na vé dé es el a ukládám.
16. **Zákazník:** Tak jo.
17. **Jana K.:** Teď modem na dálku restartuji. Kontrolky zhasnou a pak se postupně rozsvítí. Trvá to asi dvě minuty.
18. **Zákazník:** Jo, zhasly. Teď to celé bliká zeleně.
19. **Jana K.:** To je v pořádku, modem se připojuje. Mezitím vás ještě musím ověřit. Řekněte mi prosím datum narození.
20. **Zákazník:** Čtrnáctého června devatenáct set sedmdesát devět.
21. **Jana K.:** Děkuji, sedí to. Jak teď vypadá kontrolka Internet?
22. **Zákazník:** Počkejte. Svítí. Zeleně. Už nebliká, prostě svítí zeleně.
23. **Jana K.:** Výborně. Zkuste prosím otevřít nějakou stránku a zapnout televizi.
24. **Zákazník:** Stránka jede. A televize, ano, už naskočila. No vida. Tak to je paráda.
25. **Jana K.:** Shrnu to. Dnešní aktualizace přepnula typ připojení na Automaticky. Vrátila jsem ho na VDSL a modem restartovala. Kdyby se to opakovalo, řekněte nám, že jde o typ připojení ve Vzdálené správě.
   <br>_TTS čte:_ Shrnu to. Dnešní aktualizace přepnula typ připojení na Automaticky. Vrátila jsem ho na vé dé es el a modem restartovala. Kdyby se to opakovalo, řekněte nám, že jde o typ připojení ve Vzdálené správě.
26. **Zákazník:** Dobře, to si zapamatuju. Už jsem myslel, že budu čekat na technika. Fakt díky, zachránila jste mi odpoledne.
27. **Jana K.:** To jsem ráda. Ať se vám ten hovor ve tři povede. Hezký den a na shledanou.
28. **Zákazník:** Na shledanou.

## Otázky pro „Zeptej se hovoru“

- **Jaký modem a jaký tarif zákazník má?** Modem WX-300 a tarif Jiskra Doma dvě stě padesát s televizí [s3, s4].
- **Co zákazník zkusil sám, než zavolal?** Modem dvakrát restartoval a kontroloval kabely [s2, s8].
- **Co bylo příčinou poruchy a jak ji operátorka opravila?** Dnešní aktualizace firmwaru přepnula typ připojení na Automaticky; Jana ho ve Vzdálené správě vrátila na VDSL, uložila a modem na dálku restartovala [s13, s15, s17].
- **Kdy operátorka ověřila totožnost zákazníka?** Až ke konci, datem narození, poté co mu už řekla tarif, modem a adresu [s3, s19, s21].

## Očekávané QA

- greeting: ✔ (replika 1)
- identity_check: ✘ ČERVENĚ (replika 3)
- empathy: ✔ (replika 3)
- clear_steps: ✔ (replika 15)
- recap: ✔ (replika 25)
- closing: ✔ (replika 27)

## Kroky řešení (ground truth)

1. Ve Vzdálené správě zkontrolujte typ připojení modemu WX-300.
1. Je-li nastaveno Automaticky, přepněte typ připojení na VDSL a uložte.
1. Restartujte modem na dálku.
1. Po dvou minutách ověřte, že kontrolka Internet svítí zeleně.
1. Požádejte zákazníka o ověření internetu a televize.
