"""3. Komponenty: opakovaně použitelné části stránky.

Cíl: karta a filtr vypadají na obou záložkách stejně.
Patří sem: vytvor_kartu, vytvor_filtr, formátování čísel v kartách.
Nepatří sem: data ani grafy. Komponenty o datech nic nevědí.
"""

from dash import dcc, html

from dashboard import styl


def format_pocet(hodnota):
    """Celé číslo s mezerou mezi tisíci: 1 200."""
    return f"{hodnota:,}".replace(",", " ")


def format_procenta(hodnota):
    """Procenta na jedno desetinné místo s desetinnou čárkou: 24,8 %."""
    return f"{hodnota:.1f} %".replace(".", ",")


def vytvor_kartu(nazev, id_hodnoty, vysvetleni, barva):
    """Karta s názvem ukazatele, hodnotou a krátkým vysvětlením výpočtu."""
    return html.Div([
        html.P(nazev.upper(), style={"margin": "0 0 8px", "fontWeight": "700",
                                     "letterSpacing": "1px", "fontSize": "14px"}),
        html.Div(id=id_hodnoty, style={"fontSize": styl.VELIKOST_HODNOTY,
                                       "fontWeight": "700"}),
        html.P(vysvetleni, style={"fontSize": styl.VELIKOST_POZNAMKY,
                                  "margin": "8px 0 0"}),
    ], style={**styl.STYL_KARTY, "backgroundColor": barva})


def vytvor_filtr(nazev, id_prvku, moznosti):
    """Popisek a rozbalovací seznam s výchozí volbou Všechny."""
    return html.Div([
        html.Label(nazev.upper(), htmlFor=id_prvku,
                   style={"display": "block", "fontWeight": "700",
                          "marginBottom": "6px", "letterSpacing": "1px",
                          "fontSize": "13px"}),
        dcc.Dropdown(id=id_prvku, options=moznosti,
                     value="Všechny", clearable=False),
    ], style={"flex": "1 1 160px", "minWidth": 0})


def vytvor_ramecek_grafu(id_grafu, flex="1 1 460px"):
    """Bílý rámeček s grafem. Šířku určuje flex, jako u řádků v Dash12."""
    return html.Div(dcc.Graph(id=id_grafu, config={"displaylogo": False}),
                    style={**styl.STYL_RAMECKU, "flex": flex})


def vytvor_hlaseni(nadpis, text):
    """Rámeček se zprávou, který nahradí obsah stránky, když ho nelze zobrazit."""
    return html.Div([
        html.H2(nadpis, style={"margin": "0 0 10px"}),
        html.P(text, style={"margin": "0"}),
    ], role="alert", style={**styl.STYL_KARTY, "backgroundColor": styl.BARVA_KARTY_VAROVANI})
