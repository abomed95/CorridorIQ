"""
CorridorIQ - Moteur d'inférence
===============================
Logique métier PURE : aucun import Streamlit ici.
-> Testable avec pytest, réutilisable dans une future API FastAPI,
   et remplaçable par un vrai modèle ML (scikit-learn, XGBoost...)
   sans toucher à l'interface.
"""

from dataclasses import dataclass

# --- Paramètres du modèle (facilement ajustables / futurs hyperparamètres) ---
BASE_ETA_RAIL_HOURS = 42
BASE_ETA_ROAD_HOURS = 58

BORDER_QUEUE_CRITICAL = 100   # camions
BORDER_QUEUE_WARNING = 50
DELAY_QUEUE_CRITICAL = 18     # heures
DELAY_QUEUE_WARNING = 8

DELAY_FLOOD = 24
DELAY_SANDSTORM = 6

MAX_MODELED_DELAY = 48        # heures, pour normaliser le score sur 100

RISK_THRESHOLD_HIGH = 70
RISK_THRESHOLD_MEDIUM = 35

# --- Catégories de risque (source unique de vérité pour toute l'app) ---
RISK_HIGH = "High Risk"
RISK_MEDIUM = "Medium Risk"
RISK_LOW = "Low Risk"


def classify_risk(score: float) -> str:
    """
    Classifie un score 0-100 en catégorie de risque.

    Utilisée à la fois par le moteur d'inférence (predict_eta) et par
    l'ingestion des données du Control Tower : les deux écrans partagent
    ainsi exactement les mêmes seuils. Avant cette centralisation,
    ingestion.py utilisait 75/40 et inference.py 70/35 -> un même score
    (ex. 72) était "High Risk" sur un écran et "Medium Risk" sur l'autre.
    """
    if score > RISK_THRESHOLD_HIGH:
        return RISK_HIGH
    elif score > RISK_THRESHOLD_MEDIUM:
        return RISK_MEDIUM
    return RISK_LOW


@dataclass
class Prediction:
    """Résultat structuré d'une inférence CorridorIQ."""
    base_eta_hours: int
    delay_hours: int
    final_eta_hours: int
    risk_score: int
    risk_category: str
    recommendation: str

    @property
    def final_eta_days(self) -> float:
        return round(self.final_eta_hours / 24, 1)


def predict_eta(
    transport_mode: str,
    border_queue: int,
    weather_condition: str,
) -> Prediction:
    """
    Calcule l'ETA dynamique et l'Indice de Friction du corridor.

    CORRECTION IMPORTANTE vs version précédente :
    L'ancien code ajoutait np.random.randint(5, 15) au score, ce qui
    faisait CHANGER le score à chaque interaction avec l'interface,
    même sans modifier les paramètres. Un client verrait le risque
    fluctuer sans raison -> perte de confiance dans l'outil.
    Le modèle est maintenant 100% déterministe : mêmes entrées = même sortie.
    """
    # 1. ETA de base selon le vecteur de transport
    is_rail = "Ferroviaire" in transport_mode
    base_eta = BASE_ETA_RAIL_HOURS if is_rail else BASE_ETA_ROAD_HOURS

    # 2. Retards liés aux variables exogènes
    delay = 0
    if border_queue > BORDER_QUEUE_CRITICAL:
        delay += DELAY_QUEUE_CRITICAL
    elif border_queue > BORDER_QUEUE_WARNING:
        delay += DELAY_QUEUE_WARNING

    if "Inondation" in weather_condition:
        delay += DELAY_FLOOD
    elif "Tempête" in weather_condition:
        delay += DELAY_SANDSTORM

    final_eta = base_eta + delay

    # 3. Indice de Friction (0-100), déterministe.
    #    Le facteur file d'attente ajoute une composante continue (0-10 pts)
    #    pour que le score réagisse finement au slider.
    queue_pressure = min(10, border_queue / 20)
    risk_score = min(100, int((delay / MAX_MODELED_DELAY) * 100 + queue_pressure))

    # 4. Catégorie + recommandation actionnable
    category = classify_risk(risk_score)
    if category == RISK_HIGH:
        recommendation = (
            "🚨 **Action Requise :** Retard critique détecté à Galafi. "
            "Réallouer le conteneur sur le prochain convoi ferroviaire EDR "
            "ou retarder le Gate Out pour éviter les frais de stockage au "
            "port sec de Mojo."
        )
    elif category == RISK_MEDIUM:
        recommendation = (
            "⚠️ **Avertissement :** Ralentissement mineur sur l'axe. "
            "Alerter les équipes de dépotage à Addis-Abeba pour réajuster "
            "les plannings d'équipes de nuit."
        )
    else:
        recommendation = (
            "✅ **Flux Nominal :** Aucune anomalie détectée sur le corridor. "
            "Trajet fluide."
        )

    return Prediction(
        base_eta_hours=base_eta,
        delay_hours=delay,
        final_eta_hours=final_eta,
        risk_score=risk_score,
        risk_category=category,
        recommendation=recommendation,
    )
