"""
CorridorIQ - Composants d'interface réutilisables
=================================================
Tout ce qui touche au rendu visuel Streamlit/Plotly est centralisé ici.
"""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from modules.ingestion import RISK_COLORS

# Classe CSS associée à chaque catégorie de risque
_RISK_CSS_CLASS = {
    "High Risk": "risk-high",
    "Medium Risk": "risk-medium",
    "Low Risk": "risk-low",
}


def inject_custom_css() -> None:
    """Charte graphique B2B SaaS Premium."""
    st.markdown("""
        <style>
        .metric-card {
            background-color: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
            border-left: 5px solid #1a73e8;
        }
        .risk-high { color: #dc3545; font-weight: bold; }
        .risk-medium { color: #ffc107; font-weight: bold; }
        .risk-low { color: #28a745; font-weight: bold; }
        </style>
    """, unsafe_allow_html=True)


def render_sidebar() -> str:
    """Navigation principale. Retourne le module sélectionné."""
    st.sidebar.title("📌 CorridorIQ Navigator")
    st.sidebar.markdown("`Version MVP 1.1`")
    menu = st.sidebar.radio(
        "Modules de la plateforme :",
        ["🎛️ Control Tower (Overview)",
         "🧠 Predictive Inference Engine",
         "🔌 Data Ingestion Pipeline"],
    )
    st.sidebar.markdown("---")
    st.sidebar.info("**Fondateur:** AMD digital\n\nFocus Axe : Djibouti 🇩🇯 → 🇪🇹 Éthiopie")
    return menu


def risk_badge(category: str, score: int) -> str:
    """Badge HTML coloré pour une catégorie de risque."""
    css = _RISK_CSS_CLASS.get(category, "risk-low")
    return f'<span class="{css}">{category} ({score}/100)</span>'


def risk_gauge(score: int) -> go.Figure:
    """Jauge Plotly de l'Indice de Friction du Corridor."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        domain={"x": [0, 1], "y": [0, 1]},
        title={"text": "Indice de Friction du Corridor"},
        gauge={
            "axis": {"range": [None, 100]},
            "bar": {"color": "#1a73e8"},
            "steps": [
                {"range": [0, 35], "color": "rgba(40, 167, 69, 0.2)"},
                {"range": [35, 70], "color": "rgba(255, 193, 7, 0.2)"},
                {"range": [70, 100], "color": "rgba(220, 53, 69, 0.2)"},
            ],
        },
    ))
    fig.update_layout(height=250, margin=dict(l=20, r=20, t=40, b=20))
    return fig


def segment_histogram(df) -> go.Figure:
    """Distribution des conteneurs par segment et niveau de risque."""
    return px.histogram(
        df,
        x="Current_Segment",
        color="Risk_Category",
        barmode="group",
        color_discrete_map=RISK_COLORS,
        labels={"Current_Segment": "Segment Actuel", "count": "Nombre de conteneurs"},
    )


def eta_scatter(df) -> go.Figure:
    """Impact de la congestion : ETA prédit vs temps contractuel."""
    return px.scatter(
        df,
        x="Base_Transit_Hours",
        y="Dynamic_ETA_Hours",
        color="Risk_Category",
        size="Congestion_Delay_Hours",
        color_discrete_map=RISK_COLORS,
        labels={
            "Base_Transit_Hours": "Temps de transit contractuel",
            "Dynamic_ETA_Hours": "ETA Prédit par l'IA",
        },
    )
