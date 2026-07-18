"""
CorridorIQ - Module d'ingestion de données
==========================================
Aujourd'hui : génération de données simulées (mock) pour le MVP.
Demain : c'est ICI que vous brancherez les vraies API (DP World, ASYCUDA, EDR...)
sans toucher au reste de l'application.
"""

import numpy as np
import pandas as pd
import streamlit as st

# Catégories et seuils de risque : définis UNE seule fois dans inference.py,
# pour que le Control Tower et le moteur d'inférence restent cohérents.
from modules.inference import RISK_HIGH, RISK_LOW, RISK_MEDIUM, classify_risk

# --- Constantes du corridor Djibouti -> Éthiopie ---
SEGMENTS = ["Doraleh (DCT)", "Galafi Border", "Semera Hub", "Mojo Dry Port", "Addis Ababa"]
DESTINATION = "Addis Ababa"

RISK_COLORS = {
    RISK_HIGH: "#dc3545",
    RISK_MEDIUM: "#ffc107",
    RISK_LOW: "#28a745",
}


@st.cache_data
def load_mock_corridor_data(n_containers: int = 120) -> pd.DataFrame:
    """
    Génère des données simulées de conteneurs en transit sur l'axe
    Djibouti -> Éthiopie.

    NOTE : quand les vraies sources seront connectées, remplacez le corps
    de cette fonction par les appels API, en gardant le même schéma de
    colonnes en sortie -> le reste de l'app continuera de fonctionner.
    """
    rng = np.random.default_rng(seed=42)

    # IDs uniques garantis (pas de doublons possibles)
    ids = rng.choice(np.arange(100000, 999999), size=n_containers, replace=False)

    df = pd.DataFrame({
        "Container_ID": [f"MSCU{i}" for i in ids],
        "Current_Segment": rng.choice(SEGMENTS[:-1], n_containers),
        "Destination": DESTINATION,
        "Base_Transit_Hours": rng.integers(36, 72, n_containers),
        "Congestion_Delay_Hours": rng.choice(
            [0, 4, 12, 26, 48], n_containers, p=[0.4, 0.3, 0.15, 0.10, 0.05]
        ),
        "Risk_Score": rng.uniform(0, 100, n_containers),
    })

    # Feature engineering : ETA dynamique + catégorie de risque
    df["Dynamic_ETA_Hours"] = df["Base_Transit_Hours"] + df["Congestion_Delay_Hours"]
    df["Risk_Category"] = df["Risk_Score"].apply(classify_risk)

    return df


def get_data_sources_status() -> pd.DataFrame:
    """Statut (simulé) des connecteurs de données tiers."""
    sources = [
        {"Source": "DP World / Djibouti Ports API", "Type": "REST API (JSON)",
         "Statut": "Opérationnel", "Latence": "45ms", "Fiabilité": "99.8%"},
        {"Source": "ASYCUDA / Sydonia (Douanes)", "Type": "SOAP/XML Protocol",
         "Statut": "Opérationnel", "Latence": "120ms", "Fiabilité": "94.2%"},
        {"Source": "EDR Railway (Données Trains)", "Type": "MQTT Stream",
         "Statut": "Maintenance Planifiée", "Latence": "--", "Fiabilité": "89.0%"},
        {"Source": "GPS Flottes Transporteurs Privés", "Type": "Webhooks / GeoJSON",
         "Statut": "Opérationnel", "Latence": "12ms", "Fiabilité": "97.5%"},
    ]
    return pd.DataFrame(sources)


@st.cache_data
def get_daily_ingestion_volumes(days: int = 15) -> pd.DataFrame:
    """Volumes quotidiens (simulés) de données nettoyées injectées dans le modèle."""
    rng = np.random.default_rng(seed=7)
    return pd.DataFrame(
        rng.integers(1000, 5000, size=(days, 3)),
        columns=["Événements Douaniers", "Positions Télématiques", "Manifestes Maritimes"],
    )
