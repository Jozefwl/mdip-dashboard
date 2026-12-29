"""Záložka Audit: rozvržení a callbacky.

Cíl: výsledky auditní studie (oslovené firmy, odeslaná CV, odezva, pohovory).
Obsah shora dolů: filtry (Rok, Kraj, Generace, Pohlaví, Typ pozice), tlačítka
Resetovat filtry a Export, popis výběru, čtyři karty, mapa krajů, grafy reakcí, trychtýř.
Pravidlo: všechny karty i grafy používají stejný výběr z vyber_audit.
Stav: data auditu jsou zatím simulovaná (sloupec puvod = SYNTETICKÉ).
Identifikátory prvků začínají předponou audit-.
"""

from dash import Input, Output, State, dcc, html

from dashboard import data, grafy, komponenty, styl


def podil(vyber, sloupec):
    """Text s podílem CV, u kterých krok nastal. CV s neznámým výsledkem nepočítáme."""
    platne = vyber[sloupec].dropna()
    if platne.empty:
        return "—"
    return komponenty.format_procenta(100 * platne.mean())  # z komponenty.py


def vytvor_layout():
    """Obsah záložky. Resetovat filtry je odkaz na /, načtení stránky vrátí filtry."""
    return html.Div([  # z knihovny dash
        html.Div([
            html.Div([
                komponenty.vytvor_filtr("Rok", "audit-rok", data.roky_auditu),  # z komponenty.py
                komponenty.vytvor_filtr("Kraj", "audit-kraj", data.kraje_auditu),
                komponenty.vytvor_filtr("Generace", "audit-generace",
                                        ["Všechny"] + data.PORADI_GENERACI),
                komponenty.vytvor_filtr("Pohlaví", "audit-pohlavi", ["Všechny", "Muž", "Žena"]),
                komponenty.vytvor_filtr("Typ pozice", "audit-typ-pozice", data.typy_pozic),
                html.Div([
                    html.A("↻ Resetovat filtry", href="/", style=styl.STYL_TLACITKA),  # z knihovny dash
                    html.Button("Export", id="audit-export", style=styl.STYL_TLACITKA),  # z knihovny dash
                    dcc.Download(id="audit-stazeni"),  # z knihovny dash
                ], style={"display": "flex", "gap": "10px", "alignItems": "flex-end"}),
            ], style=styl.STYL_RADKU),
            html.P(id="audit-popis-vyberu", role="status",  # z knihovny dash
                   style={"fontSize": "14px", "color": styl.SEDA, "margin": "14px 0 0"}),
            html.P(id="audit-upozorneni", role="status", style=styl.STYL_UPOZORNENI),
        ], style=styl.STYL_PANELU_FILTRU),
        html.Div([
            komponenty.vytvor_kartu("Počet firem", "audit-kpi-firmy",  # z komponenty.py
                                    "Oslovené firmy ve výběru", styl.BARVA_KARTY_NEUTRALNI),
            komponenty.vytvor_kartu("Odeslaná CV", "audit-kpi-cv",
                                    "Každá firma dostala šest CV", styl.BARVA_KARTY_VAROVANI),
            komponenty.vytvor_kartu("Míra odezvy", "audit-kpi-odezva",
                                    "Podíl CV, na která firma odpověděla",
                                    styl.BARVA_KARTY_PROBLEM),
            komponenty.vytvor_kartu("Pozvání na pohovor", "audit-kpi-pohovor",
                                    "Podíl CV, po kterých přišlo pozvání",
                                    styl.BARVA_KARTY_NEUTRALNI),
        ], style=styl.STYL_RADKU),
        html.Div([
            komponenty.vytvor_ramecek_grafu("audit-graf-mapy"),  # z komponenty.py
        ], style={**styl.STYL_RADKU, "marginTop": "18px"}),
        html.Div([
            komponenty.vytvor_ramecek_grafu("audit-graf-generace"),
            komponenty.vytvor_ramecek_grafu("audit-graf-pozice"),
        ], style={**styl.STYL_RADKU, "marginTop": "18px"}),
        html.Div([
            komponenty.vytvor_ramecek_grafu("audit-graf-trychtyre"),
        ], style={**styl.STYL_RADKU, "marginTop": "18px"}),
        html.Footer([  # z knihovny dash
            html.P("Data auditu jsou simulovaná. Inspirovala je bakalářská práce: Jan Jonák, "
                   "Generace Z na trhu práce, Unicorn Vysoká škola, 2026 (204 životopisů "
                   "pro 34 firem). Rok 2025 je modelový. Hodnoty se od práce liší a nejsou "
                   "skutečným zjištěním o chování firem."),
            html.P("Jeden řádek dat je jedno CV "
                   "odeslané jedné firmě; každá firma dostala šest CV (tři generace, "
                   "muž a žena)."),
            html.P("Míra odezvy a pozvání na pohovor jsou podíly z odeslaných CV. "
                   "Pomlčka znamená, že pro prázdný výběr hodnota neexistuje."),
        ], style={"fontSize": styl.VELIKOST_POZNAMKY, "color": styl.SEDA, "marginTop": "14px"}),
    ])


def registruj_callbacky(app):
    """Propojí filtry auditu se všemi kartami a grafy a tlačítko Export se stažením."""

    # Jeden výběr CV, ze kterého vznikne každý graf, karta i popis.
    # Deset Outputů odpovídá deseti položkám return, pět Inputů parametrům funkce.
    @app.callback(  # app z app.py, callback z knihovny dash
        Output("audit-graf-mapy", "figure"),  # z knihovny dash
        Output("audit-graf-generace", "figure"),
        Output("audit-graf-pozice", "figure"),
        Output("audit-graf-trychtyre", "figure"),
        Output("audit-kpi-firmy", "children"),
        Output("audit-kpi-cv", "children"),
        Output("audit-kpi-odezva", "children"),
        Output("audit-kpi-pohovor", "children"),
        Output("audit-popis-vyberu", "children"),
        Output("audit-upozorneni", "children"),
        Input("audit-rok", "value"),  # z knihovny dash
        Input("audit-kraj", "value"),
        Input("audit-generace", "value"),
        Input("audit-pohlavi", "value"),
        Input("audit-typ-pozice", "value"),
    )
    def aktualizuj_audit(rok, kraj, generace, pohlavi, typ_pozice):
        """Po změně filtru vrátí grafy, karty a popis v pořadí podle Output."""
        vyber = data.vyber_audit(rok, kraj, generace, pohlavi, typ_pozice)  # z data.py
        firmy = komponenty.format_pocet(vyber["id_firmy"].nunique())  # z komponenty.py
        pocet_cv = komponenty.format_pocet(len(vyber))
        odezva = podil(vyber, "reakce")
        pohovor = podil(vyber, "pohovor")
        popis = (f"Rok: {rok}. Kraj: {kraj}. Generace: {generace}. Pohlaví: {pohlavi}. "
                 f"Typ pozice: {typ_pozice}. Výběr obsahuje {pocet_cv} CV pro {firmy} firem. "
                 f"Data auditu jsou zatím simulovaná.")
        neuplna_cv = vyber[data.POVINNE_UDAJE].isna().any(axis=1).sum()
        if neuplna_cv > 0:
            popis += (f" Neúplná CV: {neuplna_cv}, nepočítáme je tam, "
                      f"kde jim údaj chybí.")
        # Graf dělí CV podle generace a pohlaví, proto rozhoduje nejmenší skupina.
        nejmensi_skupina = 0
        velikosti = vyber.groupby(["generace", "pohlavi"]).size()
        if not velikosti.empty:
            nejmensi_skupina = velikosti.min()
        upozorneni = komponenty.upozorni_na_vzorek(  # z komponenty.py
            nejmensi_skupina, "CV v nejmenší skupině podle generace a pohlaví")
        return (
            grafy.vytvor_graf_mapy(vyber),             # 1: audit-graf-mapy.figure, z grafy.py
            grafy.vytvor_graf_reakci_generace(vyber),  # 2: audit-graf-generace.figure, z grafy.py
            grafy.vytvor_graf_reakci_pozice(vyber),    # 3: audit-graf-pozice.figure, z grafy.py
            grafy.vytvor_graf_trychtyre(vyber),        # 4: audit-graf-trychtyre.figure, z grafy.py
            firmy,                                     # 5: audit-kpi-firmy.children
            pocet_cv,                                  # 6: audit-kpi-cv.children
            odezva,                                    # 7: audit-kpi-odezva.children
            pohovor,                                   # 8: audit-kpi-pohovor.children
            popis,                                     # 9: audit-popis-vyberu.children
            upozorneni,                                # 10: audit-upozorneni.children
        )

    # Export stáhne vybraná CV jen se sloupci, které dashboard používá.
    @app.callback(
        Output("audit-stazeni", "data"),
        Input("audit-export", "n_clicks"),
        State("audit-rok", "value"),  # z knihovny dash
        State("audit-kraj", "value"),
        State("audit-generace", "value"),
        State("audit-pohlavi", "value"),
        State("audit-typ-pozice", "value"),
        prevent_initial_call=True,
    )
    def exportuj_audit(n_clicks, rok, kraj, generace, pohlavi, typ_pozice):
        """Po kliknutí na Export vrátí vybraná CV jako soubor CSV."""
        vyber = data.vyber_audit(rok, kraj, generace, pohlavi, typ_pozice)
        tabulka = vyber.rename(columns={"rok": "rok_odeslani"}).to_csv(index=False)
        # Znak BOM na začátku, aby Excel správně zobrazil českou diakritiku.
        return dcc.send_string("\ufeff" + tabulka, "audit_vyber.csv")  # z knihovny dash
