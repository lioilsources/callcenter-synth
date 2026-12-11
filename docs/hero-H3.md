# H3 – Reklamace roamingu, rozzlobený zákazník

Čas scénáře 14:20:00 · délka 2:19 (Piper) · operátor **Kateřina Vaňková** · zákazník **Karel Bezděk** (Praha)

Výsledek: `callback`, vyřešeno: ano · nálada -2 → 0

Zdroj pravdy je `scenario/hero/H3.yaml`; tento soubor se generuje (`uv run synth docs`).

## Hovor

1. **Kateřina V.:** Jiskra Mobil, dobrý den, u telefonu Kateřina Vaňková. Jak vám můžu pomoct?
2. **Zákazník:** Dobrý den. Volám kvůli faktuře. Přišlo mi vyúčtování na dva tisíce čtyři sta osmdesát korun, normálně platím pět set. To je nějaký nesmysl.
3. **Kateřina V.:** Rozumím, taková částka člověka vyděsí. Než otevřu vyúčtování, musím vás ověřit. Řekněte mi prosím celé jméno a datum narození.
4. **Zákazník:** Karel Bezděk, dvacátého druhého listopadu devatenáct set sedmdesát jedna.
5. **Kateřina V.:** Děkuji, pane Bezděku. Vidím tu roamingová data z Turecka, celkem tisíc devět set osmdesát korun.
6. **Zákazník:** Ale já jsem si před odletem kupoval balíček na Turecko! Přesně kvůli tomuhle. Člověk si zaplatí balíček a stejně ho oberete. To je fakt skandál.
7. **Kateřina V.:** Chápu, že vás to rozčílilo, podívám se na to pořádně. Balíček Svět jeden giga máte koupený osmého listopadu ve dvaadvacet hodin. Data na faktuře ale vznikla už odpoledne téhož dne.
8. **Zákazník:** Odpoledne? To jsme přistáli v Antalyi a já jen zapnul telefon. Nic jsem nestahoval.
9. **Kateřina V.:** Telefon po zapnutí často sám stahuje aktualizace a zálohuje fotky. Balíček se ale aktivoval až večer, takže ta data se účtovala podle ceníku.
10. **Zákazník:** No to mi nikdo neřekl. Tak to já platit nebudu. Jestli to nevyřešíte, odcházím jinam.
11. **Kateřina V.:** Rozumím. Založím reklamaci těch roamingových dat. Jsou tam okolnosti, které musí posoudit reklamační oddělení, a to se vám ozve.
12. **Zákazník:** A kdy? Za měsíc?
13. **Kateřina V.:** Do tří pracovních dnů vám zavolá kolega z reklamačního oddělení. Číslo reklamace vám přijde zprávou. Spornou částku mezitím platit nemusíte, uhraďte jen běžný paušál.
14. **Zákazník:** Hm. Dobře. Takže paušál zaplatím a ten roaming ne.
15. **Kateřina V.:** Přesně tak. Shrnu to. Reklamace roamingových dat z Turecka je založená, do tří pracovních dnů vám zavolá reklamační oddělení a do té doby platíte jen paušál. A příště doporučuji koupit balíček den před odletem.
16. **Zákazník:** Dobře. Tak jsem zvědavý. Ale děkuju, že jste mi to aspoň vysvětlila.
17. **Kateřina V.:** Rádo se stalo. Přeji vám hezký den, na shledanou.
18. **Zákazník:** Na shledanou.

## Otázky pro „Zeptej se hovoru“

- **Kolik zákazník obvykle platí a kolik mu přišlo na faktuře?** Obvykle pět set korun, teď dva tisíce čtyři sta osmdesát korun [s2].
- **Proč se roamingová data účtovala, i když měl zákazník balíček?** Balíček se aktivoval až večer, data vznikla už odpoledne po přistání [s7, s9].
- **Co operátorka zákazníkovi slíbila a do kdy?** Reklamaci a zpětné volání reklamačního oddělení do tří pracovních dnů [s11, s13].
- **Zmínil zákazník odchod ke konkurenci?** Ano, řekl, že pokud se to nevyřeší, odchází [s10].

## Očekávané QA

- greeting: ✔ (replika 1)
- identity_check: ✔ (replika 3)
- empathy: ✔ (replika 7)
- clear_steps: ✔ (replika 13)
- recap: ✔ (replika 15)
- closing: ✔ (replika 17)

## Kroky řešení (ground truth)

1. Ověřte totožnost a najděte roamingové položky ve vyúčtování.
1. Porovnejte čas aktivace balíčku s časem vzniku dat.
1. Založte reklamaci roamingových dat.
1. Domluvte zpětné volání reklamačního oddělení do tří pracovních dnů.
1. Sdělte, že spornou částku do vyřízení platit nemusí.
