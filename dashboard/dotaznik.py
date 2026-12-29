"""Záložka Dotazník: rozvržení a callbacky.

Cíl: výsledky dotazníkového šetření 2025 a 2026 podle papírového návrhu.
Obsah shora dolů: filtry (Rok, Pohlaví, Věková skupina, Kraj), tlačítka Resetovat filtry
a Export, popis výběru, čtyři karty, osm grafů.
Pravidlo: všechny karty i grafy používají stejný výběr z vyber_data.
Stav: data dotazníku jsou syntetická, rok 2025 je modelový.
Identifikátory prvků začínají předponou dotaznik-.
"""

from dash import Input, Output, State, dcc, html

from dashboard import data, grafy, komponenty, styl

NEGATIVNI = ["Spíše negativně", "Velmi negativně"]
NEDOSTATEK = ["Spíše ne", "Ne"]


def podil(vyber, sloupec, odpovedi):
    """Text s podílem respondentů, kteří odpověděli jednou z odpovědí.

    Stejně jako v grafech počítáme jen s platnými odpověďmi. Bez nich podíl neexistuje.
    """
    platne = vyber[sloupec].dropna()
    if platne.empty:
        return "—"
    return komponenty.format_procenta(100 * platne.isin(odpovedi).mean())  # z komponenty.py


def vytvor_layout():
    """Obsah záložky. Resetovat filtry je odkaz na /, načtení stránky vrátí filtry."""
    return html.Div([  # z knihovny dash
        html.Div([
            html.Div([
                komponenty.vytvor_filtr("Rok", "dotaznik-rok", data.roky),  # z komponenty.py
                komponenty.vytvor_filtr("Pohlaví", "dotaznik-pohlavi", data.pohlavi),
                komponenty.vytvor_filtr("Věková skupina", "dotaznik-vekova-skupina",
                                        data.vekove_skupiny),
                komponenty.vytvor_filtr("Kraj", "dotaznik-kraj", data.kraje),
                html.Div([
                    html.A("↻ Resetovat filtry", href="/", style=styl.STYL_TLACITKA),  # z knihovny dash
                    html.Button("Export", id="dotaznik-export", style=styl.STYL_TLACITKA),  # z knihovny dash
                    dcc.Download(id="dotaznik-stazeni"),  # z knihovny dash
                ], style={"display": "flex", "gap": "10px", "alignItems": "flex-end"}),
            ], style=styl.STYL_RADKU),
            html.P(id="dotaznik-popis-vyberu", role="status",  # z knihovny dash
                   style={"fontSize": "14px", "color": styl.SEDA, "margin": "14px 0 0"}),
            html.P(id="dotaznik-upozorneni", role="status", style=styl.STYL_UPOZORNENI),
        ], style=styl.STYL_PANELU_FILTRU),
        html.Div([
            komponenty.vytvor_kartu("Počet respondentů", "dotaznik-kpi-pocet",  # z komponenty.py
                                    "Respondenti ve vybrané skupině",
                                    styl.BARVA_KARTY_NEUTRALNI),
            komponenty.vytvor_kartu("Negativní vnímání", "dotaznik-kpi-negativni",
                                    "Vnímají trh práce spíše nebo velmi negativně",
                                    styl.BARVA_KARTY_VAROVANI),
            komponenty.vytvor_kartu("Nedostatek příležitostí", "dotaznik-kpi-prilezitosti",
                                    "Příležitostí je podle nich spíše málo nebo málo",
                                    styl.BARVA_KARTY_PROBLEM),
            komponenty.vytvor_kartu("Doba hledání", "dotaznik-kpi-hledani",
                                    "Nejčastější odpověď mezi těmi, kdo práci hledali",
                                    styl.BARVA_KARTY_NEUTRALNI),
        ], style=styl.STYL_RADKU),
        html.Div([
            komponenty.vytvor_ramecek_grafu("dotaznik-graf-vlivu-veku"),  # z komponenty.py
            komponenty.vytvor_ramecek_grafu("dotaznik-graf-vnimani"),
        ], style={**styl.STYL_RADKU, "marginTop": "18px"}),
        html.Div([
            komponenty.vytvor_ramecek_grafu("dotaznik-graf-delky-hledani"),
            komponenty.vytvor_ramecek_grafu("dotaznik-graf-odmitnuti"),
        ], style={**styl.STYL_RADKU, "marginTop": "18px"}),
        html.Div([
            komponenty.vytvor_ramecek_grafu("dotaznik-graf-praxe"),
            komponenty.vytvor_ramecek_grafu("dotaznik-graf-dostupnosti"),
        ], style={**styl.STYL_RADKU, "marginTop": "18px"}),
        # Preference jsou nejširší graf, stejně jako v papírovém návrhu.
        html.Div([
            komponenty.vytvor_ramecek_grafu("dotaznik-graf-stereotypu", flex="1 1 380px"),
            komponenty.vytvor_ramecek_grafu("dotaznik-graf-preferenci", flex="2 1 560px"),
        ], style={**styl.STYL_RADKU, "marginTop": "18px"}),
        html.Footer([  # z knihovny dash
            html.P("Data dotazníku jsou syntetická. Inspirovala je bakalářská práce: Jan Jonák, "
                   "Generace Z na trhu práce, Unicorn Vysoká škola, 2026 (107 respondentů, "
                   "březen 2026). Rok 2025 je modelový. Hodnoty se od práce liší a nejsou "
                   "skutečným zjištěním o generaci Z."),
            html.P("Grafy ukazují podíl respondentů v % v rámci každého roku šetření. "
                   "Vzorek 2026 je dvakrát větší než 2025, proto neporovnáváme počty."),
            html.P("Ve vnímání trhu a dostupnosti příležitostí jsou negativní odpovědi vlevo "
                   "od nuly a pozitivní vpravo. Neutrální odpovědi jsou rozdělené napůl "
                   "na obě strany, jejich číslo je celý podíl."),
            html.P("Pomlčka v kartě znamená, že pro prázdný výběr hodnota neexistuje."),
        ], style={"fontSize": styl.VELIKOST_POZNAMKY, "color": styl.SEDA, "marginTop": "14px"}),
    ])


def registruj_callbacky(app):
    """Propojí filtry se všemi kartami a grafy a tlačítko Export se stažením."""

    # Jeden výběr dat, ze kterého vznikne každý graf, karta i popis.
    # Čtrnáct Outputů odpovídá čtrnácti položkám return, čtyři Inputy parametrům funkce.
    @app.callback(  # app z app.py, callback z knihovny dash
        Output("dotaznik-graf-vlivu-veku", "figure"),  # z knihovny dash
        Output("dotaznik-graf-vnimani", "figure"),
        Output("dotaznik-graf-delky-hledani", "figure"),
        Output("dotaznik-graf-odmitnuti", "figure"),
        Output("dotaznik-graf-praxe", "figure"),
        Output("dotaznik-graf-dostupnosti", "figure"),
        Output("dotaznik-graf-stereotypu", "figure"),
        Output("dotaznik-graf-preferenci", "figure"),
        Output("dotaznik-kpi-pocet", "children"),
        Output("dotaznik-kpi-negativni", "children"),
        Output("dotaznik-kpi-prilezitosti", "children"),
        Output("dotaznik-kpi-hledani", "children"),
        Output("dotaznik-popis-vyberu", "children"),
        Output("dotaznik-upozorneni", "children"),
        Input("dotaznik-rok", "value"),  # z knihovny dash
        Input("dotaznik-pohlavi", "value"),
        Input("dotaznik-vekova-skupina", "value"),
        Input("dotaznik-kraj", "value"),
    )
    def aktualizuj_dotaznik(rok, pohlavi, vekova_skupina, kraj):
        """Po změně filtru vrátí grafy, karty a popis v pořadí podle Output."""
        vyber = data.vyber_data(rok, pohlavi, vekova_skupina, kraj)  # z data.py
        pocet = komponenty.format_pocet(len(vyber))  # z komponenty.py
        negativni = podil(vyber, "vnimani_trhu", NEGATIVNI)
        prilezitosti = podil(vyber, "dostupnost_prilezitosti", NEDOSTATEK)
        # Kdo práci zatím nehledal nebo neodpověděl, do doby hledání nepočítáme.
        hledali = vyber["delka_hledani"].dropna()
        hledali = hledali.loc[hledali != "Dosud nehledal/a"]
        # mode vrátí všechny nejčastější odpovědi, při shodě jich je víc.
        nejcastejsi = hledali.mode()
        if nejcastejsi.empty:
            hledani = "—"
        elif len(nejcastejsi) > 1:
            hledani = "více odpovědí"
        else:
            hledani = nejcastejsi.iloc[0]
        celkem = komponenty.format_pocet(len(data.df))
        popis = (f"Rok: {rok}. Pohlaví: {pohlavi}. Věková skupina: {vekova_skupina}. "
                 f"Kraj: {kraj}. Výběr obsahuje {pocet} z {celkem} respondentů. "
                 f"Data dotazníku jsou syntetická.")
        chybi_odpovedi = vyber[list(data.ODPOVEDI)].isna().sum().sum()
        if chybi_odpovedi > 0:
            popis += (f" Chybějící nebo neznámé odpovědi: {chybi_odpovedi}, "
                      f"do podílů je nepočítáme.")
        # Podíly počítáme v rámci roku, proto rozhoduje rok s nejméně respondenty.
        nejmensi_rok = 0
        if not vyber.empty:
            nejmensi_rok = vyber.groupby("rok").size().min()
        upozorneni = komponenty.upozorni_na_vzorek(nejmensi_rok, "respondentů v jednom roce")  # z komponenty.py
        return (
            grafy.vytvor_graf_vlivu_veku(vyber),     # 1: dotaznik-graf-vlivu-veku.figure, z grafy.py
            grafy.vytvor_graf_vnimani(vyber),        # 2: dotaznik-graf-vnimani.figure, z grafy.py
            grafy.vytvor_graf_delky_hledani(vyber),  # 3: dotaznik-graf-delky-hledani.figure, z grafy.py
            grafy.vytvor_graf_odmitnuti(vyber),      # 4: dotaznik-graf-odmitnuti.figure, z grafy.py
            grafy.vytvor_graf_praxe(vyber),          # 5: dotaznik-graf-praxe.figure, z grafy.py
            grafy.vytvor_graf_dostupnosti(vyber),    # 6: dotaznik-graf-dostupnosti.figure, z grafy.py
            grafy.vytvor_graf_stereotypu(vyber),     # 7: dotaznik-graf-stereotypu.figure, z grafy.py
            grafy.vytvor_graf_preferenci(vyber),     # 8: dotaznik-graf-preferenci.figure, z grafy.py
            pocet,                                   # 9: dotaznik-kpi-pocet.children
            negativni,                               # 10: dotaznik-kpi-negativni.children
            prilezitosti,                            # 11: dotaznik-kpi-prilezitosti.children
            hledani,                                 # 12: dotaznik-kpi-hledani.children
            popis,                                   # 13: dotaznik-popis-vyberu.children
            upozorneni,                              # 14: dotaznik-upozorneni.children
        )

    # Export stáhne přesně ty řádky, ze kterých jsou spočítané karty a grafy.
    # Filtry jsou State: export se spustí jen kliknutím, ne změnou filtru.
    @app.callback(
        Output("dotaznik-stazeni", "data"),
        Input("dotaznik-export", "n_clicks"),
        State("dotaznik-rok", "value"),  # z knihovny dash
        State("dotaznik-pohlavi", "value"),
        State("dotaznik-vekova-skupina", "value"),
        State("dotaznik-kraj", "value"),
        prevent_initial_call=True,
    )
    def exportuj_vyber(n_clicks, rok, pohlavi, vekova_skupina, kraj):
        """Po kliknutí na Export vrátí vybrané respondenty jako soubor CSV."""
        vyber = data.vyber_data(rok, pohlavi, vekova_skupina, kraj)
        tabulka = data.na_puvodni_hlavicky(vyber).to_csv(index=False)  # z data.py
        # Znak BOM na začátku, aby Excel správně zobrazil českou diakritiku.
        return dcc.send_string("\ufeff" + tabulka, "dotaznik_vyber.csv")  # z knihovny dash
