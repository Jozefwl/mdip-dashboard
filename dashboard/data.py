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
import sys
import time
from http.client import HTTPException
from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen

import pandas as pd

URL_DAT = os.environ.get("DATA_URL", "https://cdn.waldhauser.sk/data/janjonak/")  # ze standardní knihovny (os)
SLOZKA_DAT = Path(__file__).resolve().parents[1] / "data"  # ze standardní knihovny (pathlib)
# Nový ročník šetření přidáme dalším řádkem. Filtr i grafy si roky vezmou z dat.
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
# Krátký výpadek CDN zkusíme přečkat. Pokusy o jeden soubor trvají nejvýše 34 sekund,
# po 60 sekundách by gunicorn neodpovídající proces ukončil (viz Dockerfile).
POCET_POKUSU = 3
LIMIT_SEKUND = 10
PAUZA_SEKUND = 2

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


# Povolené odpovědi ve sloupcích, ze kterých počítáme podíly.
ODPOVEDI = {
    "vnimani_trhu": PORADI_VNIMANI,
    "dostupnost_prilezitosti": PORADI_DOSTUPNOSTI,
    "delka_hledani": PORADI_DELKY_HLEDANI,
    "pocet_odmitnuti": PORADI_ODMITNUTI,
    "vek_ovlivnuje_prijeti": PORADI_VLIVU_VEKU,
    "stereotyp": PORADI_STEREOTYPU,
    "pozadavek_praxe": PORADI_PRAXE,
}
for sloupec in PREFERENCE:
    ODPOVEDI[sloupec] = ["Ano", "Ne"]


def nacti_soubor(nazev):
    """Vrátí obsah souboru. Místní kopie ve složce data/ má přednost před CDN."""
    mistni = SLOZKA_DAT / nazev
    if mistni.exists():
        return mistni.read_bytes()
    pozadavek = Request(URL_DAT + nazev, headers=HLAVICKY)  # ze standardní knihovny (urllib.request)
    for pokus in range(1, POCET_POKUSU + 1):
        try:
            with urlopen(pozadavek, timeout=LIMIT_SEKUND) as odpoved:  # ze standardní knihovny (urllib.request)
                return odpoved.read()
        except (OSError, HTTPException) as chyba:
            # OSError zahrnuje nedostupný server, vypršení času i chybu 404 nebo 503,
            # HTTPException stahování přerušené uprostřed souboru.
            print(f"{nazev}: pokus {pokus} z {POCET_POKUSU} selhal: {chyba}", file=sys.stderr)
            if pokus < POCET_POKUSU:
                time.sleep(PAUZA_SEKUND)  # ze standardní knihovny (time)
    raise ConnectionError(f"Soubor {nazev} se nepodařilo stáhnout. Zkontrolujte připojení "
                          f"a adresu DATA_URL, nebo soubor uložte do složky data/.")


def nacti_csv(nazev):
    """Načte CSV bez mezer okolo textů. Buňku, kde jsou jen mezery, bereme jako prázdnou."""
    tabulka = pd.read_csv(BytesIO(nacti_soubor(nazev)), encoding="utf-8")  # pd z knihovny pandas, BytesIO z io
    for sloupec in tabulka.select_dtypes("object").columns:
        tabulka[sloupec] = tabulka[sloupec].str.strip()
    return tabulka.replace("", None)


def nacti_surova_data():
    """Načte oba soubory a spojí je pod sebe. Odpovědi nečistí."""
    casti = []
    for nazev in SOUBORY_DAT:
        cast = nacti_csv(nazev)
        # Některé názvy sloupců mají na konci mezeru, například "ROK ŠETŘENÍ ".
        cast.columns = cast.columns.str.strip()
        casti.append(cast)
    return pd.concat(casti, ignore_index=True)  # z knihovny pandas


def vynech_radky_bez_roku(data):
    """Vynechá řádky bez platného roku a jejich počet vypíše do konzole."""
    data["rok"] = pd.to_numeric(data["rok"], errors="coerce")  # z knihovny pandas
    bez_roku = data["rok"].isna().sum()
    if bez_roku > 0:
        print(f"Vynechané řádky bez roku: {bez_roku}", file=sys.stderr)
        data = data.dropna(subset=["rok"]).copy()
    data["rok"] = data["rok"].astype(int)
    return data


def vycisti_data(surova):
    """Jediné místo s pravidly čištění. Každé pravidlo má komentář s důvodem."""
    # Bez očekávaného sloupce by grafy ukázaly nesmysl, proto raději skončíme
    # chybou, která řekne, co chybí.
    chybi = [sloupec for sloupec in SLOUPCE if sloupec not in surova.columns]
    if chybi:
        raise ValueError(f"V datech chybí sloupce: {', '.join(chybi)}")
    data = surova.rename(columns=SLOUPCE)[list(SLOUPCE.values())]

    # Průzkum (docs/PRUZKUM_DAT.md) nenašel v letech 2025 a 2026 chybějící hodnoty
    # ani překlepy. Pravidla níže proto chrání před chybami v budoucích datech.
    # Respondenta bez roku šetření nelze zařadit do žádné série, proto ho vynecháme.
    data = vynech_radky_bez_roku(data)

    # Podle těchto sloupců filtrujeme. Respondent bez údaje zůstane v datech
    # a ve filtru ho najdeme pod volbou Neuvedeno.
    for sloupec in ["pohlavi", "vekova_skupina", "kraj"]:
        data[sloupec] = data[sloupec].fillna("Neuvedeno")

    # Neznámou odpověď (například překlep) bereme jako chybějící. Do podílů se
    # nepočítá, takže karty i grafy vycházejí ze stejných platných odpovědí.
    # "Nevím", "Netýká se mě" a "Dosud nehledal/a" jsou skutečné odpovědi a zůstávají.
    for sloupec, povolene in ODPOVEDI.items():
        je_platna = data[sloupec].isin(povolene)
        nezname = data.loc[~je_platna, sloupec].dropna().unique()
        if len(nezname) > 0:
            print(f"Neznámé odpovědi ve sloupci {sloupec}: {list(nezname)}", file=sys.stderr)
        data[sloupec] = data[sloupec].where(je_platna)
    return data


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
    Rok je text, aby s ním grafy pracovaly jako s kategorií.
    Respondenty bez odpovědi do podílů nepočítáme. Když neodpověděl nikdo,
    vrátí prázdnou tabulku.
    """
    data = data.dropna(subset=[sloupec])
    # normalize="index" dělí počty součtem řádku, tedy počtem platných odpovědí v roce.
    tabulka = pd.crosstab(data["rok"], data[sloupec], normalize="index") * 100  # z knihovny pandas
    tabulka = tabulka.reindex(columns=poradi, fill_value=0)
    tabulka = tabulka.reset_index().melt(id_vars="rok", var_name="odpoved",
                                         value_name="podil")
    tabulka["rok"] = tabulka["rok"].astype(str)
    # Stabilní řazení zachová pořadí odpovědí uvnitř každého roku.
    return tabulka.sort_values("rok", kind="stable")


def na_puvodni_hlavicky(data):
    """Pro export vrátí původní názvy sloupců, jak jsou v CSV šetření."""
    puvodni = {kratky: dlouhy for dlouhy, kratky in SLOUPCE.items()}
    return data.rename(columns=puvodni)


df = nacti_data()
roky = ["Všechny"] + sorted(df["rok"].unique().tolist())
pohlavi = ["Všechny"] + sorted(df["pohlavi"].unique())
vekove_skupiny = ["Všechny"] + sorted(df["vekova_skupina"].unique())
kraje = ["Všechny"] + sorted(df["kraj"].unique())


# Audit CV
# Data auditu jsou zatím simulovaná (sloupec puvod = SYNTETICKÉ).

SLOUPCE_AUDITU = ["id_cv", "id_firmy", "rok_odeslani", "kraj", "typ_pozice", "generace",
                  "pohlavi", "reakce", "pohovor", "nabidka", "puvod"]

# Údaje, bez kterých CV chybí v některém grafu nebo kartě.
POVINNE_UDAJE = ["id_firmy", "kraj", "typ_pozice", "generace", "pohlavi",
                 "reakce", "pohovor", "nabidka"]

# Názvy skupin uchazečů tak, jak jsou v papírovém návrhu. V datech auditu je
# "Generace Z+" profil s praxí a "Generace Z" profil jen s brigádami.
GENERACE = {"Generace Y": "Gen Y", "Generace Z+": "Gen Z práce", "Generace Z": "Gen Z brigády"}
PORADI_GENERACI = ["Gen Y", "Gen Z práce", "Gen Z brigády"]

# Kam na mapě napsat číslo kraje (zeměpisná délka, šířka). Středočeský kraj
# obklopuje Prahu, proto jeho popisek posouváme na jihovýchod od ní.
POLOHY_POPISKU = {
    "Hlavní město Praha": (14.47, 50.06), "Středočeský": (14.98, 49.72),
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
    audit = vynech_radky_bez_roku(audit)
    # Prázdné hodnoty v ostatních sloupcích necháváme. CV zůstane ve výběru, ale
    # nezapočítá se tam, kde chybějící údaj potřebujeme. Prázdná reakce neznamená,
    # že firma neodpověděla, proto ji nenahrazujeme nulou.
    for sloupec in ["reakce", "pohovor", "nabidka"]:
        audit[sloupec] = pd.to_numeric(audit[sloupec], errors="coerce")
    nezname = set(audit["generace"].dropna()) - set(GENERACE)
    if nezname:
        raise ValueError(f"Neznámá generace v datech auditu: {', '.join(sorted(nezname))}")
    audit["generace"] = audit["generace"].map(GENERACE)
    # Kraj s jiným názvem by z mapy zmizel, i když ho karta s počtem firem započítá.
    nezname = set(audit["kraj"].dropna()) - set(POLOHY_POPISKU)
    if nezname:
        raise ValueError(f"Neznámý kraj v datech auditu: {', '.join(sorted(nezname))}")
    return audit


def nacti_audit():
    """Načte audit_cv.csv a vyčistí ho. Vrací tabulku, jeden řádek je jedno CV."""
    return vycisti_audit(nacti_csv(SOUBOR_AUDITU))


def nacti_kraje():
    """GeoJSON s hranicemi krajů; vlastnost kraj má stejné názvy jako audit."""
    return json.loads(nacti_soubor(SOUBOR_KRAJU))  # ze standardní knihovny (json)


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
    """Míra odezvy v % (podíl CV s reakcí) pro každou kombinaci sloupců.

    CV s neznámou reakcí nebo bez údaje v některém ze sloupců nepočítáme.
    """
    data = data.dropna(subset=["reakce"])
    souhrn = data.groupby(sloupce, as_index=False).agg(pocet=("reakce", "size"),
                                                       mira=("reakce", "mean"))
    souhrn["mira"] = souhrn["mira"] * 100
    return souhrn


df_audit = nacti_audit()
kraje_geojson = nacti_kraje()
roky_auditu = ["Všechny"] + sorted(df_audit["rok"].unique().tolist())
kraje_auditu = ["Všechny"] + sorted(df_audit["kraj"].dropna().unique())
typy_pozic = ["Všechny"] + sorted(df_audit["typ_pozice"].dropna().unique())
# Nejvyšší počet firem v jednom kraji za celý audit. Barevná škála mapy
# se podle něj nastaví jednou a s filtry se nemění.
firmy_v_krajich = df_audit.groupby("kraj")["id_firmy"].nunique()
MAX_FIREM_V_KRAJI = int(firmy_v_krajich.reindex(list(POLOHY_POPISKU), fill_value=0).max())
