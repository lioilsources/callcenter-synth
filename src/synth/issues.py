"""Ground truth per issue: signature, resolution steps, typical resolution types.

`res` = weights for resolution_type when the call is resolved-ish; unresolved share is handled by the caller.
"""

from __future__ import annotations

ISSUES: dict[str, dict] = {
    "vyuctovani/vysoka_castka": {
        "sig": "vysoké vyúčtování, neznámé položky na faktuře",
        "steps": ["Ověřte totožnost a otevřete detail vyúčtování.",
                  "Porovnejte částku s průměrem posledních tří měsíců.",
                  "Vysvětlete zákazníkovi neobvyklé položky.",
                  "Nabídněte nastavení limitu útraty."],
        "res": {"info_only": 0.6, "fixed_on_call": 0.2, "callback": 0.2}},
    "vyuctovani/premiove_sms": {
        "sig": "platby za prémiové SMS a služby třetích stran na faktuře",
        "steps": ["Najděte ve vyúčtování platby třetím stranám.",
                  "Zablokujte platby třetím stranám na čísle zákazníka.",
                  "Předejte kontakt na poskytovatele služby.",
                  "Je-li služba sjednaná bez souhlasu, založte reklamaci."],
        "res": {"fixed_on_call": 0.7, "callback": 0.3}},
    "vyuctovani/platba_nedorazila": {
        "sig": "zaplacená faktura vedená jako neuhrazená, nespárovaná platba",
        "steps": ["Zjistěte datum, částku a variabilní symbol platby.",
                  "Dohledejte nespárovanou platbu podle částky a data.",
                  "Spárujte platbu s fakturou.",
                  "Potvrďte zákazníkovi, že faktura je uhrazená."],
        "res": {"fixed_on_call": 0.8, "callback": 0.2}},
    "vyuctovani/zmena_inkasa": {
        "sig": "nastavení nebo změna inkasa z bankovního účtu",
        "steps": ["Ověřte totožnost držitele smlouvy.",
                  "Zadejte nové číslo účtu pro inkaso.",
                  "Upozorněte zákazníka na povolení inkasa v bance.",
                  "Sdělte, od které faktury změna platí."],
        "res": {"fixed_on_call": 1.0}},
    "tarif/zmena_tarifu": {
        "sig": "změna tarifu podle skutečné spotřeby",
        "steps": ["Zjistěte spotřebu dat a volání za tři měsíce.",
                  "Doporučte vhodný tarif.",
                  "Vysvětlete, od kdy změna platí.",
                  "Proveďte změnu a pošlete potvrzení SMS."],
        "res": {"fixed_on_call": 0.85, "info_only": 0.15}},
    "tarif/data_navic": {
        "sig": "vyčerpaná data, dokoupení datového balíčku",
        "steps": ["Zjistěte zbývající objem dat.",
                  "Nabídněte jednorázový balíček nebo opakovaný doplněk.",
                  "Aktivujte balíček.",
                  "Doporučte zapnout upozornění na spotřebu dat."],
        "res": {"fixed_on_call": 1.0}},
    "tarif/rodinny": {
        "sig": "přidání dalšího čísla do rodinného tarifu",
        "steps": ["Ověřte totožnost držitele smlouvy.",
                  "Zjistěte, zda přidávané číslo je nové nebo přenášené.",
                  "Přidejte číslo do rodinného tarifu.",
                  "Sdělte novou výši měsíční platby."],
        "res": {"fixed_on_call": 0.8, "info_only": 0.2}},
    "roaming/data_nefunguji": {
        "sig": "mobilní data v zahraničí nefungují",
        "steps": ["Ověřte, že je na čísle aktivní roaming.",
                  "Požádejte zákazníka o zapnutí datového roamingu v telefonu.",
                  "Doporučte ruční výběr sítě partnera.",
                  "Nechte zákazníka restartovat telefon."],
        "res": {"fixed_on_call": 0.85, "callback": 0.15}},
    "roaming/poplatek": {
        "sig": "reklamace roamingového poplatku mimo EU",
        "steps": ["Najděte roamingové položky ve vyúčtování.",
                  "Porovnejte čas aktivace balíčku s časem vzniku dat.",
                  "Založte reklamaci roamingových dat.",
                  "Domluvte zpětné volání reklamačního oddělení."],
        "res": {"callback": 0.8, "info_only": 0.2}},
    "roaming/pred_cestou": {
        "sig": "nastavení roamingu a balíčku před cestou mimo EU",
        "steps": ["Zjistěte cílovou zemi a délku pobytu.",
                  "Ověřte, že je roaming na čísle aktivní.",
                  "Doporučte balíček pro danou zemi a aktivujte ho předem.",
                  "Upozorněte na zapnutí datového roamingu v telefonu."],
        "res": {"info_only": 0.6, "fixed_on_call": 0.4}},
    "sim_esim/aktivace_esim": {
        "sig": "aktivace eSIM v novém telefonu",
        "steps": ["Ověřte, že telefon podporuje eSIM.",
                  "Vygenerujte nový aktivační QR kód.",
                  "Pošlete QR kód na e-mail ze smlouvy.",
                  "Ověřte signál a odchozí hovor."],
        "res": {"fixed_on_call": 1.0}},
    "sim_esim/ztrata_sim": {
        "sig": "ztracený nebo ukradený telefon, blokace SIM",
        "steps": ["Ověřte totožnost kontrolními otázkami.",
                  "Okamžitě zablokujte SIM.",
                  "Nabídněte náhradní SIM nebo eSIM.",
                  "Doporučte nahlásit krádež telefonu policii."],
        "res": {"fixed_on_call": 1.0}},
    "sim_esim/puk": {
        "sig": "zablokovaná SIM po chybném PINu, žádost o PUK",
        "steps": ["Ověřte totožnost zákazníka.",
                  "Sdělte PUK kód.",
                  "Upozorněte, že desátý chybný PUK SIM trvale zablokuje.",
                  "Doporučte nastavit nový PIN."],
        "res": {"fixed_on_call": 1.0}},
    "prenos_cisla/k_nam": {
        "sig": "přenos čísla od jiného operátora",
        "steps": ["Požádejte o kód OKU od současného operátora.",
                  "Ověřte, že jméno na smlouvě odpovídá držiteli čísla.",
                  "Dohodněte datum přenosu.",
                  "Vysvětlete krátký výpadek v den přenosu."],
        "res": {"fixed_on_call": 0.6, "info_only": 0.4}},
    "prenos_cisla/od_nas": {
        "sig": "odchod s číslem k jinému operátorovi, kód OKU",
        "steps": ["Ověřte totožnost zákazníka.",
                  "Vygenerujte kód OKU a pošlete ho SMS.",
                  "Upozorněte na doplatek splátek nebo závazku.",
                  "Zapište důvod odchodu."],
        "res": {"fixed_on_call": 1.0}},
    "prenos_cisla/zpozdeni": {
        "sig": "přenos čísla se zpožďuje nebo byl zamítnut",
        "steps": ["Zkontrolujte stav objednávky přenosu.",
                  "Zjistěte důvod zamítnutí.",
                  "Opravte údaje nebo vyžádejte nový kód OKU.",
                  "Dohodněte nový termín přenosu."],
        "res": {"fixed_on_call": 0.5, "callback": 0.5}},
    "internet_porucha/restart": {
        "sig": "domácí internet nefunguje, výpadek spojení modemu",
        "steps": ["Ověřte, že v lokalitě neprobíhá odstávka.",
                  "Požádejte o restart modemu, deset vteřin vypnutý.",
                  "Zeptejte se na stav kontrolek.",
                  "Ověřte se zákazníkem, že internet znovu funguje."],
        "res": {"fixed_on_call": 1.0}},
    "internet_porucha/kabel": {
        "sig": "internet nefunguje, uvolněný kabel do portu DSL",
        "steps": ["Zeptejte se na stav kontrolky DSL.",
                  "Požádejte o kontrolu kabelu ze zdi do portu DSL.",
                  "Nechte kabel pevně zasunout nebo vyměnit.",
                  "Ověřte, že kontrolky svítí zeleně."],
        "res": {"fixed_on_call": 1.0}},
    "internet_porucha/pomaly": {
        "sig": "pomalý internet přes Wi-Fi, rušení signálu",
        "steps": ["Požádejte o test rychlosti přes kabel.",
                  "Doporučte přemístit modem výš a do středu bytu.",
                  "Přepněte Wi-Fi na pásmo pět gigahertzů nebo jiný kanál.",
                  "Ověřte rychlost znovu."],
        "res": {"fixed_on_call": 0.8, "callback": 0.2}},
    "internet_porucha/odstavka": {
        "sig": "internet nefunguje kvůli plánované odstávce v lokalitě",
        "steps": ["Ověřte v mapě odstávek adresu zákazníka.",
                  "Sdělte čas konce odstávky.",
                  "Nabídněte SMS po obnovení služby."],
        "res": {"info_only": 1.0}},
    "internet_porucha/technik": {
        "sig": "internet nefunguje, porucha na přípojce, nutný technik",
        "steps": ["Požádejte o restart modemu a kontrolu kabelů.",
                  "Ověřte parametry linky na dálku.",
                  "Objednejte výjezd technika.",
                  "Sdělte termín návštěvy."],
        "res": {"escalated": 1.0}},
    "sit_pokryti/slaby_signal": {
        "sig": "slabý mobilní signál uvnitř budovy",
        "steps": ["Ověřte mapu pokrytí na adrese.",
                  "Zjistěte, zda je signál slabý i venku.",
                  "Doporučte zapnout volání přes Wi-Fi.",
                  "Při slabém signálu venku založte podnět na měření."],
        "res": {"fixed_on_call": 0.6, "escalated": 0.4}},
    "sit_pokryti/volte": {
        "sig": "nefunguje VoLTE nebo volání přes Wi-Fi",
        "steps": ["Ověřte aktivaci VoLTE a volání přes Wi-Fi na účtu.",
                  "Proveďte zákazníka zapnutím obou funkcí v telefonu.",
                  "Nechte zákazníka restartovat telefon.",
                  "Ověřte zkušebním hovorem."],
        "res": {"fixed_on_call": 1.0}},
    "sit_pokryti/vypadek_bts": {
        "sig": "výpadek mobilního signálu v obci, porucha vysílače",
        "steps": ["Zkontrolujte mapu výpadků vysílačů.",
                  "Sdělte odhad obnovení služby.",
                  "Nabídněte SMS po opravě."],
        "res": {"info_only": 1.0}},
    "tv/nenaladeno": {
        "sig": "chybí TV kanály nebo program nejde naladit",
        "steps": ["Ověřte, že funguje domácí internet.",
                  "Požádejte o restart TV boxu vytažením ze zásuvky.",
                  "Spusťte aktualizaci seznamu kanálů.",
                  "Ověřte, že kanál je v tarifu zákazníka."],
        "res": {"fixed_on_call": 0.9, "info_only": 0.1}},
    "tv/pin": {
        "sig": "zapomenutý rodičovský PIN k TV",
        "steps": ["Ověřte totožnost držitele smlouvy.",
                  "Resetujte rodičovský PIN na výchozí hodnotu.",
                  "Vyzvěte zákazníka ke změně PINu."],
        "res": {"fixed_on_call": 1.0}},
    "tv/archiv": {
        "sig": "nefunguje archiv pořadů nebo aplikace TV",
        "steps": ["Ověřte, že stanice archiv nabízí.",
                  "Doporučte odhlásit a znovu přihlásit aplikaci TV.",
                  "Ověřte, že archiv funguje."],
        "res": {"fixed_on_call": 0.8, "info_only": 0.2}},
    "zarizeni_reklamace/reklamace_telefonu": {
        "sig": "vadný telefon v záruce, reklamace",
        "steps": ["Ověřte, že je zařízení v záruce.",
                  "Zjistěte popis vady.",
                  "Doporučte zálohu dat a vypnutí ochrany zařízení.",
                  "Založte reklamaci a sdělte její číslo."],
        "res": {"fixed_on_call": 0.5, "callback": 0.5}},
    "zarizeni_reklamace/splatky": {
        "sig": "dotaz na splátky zařízení a doplatek",
        "steps": ["Otevřete přehled splátek zařízení.",
                  "Sdělte počet zbývajících splátek a výši doplatku.",
                  "Na přání připravte předčasné doplacení."],
        "res": {"info_only": 0.7, "fixed_on_call": 0.3}},
    "zarizeni_reklamace/stav_reklamace": {
        "sig": "dotaz na stav probíhající reklamace telefonu",
        "steps": ["Dohledejte reklamaci podle čísla.",
                  "Sdělte aktuální stav a očekávaný termín.",
                  "Při překročené lhůtě urgujte servis."],
        "res": {"info_only": 0.7, "callback": 0.3}},
    "smlouva_vypoved/vypoved": {
        "sig": "výpověď smlouvy",
        "steps": ["Ověřte totožnost držitele smlouvy.",
                  "Zjistěte důvod výpovědi.",
                  "Sdělte výpovědní lhůtu a doplatky.",
                  "Zaevidujte výpověď a pošlete potvrzení."],
        "res": {"fixed_on_call": 1.0}},
    "smlouva_vypoved/udrzeni": {
        "sig": "zákazník chce odejít kvůli ceně, nabídka na udržení",
        "steps": ["Zjistěte skutečný důvod odchodu.",
                  "Nabídněte jednu odpovídající retenční nabídku.",
                  "Při souhlasu změňte tarif a pošlete potvrzení."],
        "res": {"fixed_on_call": 0.7, "info_only": 0.3}},
    "smlouva_vypoved/prevod": {
        "sig": "převod smlouvy na jinou osobu",
        "steps": ["Ověřte totožnost současného držitele.",
                  "Vysvětlete podmínky převodu.",
                  "Pošlete formulář k podpisu oběma stranám."],
        "res": {"info_only": 0.6, "fixed_on_call": 0.4}},
    "upominky_blokace/upominka": {
        "sig": "upomínka za fakturu po splatnosti",
        "steps": ["Zjistěte, která faktura je po splatnosti.",
                  "Ověřte, zda platba neodešla s chybným variabilním symbolem.",
                  "Sdělte dlužnou částku a způsob úhrady."],
        "res": {"info_only": 0.6, "fixed_on_call": 0.4}},
    "upominky_blokace/blokace": {
        "sig": "odchozí blokace čísla po nezaplacení",
        "steps": ["Ověřte stav dluhu.",
                  "Po úhradě požádejte o zrušení blokace.",
                  "Sdělte, že odblokování trvá do dvou hodin."],
        "res": {"fixed_on_call": 1.0}},
    "upominky_blokace/splatkovy_kalendar": {
        "sig": "žádost o splátkový kalendář dluhu",
        "steps": ["Ověřte výši dluhu.",
                  "Nabídněte splátkový kalendář nejvýš na šest měsíců.",
                  "Pošlete potvrzení splátkového kalendáře."],
        "res": {"fixed_on_call": 0.8, "callback": 0.2}},
    "ostatni/zmena_udaju": {
        "sig": "změna kontaktních údajů na smlouvě",
        "steps": ["Ověřte totožnost držitele smlouvy.",
                  "Změňte e-mail, telefon nebo adresu.",
                  "Pošlete potvrzení změny."],
        "res": {"fixed_on_call": 1.0}},
    "ostatni/prodejna": {
        "sig": "dotaz na nejbližší prodejnu a otevírací dobu",
        "steps": ["Najděte nejbližší prodejnu podle adresy.",
                  "Sdělte otevírací dobu."],
        "res": {"info_only": 1.0}},
    "ostatni/stiznost": {
        "sig": "obecná stížnost na kvalitu služeb",
        "steps": ["Vyslechněte stížnost celou.",
                  "Zopakujte ji vlastními slovy.",
                  "Zaevidujte stížnost a sdělte, kdo se ozve."],
        "res": {"callback": 0.7, "info_only": 0.3}},
}

INCIDENT_A_SIG = "nefunguje internet ani TV, WX-300 bliká oranžově po aktualizaci firmwaru 3.2.1"
INCIDENT_A_FIX = [
    "Ve Vzdálené správě zkontrolujte typ připojení modemu WX-300.",
    "Je-li nastaveno Automaticky, přepněte typ připojení na VDSL a uložte.",
    "Restartujte modem na dálku.",
    "Po dvou minutách ověřte, že kontrolka Internet svítí zeleně.",
]
INCIDENT_A_PRE = [
    "Požádejte zákazníka o restart modemu.",
    "Zkontrolujte se zákazníkem kabely a kontrolky.",
    "Eskalujte případ technické podpoře.",
]
INCIDENT_A_OFFLINE = [
    "Pokuste se změnit typ připojení ve Vzdálené správě.",
    "Modem je offline, nechte zákazníka modem restartovat.",
    "Eskalujte případ technické podpoře.",
]
INCIDENT_B_SIG = "inkaso za fakturu strženo dvakrát ve stejný den"
INCIDENT_B_FIX = [
    "Ověřte v historii plateb, že inkaso k faktuře proběhlo dvakrát.",
    "Založte žádost o vrácení přeplatku na účet, ze kterého inkaso odešlo.",
    "Ověřte, že zákazníkovi přišlo potvrzení žádosti v SMS.",
    "Sdělte, že peníze přijdou do pěti pracovních dnů.",
]
INCIDENT_B_PRE = [
    "Ověřte v historii plateb obě platby.",
    "Slibte prověření a zpětné volání oddělení plateb.",
]
