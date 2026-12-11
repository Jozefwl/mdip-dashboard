"""2. Grafy: každá funkce dostane již vyfiltrovaná data a vrátí figuru Plotly.

Cíl: jeden graf, jedna funkce vytvor_graf_..., jedno sdělení.
Patří sem: uprav_graf, prazdny_graf a funkce vytvor_graf_... pro každý graf.
Nepatří sem: filtrování dat (data.py) ani komponenty Dash. Modul neimportuje dash.
Pravidla: osa sloupců začíná nulou, rozsah procentní osy se s filtry nemění,
rok 2025 a 2026 mají vždy stejnou barvu, prázdný výběr vrací prazdny_graf.
Nad každou funkcí je komentář s účelem grafu.
"""

import plotly.graph_objects as go

from dashboard import styl


def uprav_graf(fig, vyska=360):
    """Společný vzhled všech grafů: písmo, okraje, mřížka, legenda mimo graf."""
    fig.update_layout(
        template="plotly_white", font=dict(family="Arial", color=styl.TMAVA,
                                           size=styl.VELIKOST_TEXTU),
        paper_bgcolor="white", plot_bgcolor="white", height=vyska,
        margin=dict(l=60, r=25, t=70, b=55), separators=", ",
        title_font_size=styl.VELIKOST_NADPISU_GRAFU, bargap=0.25,
        legend=dict(orientation="h", x=1, xanchor="right", y=1.12, title_text=""),
    )
    # Mřížka jen na ose hodnot. Zoom a posun u sloupcových grafů vypínáme,
    # jinak si uživatel může omylem "rozbít" osu (viz docs/ARCHITECTURE.md).
    fig.update_xaxes(gridcolor=styl.MRIZKA, fixedrange=True)
    fig.update_yaxes(gridcolor=styl.MRIZKA, fixedrange=True)
    return fig


def prazdny_graf(nadpis):
    """Graf s vysvětlením pro výběr, ve kterém nejsou žádná data."""
    fig = go.Figure()
    fig.add_annotation(text="Pro tento výběr nejsou žádná data.<br>Změňte filtry.",
                       x=0.5, y=0.5, xref="paper", yref="paper",
                       showarrow=False, font=dict(size=16, color=styl.SEDA))
    fig.update_layout(title=nadpis)
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return uprav_graf(fig)


# Grafy záložky Dotazník. Všechny porovnávají podíly odpovědí v letech 2025 a 2026.
# vytvor_graf_vlivu_veku(data)        Ovlivňuje věk šanci na přijetí
# vytvor_graf_vnimani(data)           Vnímání trhu práce
# vytvor_graf_delky_hledani(data)     Doba hledání posledního zaměstnání
# vytvor_graf_odmitnuti(data)         Počet odmítnutí uchazeče
# vytvor_graf_praxe(data)             Praxe u juniorských pracovních pozic
# vytvor_graf_dostupnosti(data)       Dostupnost pracovních příležitostí
# vytvor_graf_stereotypu(data)        Stereotypy a předsudky
# vytvor_graf_preferenci(data)        Preference Gen Z
