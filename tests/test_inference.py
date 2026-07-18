"""
Tests du moteur d'inférence CorridorIQ (modules/inference.py).

Le module est volontairement pur (aucune dépendance Streamlit), ces tests
tournent donc sans installer l'interface :  pytest corridor_iq/tests
"""

import pytest

from modules import inference
from modules.inference import (
    BASE_ETA_RAIL_HOURS,
    BASE_ETA_ROAD_HOURS,
    DELAY_FLOOD,
    DELAY_QUEUE_CRITICAL,
    DELAY_QUEUE_WARNING,
    DELAY_SANDSTORM,
    RISK_HIGH,
    RISK_LOW,
    RISK_MEDIUM,
    RISK_THRESHOLD_HIGH,
    RISK_THRESHOLD_MEDIUM,
    classify_risk,
    predict_eta,
)

RAIL = "Ferroviaire (EDR Railway)"
ROAD = "Routier (Camions)"
WEATHER_OK = "Standard"
WEATHER_FLOOD = "Inondation / Dégradation Route"
WEATHER_SANDSTORM = "Tempête de sable"


# ------------------------------------------------------------------
# ETA de base selon le vecteur de transport
# ------------------------------------------------------------------
def test_base_eta_rail():
    pred = predict_eta(RAIL, border_queue=10, weather_condition=WEATHER_OK)
    assert pred.base_eta_hours == BASE_ETA_RAIL_HOURS

def test_base_eta_road():
    pred = predict_eta(ROAD, border_queue=10, weather_condition=WEATHER_OK)
    assert pred.base_eta_hours == BASE_ETA_ROAD_HOURS


# ------------------------------------------------------------------
# Retards liés à la file d'attente frontière (seuils exacts)
# ------------------------------------------------------------------
@pytest.mark.parametrize("queue, expected_delay", [
    (10, 0),                                  # trafic fluide
    (inference.BORDER_QUEUE_WARNING, 0),      # seuil warning non franchi (>)
    (inference.BORDER_QUEUE_WARNING + 1, DELAY_QUEUE_WARNING),
    (inference.BORDER_QUEUE_CRITICAL, DELAY_QUEUE_WARNING),
    (inference.BORDER_QUEUE_CRITICAL + 1, DELAY_QUEUE_CRITICAL),
    (200, DELAY_QUEUE_CRITICAL),
])
def test_queue_delay_thresholds(queue, expected_delay):
    pred = predict_eta(ROAD, border_queue=queue, weather_condition=WEATHER_OK)
    assert pred.delay_hours == expected_delay


# ------------------------------------------------------------------
# Retards météo / infrastructure
# ------------------------------------------------------------------
def test_flood_delay():
    pred = predict_eta(ROAD, border_queue=10, weather_condition=WEATHER_FLOOD)
    assert pred.delay_hours == DELAY_FLOOD

def test_sandstorm_delay():
    pred = predict_eta(ROAD, border_queue=10, weather_condition=WEATHER_SANDSTORM)
    assert pred.delay_hours == DELAY_SANDSTORM

def test_delays_cumulate():
    """File critique + inondation : les retards s'additionnent."""
    pred = predict_eta(ROAD, border_queue=150, weather_condition=WEATHER_FLOOD)
    assert pred.delay_hours == DELAY_QUEUE_CRITICAL + DELAY_FLOOD
    assert pred.final_eta_hours == BASE_ETA_ROAD_HOURS + pred.delay_hours


# ------------------------------------------------------------------
# Indice de Friction (score de risque)
# ------------------------------------------------------------------
def test_risk_score_bounds_worst_case():
    """Même dans le pire scénario, le score reste dans [0, 100]."""
    pred = predict_eta(ROAD, border_queue=200, weather_condition=WEATHER_FLOOD)
    assert 0 <= pred.risk_score <= 100

def test_risk_score_zero_when_all_clear():
    pred = predict_eta(RAIL, border_queue=10, weather_condition=WEATHER_OK)
    assert pred.risk_score == 0
    assert pred.risk_category == RISK_LOW

def test_deterministic():
    """Mêmes entrées = même sortie (pas d'aléatoire dans le modèle)."""
    a = predict_eta(ROAD, border_queue=80, weather_condition=WEATHER_SANDSTORM)
    b = predict_eta(ROAD, border_queue=80, weather_condition=WEATHER_SANDSTORM)
    assert a == b


# ------------------------------------------------------------------
# Classification du risque (partagée avec le Control Tower)
# ------------------------------------------------------------------
@pytest.mark.parametrize("score, expected", [
    (0, RISK_LOW),
    (RISK_THRESHOLD_MEDIUM, RISK_LOW),        # seuil strict (>)
    (RISK_THRESHOLD_MEDIUM + 1, RISK_MEDIUM),
    (RISK_THRESHOLD_HIGH, RISK_MEDIUM),
    (RISK_THRESHOLD_HIGH + 1, RISK_HIGH),
    (100, RISK_HIGH),
])
def test_classify_risk_thresholds(score, expected):
    assert classify_risk(score) == expected

def test_predict_category_consistent_with_classify_risk():
    """La catégorie renvoyée par predict_eta suit bien classify_risk."""
    pred = predict_eta(ROAD, border_queue=150, weather_condition=WEATHER_FLOOD)
    assert pred.risk_category == classify_risk(pred.risk_score)


# ------------------------------------------------------------------
# Dataclass Prediction
# ------------------------------------------------------------------
def test_final_eta_days_property():
    pred = predict_eta(RAIL, border_queue=10, weather_condition=WEATHER_OK)
    assert pred.final_eta_days == round(pred.final_eta_hours / 24, 1)
