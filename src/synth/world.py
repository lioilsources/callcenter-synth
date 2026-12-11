"""Fictional world: taxonomy, agents, customers. Everything here is synthetic."""

from __future__ import annotations

import random
from dataclasses import dataclass

BRAND = "Jiskra Mobil"
DAY = "2026-12-15"

# --- taxonomy -----------------------------------------------------------------

TOPICS: list[dict] = [
    {"id": "vyuctovani", "label": "Vyúčtování a platby", "share": 0.16, "aht_median_s": 300, "issues": [
        ("vysoka_castka", "Neočekávaně vysoké vyúčtování"),
        ("premiove_sms", "Platby za prémiové SMS a služby třetích stran"),
        ("platba_nedorazila", "Platba nedorazila nebo není spárovaná"),
        ("zmena_inkasa", "Nastavení nebo změna inkasa"),
    ]},
    {"id": "tarif", "label": "Tarif a změny služeb", "share": 0.13, "aht_median_s": 330, "issues": [
        ("zmena_tarifu", "Změna tarifu"),
        ("data_navic", "Dokoupení dat a datové balíčky"),
        ("rodinny", "Přidání čísla do rodinného tarifu"),
    ]},
    {"id": "roaming", "label": "Roaming", "share": 0.06, "aht_median_s": 320, "issues": [
        ("data_nefunguji", "Mobilní data v zahraničí nefungují"),
        ("poplatek", "Reklamace roamingového poplatku"),
        ("pred_cestou", "Nastavení služeb před cestou"),
    ]},
    {"id": "sim_esim", "label": "SIM a eSIM", "share": 0.08, "aht_median_s": 280, "issues": [
        ("aktivace_esim", "Aktivace eSIM"),
        ("ztrata_sim", "Ztráta nebo krádež SIM, blokace"),
        ("puk", "Zablokovaná SIM, PUK kód"),
    ]},
    {"id": "prenos_cisla", "label": "Přenos čísla", "share": 0.05, "aht_median_s": 340, "issues": [
        ("k_nam", "Přenos čísla od jiného operátora"),
        ("od_nas", "Odchod s číslem, kód OKU"),
        ("zpozdeni", "Zpožděný přenos čísla"),
    ]},
    {"id": "internet_porucha", "label": "Domácí internet – porucha", "share": 0.11, "aht_median_s": 380, "issues": [
        ("restart", "Výpadek, pomůže restart modemu"),
        ("kabel", "Uvolněný nebo poškozený kabel"),
        ("pomaly", "Pomalý internet, rušení Wi-Fi"),
        ("odstavka", "Plánovaná odstávka v lokalitě"),
        ("technik", "Porucha na přípojce, výjezd technika"),
    ]},
    {"id": "sit_pokryti", "label": "Mobilní síť a pokrytí", "share": 0.08, "aht_median_s": 310, "issues": [
        ("slaby_signal", "Slabý signál v budově"),
        ("volte", "Nastavení VoLTE a volání přes Wi-Fi"),
        ("vypadek_bts", "Lokální výpadek vysílače"),
    ]},
    {"id": "tv", "label": "TV", "share": 0.07, "aht_median_s": 330, "issues": [
        ("nenaladeno", "Chybí kanály, program nejde naladit"),
        ("pin", "Zapomenutý rodičovský PIN"),
        ("archiv", "Nefunguje archiv nebo aplikace"),
    ]},
    {"id": "zarizeni_reklamace", "label": "Zařízení a reklamace", "share": 0.08, "aht_median_s": 360, "issues": [
        ("reklamace_telefonu", "Reklamace telefonu"),
        ("splatky", "Splátky zařízení"),
        ("stav_reklamace", "Stav probíhající reklamace"),
    ]},
    {"id": "smlouva_vypoved", "label": "Smlouva a výpověď", "share": 0.07, "aht_median_s": 400, "issues": [
        ("vypoved", "Výpověď smlouvy"),
        ("udrzeni", "Nabídka na udržení zákazníka"),
        ("prevod", "Převod smlouvy na jinou osobu"),
    ]},
    {"id": "upominky_blokace", "label": "Upomínky a blokace", "share": 0.06, "aht_median_s": 300, "issues": [
        ("upominka", "Upomínka za nezaplacenou fakturu"),
        ("blokace", "Odchozí blokace po nezaplacení"),
        ("splatkovy_kalendar", "Splátkový kalendář dluhu"),
    ]},
    {"id": "ostatni", "label": "Ostatní", "share": 0.05, "aht_median_s": 240, "issues": [
        ("zmena_udaju", "Změna kontaktních údajů"),
        ("prodejna", "Prodejny a otevírací doba"),
        ("stiznost", "Obecná stížnost na služby"),
    ]},
]
TOPIC_IDS = [t["id"] for t in TOPICS]
TOPIC = {t["id"]: t for t in TOPICS}

QA_ITEMS = [
    {"id": "greeting", "label": "Pozdrav a představení"},
    {"id": "identity_check", "label": "Ověření totožnosti před sdělením údajů"},
    {"id": "empathy", "label": "Empatie a uznání problému"},
    {"id": "clear_steps", "label": "Srozumitelné kroky"},
    {"id": "recap", "label": "Shrnutí na konci"},
    {"id": "closing", "label": "Rozloučení"},
]

# (id, label, population in thousands, a town used for fictional addresses)
REGIONS_RAW = [
    ("praha", "Hlavní město Praha", 1384, "Praha"),
    ("stredocesky", "Středočeský kraj", 1456, "Kladno"),
    ("jihocesky", "Jihočeský kraj", 651, "České Budějovice"),
    ("plzensky", "Plzeňský kraj", 612, "Plzeň"),
    ("karlovarsky", "Karlovarský kraj", 293, "Karlovy Vary"),
    ("ustecky", "Ústecký kraj", 812, "Ústí nad Labem"),
    ("liberecky", "Liberecký kraj", 449, "Liberec"),
    ("kralovehradecky", "Královéhradecký kraj", 552, "Hradec Králové"),
    ("pardubicky", "Pardubický kraj", 528, "Pardubice"),
    ("vysocina", "Kraj Vysočina", 513, "Jihlava"),
    ("jihomoravsky", "Jihomoravský kraj", 1227, "Brno"),
    ("olomoucky", "Olomoucký kraj", 631, "Olomouc"),
    ("zlinsky", "Zlínský kraj", 580, "Zlín"),
    ("moravskoslezsky", "Moravskoslezský kraj", 1189, "Ostrava"),
]
_POP = sum(r[2] for r in REGIONS_RAW)
REGIONS = [{"id": r[0], "label": r[1], "weight": round(r[2] / _POP, 4)} for r in REGIONS_RAW]
REGION_TOWN = {r[0]: r[3] for r in REGIONS_RAW}
# Incident A firmware rollout hit mostly Moravian regions.
INCIDENT_A_REGIONS = ["jihomoravsky", "zlinsky", "olomoucky", "moravskoslezsky"]

DEVICES = [
    {"id": "WX-300", "label": "Modem WX-300", "kind": "modem", "firmware": ["3.1.8"]},
    {"id": "WX-200", "label": "Modem WX-200", "kind": "modem", "firmware": ["2.4.3", "2.4.1"]},
    {"id": "Orbit-5G", "label": "Mobilní router Orbit 5G", "kind": "router", "firmware": ["1.6.0"]},
    {"id": "TB-10", "label": "TV box TB-10", "kind": "tv_box", "firmware": ["1.9.2"]},
    {"id": "Lumio-S8", "label": "Telefon Lumio S8", "kind": "phone", "firmware": None},
    {"id": "Kvant-12", "label": "Telefon Kvant 12", "kind": "phone", "firmware": None},
]
DEVICE = {d["id"]: d for d in DEVICES}
INCIDENT_FIRMWARE = "3.2.1"

TARIFFS = [
    {"id": "jiskra-start", "label": "Start", "kind": "mobile"},
    {"id": "jiskra-neon", "label": "Neon", "kind": "mobile"},
    {"id": "jiskra-plamen", "label": "Plamen", "kind": "mobile"},
    {"id": "jiskra-neomezene", "label": "Neomezeně", "kind": "mobile"},
    {"id": "jiskra-doma-100", "label": "Jiskra Doma 100", "kind": "home"},
    {"id": "jiskra-doma-250", "label": "Jiskra Doma 250", "kind": "home"},
    {"id": "jiskra-doma-tv", "label": "Jiskra Doma 250 + TV", "kind": "home"},
]
MOBILE_TARIFFS = [t["id"] for t in TARIFFS if t["kind"] == "mobile"]
HOME_TARIFFS = [t["id"] for t in TARIFFS if t["kind"] == "home"]

INCIDENTS = [
    {"key": "A", "topic": "internet_porucha", "label": "WX-300 po firmwaru 3.2.1"},
    {"key": "B", "topic": "vyuctovani", "label": "Dvojí stržení inkasa"},
]

HOME_TOPICS = {"internet_porucha", "tv"}


def issue_keys(topic: str) -> list[str]:
    return [f"{topic}/{slug}" for slug, _ in TOPIC[topic]["issues"]]


def issue_label(key: str) -> str:
    topic, slug = key.split("/")
    return dict(TOPIC[topic]["issues"])[slug]


def taxonomy() -> dict:
    return {
        "topics": [
            {"id": t["id"], "label": t["label"], "share": t["share"], "aht_median_s": t["aht_median_s"],
             "issues": [{"key": f"{t['id']}/{s}", "label": lbl} for s, lbl in t["issues"]]}
            for t in TOPICS
        ],
        "qa_items": QA_ITEMS,
        "regions": REGIONS,
        "devices": [{"id": d["id"], "label": d["label"], "kind": d["kind"]} for d in DEVICES],
        "tariffs": TARIFFS,
        "incidents": INCIDENTS,
    }


# --- agents -------------------------------------------------------------------

AGENTS = [
    {"id": "a01", "name": "Jana Kolářová", "short": "Jana K.", "team": "Domácnosti", "voice_id": "f1"},
    {"id": "a02", "name": "Petr Šimek", "short": "Petr Š.", "team": "Domácnosti", "voice_id": "m1"},
    {"id": "a03", "name": "Lucie Horáková", "short": "Lucie H.", "team": "Vyúčtování", "voice_id": "f2"},
    {"id": "a04", "name": "Tomáš Beneš", "short": "Tomáš B.", "team": "Mobilní služby", "voice_id": "m2"},
    {"id": "a05", "name": "Kateřina Vaňková", "short": "Kateřina V.", "team": "Mobilní služby", "voice_id": "f1"},
    {"id": "a06", "name": "Martin Kubíček", "short": "Martin K.", "team": "Domácnosti", "voice_id": "m3"},
    {"id": "a07", "name": "Eva Machová", "short": "Eva M.", "team": "Vyúčtování", "voice_id": "f2"},
    {"id": "a08", "name": "Ondřej Pokorný", "short": "Ondřej P.", "team": "Retence", "voice_id": "m1"},
    {"id": "a09", "name": "Tereza Fialová", "short": "Tereza F.", "team": "Retence", "voice_id": "f1"},
    {"id": "a10", "name": "Jakub Marek", "short": "Jakub M.", "team": "Mobilní služby", "voice_id": "m2"},
    {"id": "a11", "name": "Veronika Holubová", "short": "Veronika H.", "team": "Domácnosti", "voice_id": "f2"},
    {"id": "a12", "name": "Radek Zeman", "short": "Radek Z.", "team": "Vyúčtování", "voice_id": "m3"},
]
AGENT = {a["id"]: a for a in AGENTS}
TEAM_TOPICS = {
    "Domácnosti": {"internet_porucha", "tv"},
    "Vyúčtování": {"vyuctovani", "upominky_blokace"},
    "Mobilní služby": {"tarif", "roaming", "sim_esim", "sit_pokryti", "zarizeni_reklamace", "prenos_cisla"},
    "Retence": {"smlouva_vypoved", "prenos_cisla", "tarif"},
}


def agent_gender(agent_id: str) -> str:
    return "f" if AGENT[agent_id]["voice_id"].startswith("f") else "m"


def pick_agent(rng: random.Random, topic: str) -> str:
    """Specialist team handles the topic 75 % of the time, anyone otherwise."""
    pool = [a["id"] for a in AGENTS if topic in TEAM_TOPICS[a["team"]]]
    if pool and rng.random() < 0.75:
        return rng.choice(pool)
    return rng.choice([a["id"] for a in AGENTS])


# --- customers ----------------------------------------------------------------

FIRST_M = ["Jiří", "Jan", "Petr", "Josef", "Pavel", "Martin", "Tomáš", "Jaroslav", "Miroslav", "Zdeněk",
           "Václav", "Michal", "František", "Karel", "Milan", "Lukáš", "David", "Ondřej", "Vojtěch", "Radek"]
FIRST_F = ["Marie", "Jana", "Eva", "Hana", "Anna", "Lenka", "Kateřina", "Lucie", "Věra", "Alena",
           "Petra", "Veronika", "Martina", "Jaroslava", "Tereza", "Michaela", "Zuzana", "Ivana", "Monika", "Barbora"]
# (male, female) surname pairs; deliberately uncommon combinations.
SURNAMES = [("Vrbický", "Vrbická"), ("Hrachovec", "Hrachovcová"), ("Kalužný", "Kalužná"), ("Měsíček", "Měsíčková"),
            ("Ptáček", "Ptáčková"), ("Bezděk", "Bezděková"), ("Sýkora", "Sýkorová"), ("Lánský", "Lánská"),
            ("Kopřiva", "Kopřivová"), ("Habrman", "Habrmanová"), ("Jeřábek", "Jeřábková"), ("Mlynář", "Mlynářová"),
            ("Šafránek", "Šafránková"), ("Vodička", "Vodičková"), ("Brabec", "Brabcová"), ("Kadlec", "Kadlecová"),
            ("Hruška", "Hrušková"), ("Javůrek", "Javůrková"), ("Pešek", "Pešková"), ("Rybníček", "Rybníčková"),
            ("Zelinka", "Zelinková"), ("Loučka", "Loučková"), ("Stehlík", "Stehlíková"), ("Bartůněk", "Bartůňková")]
# Obviously fictional street names.
STREETS = ["Modemová", "Signálová", "Kabelová", "Anténní", "Jiskrová", "Na Vlnách", "Pod Vysílačem", "Optická",
           "Datová", "Frekvenční", "U Rozbočovače", "Bezdrátová", "U Staré antény", "Routerová", "Na Přípojce",
           "Gigabitová"]


def fake_phone(rng: random.Random) -> str:
    """Non-subscriber range: Czech 9-digit numbers starting with 1 are short/service codes, never subscribers."""
    return f"+420 199 0{rng.randint(0, 99):02d} {rng.randint(0, 999):03d}"


def fake_customer_no(rng: random.Random) -> str:
    return f"8{rng.randint(0, 9_999_999):07d}"


def fake_birth_date(rng: random.Random) -> str:
    return f"{rng.randint(1948, 2004)}-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}"


def pick_region(rng: random.Random, incident_a: bool = False) -> str:
    if incident_a and rng.random() < 0.78:
        return rng.choice(INCIDENT_A_REGIONS)
    return rng.choices([r["id"] for r in REGIONS], weights=[r["weight"] for r in REGIONS])[0]


@dataclass
class Person:
    name: str
    gender: str  # "m" | "f"


def fake_person(rng: random.Random, gender: str | None = None) -> Person:
    gender = gender or rng.choice("mf")
    sur = rng.choice(SURNAMES)
    if gender == "m":
        return Person(f"{rng.choice(FIRST_M)} {sur[0]}", "m")
    return Person(f"{rng.choice(FIRST_F)} {sur[1]}", "f")


def pick_device(rng: random.Random, topic: str, incident: str | None, day: bool) -> tuple[str | None, str | None]:
    if incident == "A":
        return "WX-300", INCIDENT_FIRMWARE
    if topic == "internet_porucha":
        dev = rng.choices(["WX-300", "WX-200", "Orbit-5G"], weights=[0.62, 0.28, 0.10])[0]
    elif topic == "tv":
        dev = "TB-10"
    elif topic in {"zarizeni_reklamace", "sit_pokryti", "sim_esim", "roaming"}:
        dev = rng.choice(["Lumio-S8", "Kvant-12"])
    else:
        return None, None
    fws = DEVICE[dev]["firmware"]
    if fws is None:
        return dev, None
    if dev == "WX-300" and day and rng.random() < 0.3:
        return dev, INCIDENT_FIRMWARE  # partial rollout also on unaffected-looking calls
    return dev, rng.choice(fws)


def pick_tariff(rng: random.Random, topic: str, incident: str | None) -> str:
    if incident == "A" or topic in HOME_TOPICS:
        return "jiskra-doma-tv" if incident == "A" or topic == "tv" else rng.choice(HOME_TARIFFS)
    return rng.choice(MOBILE_TARIFFS)


def fake_customer(rng: random.Random, topic: str, incident: str | None, day: bool,
                  gender: str | None = None) -> tuple[dict, str]:
    """Returns (customer dict per contract, gender)."""
    p = fake_person(rng, gender)
    region = pick_region(rng, incident == "A")
    device, firmware = pick_device(rng, topic, incident, day)
    cust = {
        "name": p.name,
        "customer_no": fake_customer_no(rng),
        "region": region,
        "device": device,
        "firmware": firmware,
        "tariff": pick_tariff(rng, topic, incident),
        "phone": fake_phone(rng),
        "birth_date": fake_birth_date(rng),
        "address": f"{rng.choice(STREETS)} {rng.randint(1, 120)}, {REGION_TOWN[region]}",
    }
    return cust, p.gender
