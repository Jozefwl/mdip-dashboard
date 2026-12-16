"""Gen Z na trhu práce: dashboard týmu 6.

Cíl: přehled výsledků dotazníkového šetření a auditní studie ve dvou záložkách.
Spuštění: Run, http://127.0.0.1:8050. Po úpravě kódu Stop a znovu Run.
Data nejsou v gitu, načítají se z CDN nebo ze složky data/.

Mapa projektu: 1. data (dashboard/data.py), 2. grafy (dashboard/grafy.py),
3. komponenty (dashboard/komponenty.py) a rozvržení záložek
(dashboard/dotaznik.py, dashboard/audit.py), 4. callbacky (registruj_callbacky
v modulech záložek), 5. server (tento soubor).
"""

from dash import Dash, dcc, html

from dashboard import audit, dotaznik, styl

app = Dash(__name__)
app.title = "Gen Z na trhu práce"
# Na serveru aplikaci spouští gunicorn (viz Dockerfile), ten potřebuje Flask server.
server = app.server

# Nadpis má dvě barvy jako v papírovém návrhu.
NADPIS = html.Header([
    html.H1([
        html.Span("GEN Z ", style={"color": styl.TMAVA}),
        html.Span("NA TRHU PRÁCE", style={"color": styl.MODRA}),
    ], style={"fontSize": styl.VELIKOST_NADPISU, "margin": "0",
              "letterSpacing": "2px", "lineHeight": "1.1"}),
], style={"marginBottom": "6px"})

# Obsah obou záložek je přímo v dcc.Tab. Přepínání nepotřebuje callback.
# Tlačítka záložek stojí vpravo nahoře vedle nadpisu jako v návrhu.
app.layout = html.Div([
    NADPIS,
    dcc.Tabs(id="zalozky", value="dotaznik", children=[
        dcc.Tab(label="DOTAZNÍK", value="dotaznik",
                style=styl.STYL_ZALOZKY, selected_style=styl.STYL_VYBRANE_ZALOZKY,
                children=dotaznik.vytvor_layout()),
        dcc.Tab(label="AUDIT", value="audit",
                style=styl.STYL_ZALOZKY, selected_style=styl.STYL_VYBRANE_ZALOZKY,
                children=audit.vytvor_layout()),
    ], style={"width": "300px", "marginLeft": "auto", "marginBottom": "18px"},
       # Záporný okraj musí mít obal záložek; samotná lišta by se v něm ořízla.
       parent_style={"marginTop": "-52px"}),
], style=styl.STYL_STRANKY)

# 4. Callbacky jednotlivých záložek
dotaznik.registruj_callbacky(app)
audit.registruj_callbacky(app)

# 5. Spuštění místního serveru; po změně kódu Stop, Run a obnovení stránky.
if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
