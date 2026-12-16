"""1. Data: načtení, čištění, výběr podle filtrů a výpočty.

Cíl: jediné místo, které ví, odkud data pocházejí a jak se jmenují sloupce.
Patří sem: načtení CSV dotazníku a auditu, hranice krajů pro mapu, pravidla
čištění, vyber_data a vyber_audit, pořadí kategorií, podíly.
Nepatří sem: grafy ani komponenty. Modul importuje jen pandas a standardní
knihovnu Pythonu.
Pravidlo: df a df_audit se načtou jednou při importu a potom se už nemění.
Data nejsou v gitu. Čtou se z CDN, nebo ze složky data/, pokud tam soubory jsou.
"""

import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

import pandas as pd

URL_DAT = os.environ.get("DATA_URL", "https://cdn.waldhauser.sk/data/janjonak/")
SLOZKA_DAT = Path(__file__).resolve().parents[1] / "data"
SOUBORY_DAT = [
    "kvantititativni_vyzkum_data_2025.csv",
    "kvantititativni_vyzkum_data_2026.csv",
]
# Audit CV: jeden řádek = jedno odeslané CV. Hranice krajů pro mapu (GeoJSON).
SOUBOR_AUDITU = "audit_cv.csv"
SOUBOR_KRAJU = "kraje.geojson"
# CDN odmítá výchozí hlavičku Pythonu "Python-urllib/3.12" (vrací 403),
# proto se představujeme vlastním názvem.
HLAVICKY = {"User-Agent": "mdip-dashboard/1.0"}

# Původní hlavička CSV (po odstranění mezer) -> krátký název sloupce v kódu.
# Překlep "SETKA/A" je přímo v datech, proto ho tu necháváme.
SLOUPCE = {
    "ID RESPONDENTA": "id_respondenta",
    "ROK ŠETŘENÍ": "rok",
    "ROK NAROZENÍ": "rok_narozeni",
    "VĚK V ROCE ŠETŘENÍ": "vek",
    "VĚKOVÁ SKUPINA": "vekova_skupina",
    "POHLAVÍ": "pohlavi",
    "KRAJ": "kraj",
    "VNÍMÁNÍ ČESKÉHO TRHU PRÁCE": "vnimani_trhu",
    "DOSTUPNOST PRACOVNÍCH PŘÍLEŽITOSTÍ": "dostupnost_prilezitosti",
    "DÉLKA HLEDÁNÍ POSLEDNÍHO ZAMĚSTNÁNÍ": "delka_hledani",
    "POČET ODMÍTNUTÍ": "pocet_odmitnuti",
    "VĚK OVLIVŇUJE PŘIJETÍ": "vek_ovlivnuje_prijeti",
    "SETKA/A SE SE STEREOTYPEM": "stereotyp",
    "POŽADAVEK PRAXE U JUNIORSKÉHO POZICE": "pozadavek_praxe",
    "MZDA": "mzda",
    "BONUSY A BENEFITY": "bonusy",
    "DOVOLENÁ NAVÍC": "dovolena",
    "FLEXIBILNÍ PRACOVNÍ DOBA": "flexibilni_doba",
    "WORK-LIFE BALANCE": "work_life_balance",
    "HOME OFFICE": "home_office",
    "KARIÉRNÍ RŮST": "karierni_rust",
    "JISTOTA ZAMĚSTNÁNÍ": "jistota",
}

ROKY = [2025, 2026]

# Logické pořadí odpovědí. Grafy je ukazují v tomto pořadí, ne podle abecedy.
PORADI_VNIMANI = ["Velmi negativně", "Spíše negativně", "Neutrálně",
                  "Spíše pozitivně", "Velmi pozitivně"]
PORADI_DOSTUPNOSTI = ["Ne", "Spíše ne", "Spíše ano", "Ano"]
PORADI_DELKY_HLEDANI = ["Méně než 1 měsíc", "1–3 měsíce", "3–6 měsíců",
                        "Více než 6 měsíců", "Dosud nehledal/a"]
PORADI_ODMITNUTI = ["0×", "1–3×", "4–6×", "Více než 6×", "Dosud se neucházel/a"]
PORADI_VLIVU_VEKU = ["Ano", "Nevím", "Ne"]
PORADI_PRAXE = ["Ano", "Ne", "Netýká se mě"]
PORADI_STEREOTYPU = ["Ano", "Ne"]

# Osm otázek "Co je pro vás při výběru práce důležité" (odpověď Ano/Ne).
PREFERENCE = {
    "mzda": "Mzda",
    "bonusy": "Bonusy a benefity",
    "dovolena": "Dovolená navíc",
    "flexibilni_doba": "Flexibilní doba",
    "work_life_balance": "Work-life balance",
    "home_office": "Home office",
    "karierni_rust": "Kariérní růst",
    "jistota": "Jistota zaměstnání",
}


def cesta_k_souboru(nazev):
    """Místní kopie ve složce data/ má přednost, jinak čteme z CDN."""
    mistni = SLOZKA_DAT / nazev
    if mistni.exists():
        return mistni
    return URL_DAT + nazev


def nacti_csv(nazev):
    """Načte CSV z data/ nebo z CDN. Hlavičky posíláme jen při čtení z CDN."""
    cesta = cesta_k_souboru(nazev)
    if isinstance(cesta, Path):
        return pd.read_csv(cesta, encoding="utf-8")
    return pd.read_csv(cesta, encoding="utf-8", storage_options=HLAVICKY)


def nacti_surova_data():
    """Načte oba soubory tak, jak jsou, a spojí je pod sebe. Nic nečistí."""
    casti = []
    for nazev in SOUBORY_DAT:
        cast = nacti_csv(nazev)
        # Některé názvy sloupců mají na konci mezeru, například "ROK ŠETŘENÍ ".
        cast.columns = cast.columns.str.strip()
        casti.append(cast)
    return pd.concat(casti, ignore_index=True)


def vycisti_data(surova):
    """Jediné místo s pravidly čištění. Každé pravidlo má komentář s důvodem."""
    # Bez očekávaného sloupce by grafy ukázaly nesmysl, proto raději skončíme
    # chybou, která řekne, co chybí.
    chybi = [sloupec for sloupec in SLOUPCE if sloupec not in surova.columns]
    if chybi:
        raise ValueError(f"V datech chybí sloupce: {', '.join(chybi)}")
    # Průzkum (docs/PRUZKUM_DAT.md) nenašel chybějící hodnoty, duplicity ani
    # překlepy v odpovědích. Data proto jen přejmenujeme a nic nemažeme.
    # Odpovědi "Nevím", "Netýká se mě" a "Dosud nehledal/a" jsou skutečné
    # odpovědi, ne chyby, a zůstávají.
    return surova.rename(columns=SLOUPCE)[list(SLOUPCE.values())]


def nacti_data():
    """Surová data přejmenuje podle SLOUPCE a vyčistí."""
    return vycisti_data(nacti_surova_data())


def vyber_data(rok, pohlavi, vekova_skupina, kraj):
    """Všechny podmínky platí současně. Původní df neměníme."""
    vyber = df
    if rok != "Všechny":
        vyber = vyber.loc[vyber["rok"] == rok]
    if pohlavi != "Všechny":
        vyber = vyber.loc[vyber["pohlavi"] == pohlavi]
    if vekova_skupina != "Všechny":
        vyber = vyber.loc[vyber["vekova_skupina"] == vekova_skupina]
    if kraj != "Všechny":
        vyber = vyber.loc[vyber["kraj"] == kraj]
    return vyber


def podily_podle_roku(data, sloupec, poradi):
    """Podíl odpovědí v procentech v rámci každého roku šetření.

    Vrací tabulku se sloupci rok, odpoved, podil. Odpovědi jsou v pořadí
    podle poradi a chybějící odpověď má podíl 0, aby se sloupce neposouvaly.
    """
    if data.empty:
        return pd.DataFrame(columns=["rok", "odpoved", "podil"])
    # normalize="index" dělí počty součtem řádku, tedy počtem respondentů roku.
    tabulka = pd.crosstab(data["rok"], data[sloupec], normalize="index") * 100
    tabulka = tabulka.reindex(columns=poradi, fill_value=0)
    tabulka = tabulka.reset_index().melt(id_vars="rok", var_name="odpoved",
                                         value_name="podil")
    return tabulka.sort_values(["rok"], kind="stable").reset_index(drop=True)


def na_puvodni_hlavicky(data):
    """Pro export vrátí původní názvy sloupců, jak jsou v CSV šetření."""
    puvodni = {kratky: dlouhy for dlouhy, kratky in SLOUPCE.items()}
    return data.rename(columns=puvodni)


df = nacti_data()
pohlavi = ["Všechny"] + sorted(df["pohlavi"].unique())
vekove_skupiny = ["Všechny"] + sorted(df["vekova_skupina"].unique())
kraje = ["Všechny"] + sorted(df["kraj"].unique())


# Audit CV ------------------------------------------------------------------
# Data auditu jsou zatím simulovaná (sloupec puvod = SYNTETICKÉ).

SLOUPCE_AUDITU = ["id_cv", "id_firmy", "rok_odeslani", "kraj", "typ_pozice", "generace",
                  "pohlavi", "reakce", "pohovor", "nabidka", "puvod"]

# Názvy skupin uchazečů tak, jak jsou v papírovém návrhu. V datech auditu je
# "Generace Z+" profil s praxí a "Generace Z" profil jen s brigádami.
GENERACE = {"Generace Y": "Gen Y", "Generace Z+": "Gen Z práce", "Generace Z": "Gen Z brigády"}
PORADI_GENERACI = ["Gen Y", "Gen Z práce", "Gen Z brigády"]

# Kam na mapě napsat číslo kraje (zeměpisná délka, šířka). Středočeský kraj
# obklopuje Prahu, proto jeho popisek posouváme na jihovýchod od ní.
POLOHY_POPISKU = {
    "Hlavní město Praha": (14.47, 50.06), "Středočeský": (14.85, 49.80),
    "Jihočeský": (14.45, 49.05), "Plzeňský": (13.20, 49.55),
    "Karlovarský": (12.75, 50.20), "Ústecký": (13.85, 50.55),
    "Liberecký": (15.00, 50.75), "Královéhradecký": (15.80, 50.40),
    "Pardubický": (16.20, 49.90), "Kraj Vysočina": (15.60, 49.40),
    "Jihomoravský": (16.60, 49.10), "Olomoucký": (17.20, 49.80),
    "Zlínský": (17.65, 49.20), "Moravskoslezský": (18.05, 49.85),
}


def vycisti_audit(surova):
    """Pravidla čištění auditu. Stejně jako u dotazníku raději skončíme chybou."""
    chybi = [sloupec for sloupec in SLOUPCE_AUDITU if sloupec not in surova.columns]
    if chybi:
        raise ValueError(f"V datech auditu chybí sloupce: {', '.join(chybi)}")
    audit = surova[SLOUPCE_AUDITU].rename(columns={"rok_odeslani": "rok"})
    nezname = set(audit["generace"]) - set(GENERACE)
    if nezname:
        raise ValueError(f"Neznámá generace v datech auditu: {', '.join(sorted(nezname))}")
    audit["generace"] = audit["generace"].map(GENERACE)
    return audit


def nacti_audit():
    return vycisti_audit(nacti_csv(SOUBOR_AUDITU))


def nacti_kraje():
    """GeoJSON s hranicemi krajů; vlastnost kraj má stejné názvy jako audit."""
    cesta = cesta_k_souboru(SOUBOR_KRAJU)
    if isinstance(cesta, Path):
        with open(cesta, encoding="utf-8") as soubor:
            return json.load(soubor)
    with urlopen(Request(cesta, headers=HLAVICKY)) as odpoved:
        return json.load(odpoved)


def vyber_audit(rok, kraj, generace, pohlavi, typ_pozice):
    """Všechny podmínky platí současně. Původní df_audit neměníme."""
    vyber = df_audit
    if rok != "Všechny":
        vyber = vyber.loc[vyber["rok"] == rok]
    if kraj != "Všechny":
        vyber = vyber.loc[vyber["kraj"] == kraj]
    if generace != "Všechny":
        vyber = vyber.loc[vyber["generace"] == generace]
    if pohlavi != "Všechny":
        vyber = vyber.loc[vyber["pohlavi"] == pohlavi]
    if typ_pozice != "Všechny":
        vyber = vyber.loc[vyber["typ_pozice"] == typ_pozice]
    return vyber


def mira_odezvy(data, sloupce):
    """Míra odezvy v % (podíl CV s reakcí) pro každou kombinaci sloupců."""
    souhrn = data.groupby(sloupce, as_index=False).agg(pocet=("reakce", "size"),
                                                       mira=("reakce", "mean"))
    souhrn["mira"] = souhrn["mira"] * 100
    return souhrn


df_audit = nacti_audit()
kraje_geojson = nacti_kraje()
roky_auditu = ["Všechny"] + sorted(df_audit["rok"].unique().tolist())
kraje_auditu = ["Všechny"] + sorted(df_audit["kraj"].unique())
typy_pozic = ["Všechny"] + sorted(df_audit["typ_pozice"].unique())
# Nejvyšší počet firem v jednom kraji za celý audit. Barevná škála mapy
# se podle něj nastaví jednou a s filtry se nemění.
MAX_FIREM_V_KRAJI = int(df_audit.groupby("kraj")["id_firmy"].nunique().max())
