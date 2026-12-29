"""Gen Z na trhu práce: dashboard týmu 6.

Cíl: přehled výsledků dotazníkového šetření a auditní studie ve dvou záložkách.
Spuštění: Run, http://127.0.0.1:8050. Po úpravě kódu Stop a znovu Run.
Data nejsou v gitu, načítají se z CDN nebo ze složky data/.
Proč Dash a Plotly: učili jsme se je na hodinách a celá aplikace zůstane v Pythonu.
Plotly kreslí interaktivní grafy, Dash z nich udělá stránku s filtry. Obě knihovny
mají stejné autory, proto figura z Plotly funguje v Dash bez dalších úprav.

Mapa projektu: 1. data (dashboard/data.py), 2. grafy (dashboard/grafy.py),
3. komponenty (dashboard/komponenty.py) a rozvržení záložek
(dashboard/dotaznik.py, dashboard/audit.py), 4. callbacky (registruj_callbacky
v modulech záložek), 5. server (tento soubor).
"""

import sys

from dash import Dash, dcc, html
from flask import request

from dashboard import komponenty, styl

# Moduly záložek při importu načtou data. Když je nelze stáhnout, stránka se přesto
# spustí a místo záložek ukáže vysvětlení. Podrobnosti patří jen do konzole.
try:
    from dashboard import audit, dotaznik
    data_nactena = True
except ConnectionError as chyba:
    print(f"Dashboard běží bez dat. {chyba}", file=sys.stderr)
    data_nactena = False

app = Dash(__name__)  # z knihovny dash
app.title = "Gen Z na trhu práce"
# Na serveru aplikaci spouští gunicorn (viz Dockerfile), ten potřebuje Flask server.
server = app.server

# Nadpis má dvě barvy jako v papírovém návrhu.
NADPIS = html.Header([  # z knihovny dash
    html.H1([  # z knihovny dash
        html.Span("GEN Z ", style={"color": styl.TMAVA}),  # z knihovny dash
        html.Span("NA TRHU PRÁCE", style={"color": styl.MODRA}),
    ], style={"fontSize": styl.VELIKOST_NADPISU, "margin": "0",
              "letterSpacing": "2px", "lineHeight": "1.1"}),
], style={"marginBottom": "6px"})

if data_nactena:
    # Obsah obou záložek je přímo v dcc.Tab. Přepínání nepotřebuje callback.
    # Tlačítka záložek stojí vpravo nahoře vedle nadpisu jako v návrhu.
    # mobile_breakpoint=0 je nechá vedle sebe i na mobilu.
    # Resetovat filtry načte stránku znovu. Díky persistence si prohlížeč pamatuje
    # otevřenou záložku, dokud okno nezavřeme, a uživatel po resetu zůstane na ní.
    obsah = dcc.Tabs(id="zalozky", value="dotaznik", mobile_breakpoint=0,  # z knihovny dash
                     persistence=True, persistence_type="session", children=[
        dcc.Tab(label="DOTAZNÍK", value="dotaznik",  # z knihovny dash
                style=styl.STYL_ZALOZKY, selected_style=styl.STYL_VYBRANE_ZALOZKY,
                children=dotaznik.vytvor_layout()),  # z dotaznik.py
        dcc.Tab(label="AUDIT", value="audit",
                style=styl.STYL_ZALOZKY, selected_style=styl.STYL_VYBRANE_ZALOZKY,
                children=audit.vytvor_layout()),  # z audit.py
    ], style={"width": "300px", "marginLeft": "auto", "marginBottom": "18px"},
       # Záporný okraj musí mít obal záložek; samotná lišta by se v něm ořízla.
       parent_style={"marginTop": styl.POSUN_ZALOZEK})
else:
    obsah = komponenty.vytvor_hlaseni(  # z komponenty.py
        "Data se nepodařilo načíst",
        "Zdroj dat je teď nedostupný. Zkuste stránku otevřít znovu za několik minut.")

app.layout = html.Div([NADPIS, obsah], style=styl.STYL_STRANKY)  # z knihovny dash

# 4. Callbacky jednotlivých záložek
if data_nactena:
    dotaznik.registruj_callbacky(app)  # z dotaznik.py
    audit.registruj_callbacky(app)  # z audit.py
else:
    # Stav 503 řekne Kubernetes, že aplikace není v pořádku. Po několika neúspěšných
    # kontrolách ji restartuje a data se zkusí načíst znovu.
    @server.after_request
    def oznac_vypadek(odpoved):
        """Hlavní stránce nastaví stav 503, ostatní odpovědi vrátí beze změny."""
        # Skripty stránky musí projít bez chyby, jinak by se hlášení nezobrazilo.
        if request.path == "/":
            odpoved.status_code = 503
        return odpoved

# 5. Spuštění místního serveru; po změně kódu Stop, Run a obnovení stránky.
if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
