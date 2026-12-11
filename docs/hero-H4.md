# H4 – Dvojí stržení inkasa, první řešení

Čas scénáře 14:32:00 · délka 1:56 (Piper) · operátor **Radek Zeman** · zákazník **Michaela Kopřivová** (Pardubice)

Výsledek: `fixed_on_call`, vyřešeno: ano · nálada -1 → 1

Zdroj pravdy je `scenario/hero/H4.yaml`; tento soubor se generuje (`uv run synth docs`).

## Hovor

1. **Radek Z.:** Dobrý den, Jiskra Mobil, Radek Zeman. Co pro vás můžu udělat?
2. **Zákaznice:** Dobrý den. Dneska ráno mi z účtu odešly dvě stejné platby za vaši fakturu. Dvakrát tisíc dvě stě devadesát korun. Inkaso mám nastavené už roky, ale tohle se mi ještě nestalo.
3. **Radek Z.:** To je nepříjemné, hned to prověřím. Nejdřív vás ověřím. Řekněte mi prosím zákaznické číslo a datum narození.
4. **Zákaznice:** Zákaznické číslo osm tři jedna jedna šest sedm dva nula. Narozená devátého srpna devatenáct set devadesát.
5. **Radek Z.:** Děkuji, paní Kopřivová. Vidím fakturu za listopad na tisíc dvě stě devadesát korun. A opravdu, inkaso k ní přišlo dvakrát, obě platby dnes v šest ráno.
6. **Zákaznice:** No vidíte. A teď mi ty peníze na účtu chybí. Kdy mi to vrátíte?
7. **Radek Z.:** Zakládám žádost o vrácení přeplatku. Peníze vám vrátíme na stejný účet, ze kterého inkaso odešlo, do pěti pracovních dnů.
8. **Zákaznice:** Do pěti dnů. A nestrhne se to příští měsíc zase dvakrát?
9. **Radek Z.:** Nemělo by. Podívám se ještě na inkaso na prosinec. Ano, je nastavená jen jedna platba.
10. **Zákaznice:** Dobře. A dostanu nějaké potvrzení? Ať to mám černé na bílém.
11. **Radek Z.:** Ano, potvrzení s číslem žádosti vám přijde v SMS během pár minut.
   <br>_TTS čte:_ Ano, potvrzení s číslem žádosti vám přijde v esemesce během pár minut.
12. **Zákaznice:** Už to přišlo. Žádost o vrácení přeplatku, ano, mám to tady.
13. **Radek Z.:** Výborně. Shrnu to. Listopadové inkaso se strhlo dvakrát, druhou platbu vám vrátíme do pěti pracovních dnů na váš účet a potvrzení máte v SMS. Můžu ještě s něčím pomoct?
   <br>_TTS čte:_ Výborně. Shrnu to. Listopadové inkaso se strhlo dvakrát, druhou platbu vám vrátíme do pěti pracovních dnů na váš účet a potvrzení máte v esemesce. Můžu ještě s něčím pomoct?
14. **Zákaznice:** Ne, to je všechno. Děkuju, bylo to rychlejší, než jsem čekala.
15. **Radek Z.:** Rádo se stalo. Hezký den, na shledanou.

## Otázky pro „Zeptej se hovoru“

- **Kolik zákaznice zaplatila navíc?** Tisíc dvě stě devadesát korun, inkaso za fakturu odešlo dvakrát [s2, s5].
- **Jak operátor zákaznici ověřil?** Zákaznickým číslem a datem narození [s3, s4].
- **Do kdy a kam dostane zákaznice peníze zpět?** Do pěti pracovních dnů na účet, ze kterého inkaso odešlo [s7].
- **Jak se zákaznice dozví, že žádost byla založena?** Přijde jí potvrzení v SMS s číslem žádosti [s11, s12].

## Očekávané QA

- greeting: ✔ (replika 1)
- identity_check: ✔ (replika 3)
- empathy: ✔ (replika 3)
- clear_steps: ✔ (replika 7)
- recap: ✔ (replika 13)
- closing: ✔ (replika 15)

## Kroky řešení (ground truth)

1. Ověřte v historii plateb, že inkaso k faktuře proběhlo dvakrát.
1. Založte žádost o vrácení přeplatku na účet, ze kterého inkaso odešlo.
1. Zkontrolujte, že inkaso na další měsíc je nastavené jen jednou.
1. Ověřte, že zákazníkovi přišlo potvrzení žádosti v SMS.
1. Sdělte, že peníze přijdou do pěti pracovních dnů.
