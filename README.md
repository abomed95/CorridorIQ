# 🏗️ CorridorIQ — Predictive Logistics Platform

Plateforme de logistique prédictive pour le corridor **Djibouti 🇩🇯 → Éthiopie 🇪🇹**.
Suivi des conteneurs, calcul d'ETA dynamique et Indice de Friction du corridor.

**Fondateur :** AMD digital — `Version MVP 1.1`

## 🚀 Lancement

```bash
# Avec Anaconda (recommandé)
conda create -n corridoriq python=3.10 -y
conda activate corridoriq
pip install -r requirements.txt
streamlit run app.py
```

L'application s'ouvre sur http://localhost:8501

## ✅ Tests

Le moteur d'inférence (`modules/inference.py`) est du Python pur, testé sans Streamlit :

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Les tests sont exécutés automatiquement à chaque push par GitHub Actions
(`.github/workflows/ci.yml`).

## 📁 Architecture

```
CorridorIQ/
├── app.py                    # Point d'entrée : orchestration et mise en page
├── modules/
│   ├── ingestion.py          # Données (mock aujourd'hui, vraies API demain)
│   ├── inference.py          # Logique métier pure — testable sans Streamlit
│   └── ui_components.py      # Composants visuels réutilisables (jauge, badges…)
├── tests/
│   └── test_inference.py     # Suite pytest du moteur d'inférence (22 tests)
├── .streamlit/config.toml    # Thème graphique natif
├── requirements.txt          # Dépendances de l'application
├── requirements-dev.txt      # Dépendances de développement (pytest)
└── README.md
```

## 🧩 Modules de la plateforme

| Module | Description |
|---|---|
| 🎛️ Control Tower | KPIs, distribution des risques par segment, table filtrable |
| 🧠 Inference Engine | ETA dynamique + Indice de Friction selon paramètres du fret |
| 🔌 Data Ingestion | Statut des connecteurs (DP World, ASYCUDA, EDR Railway, GPS) |

## 🔮 Roadmap technique

- [ ] Connecter les vraies API dans `modules/ingestion.py` (le schéma de colonnes est déjà défini)
- [ ] Remplacer les règles de `modules/inference.py` par un modèle ML entraîné sur l'historique
- [x] Ajouter des tests : `pytest` sur `inference.py` (aucune dépendance Streamlit) — ✅ fait, voir `tests/`
- [ ] Alertes réelles WhatsApp/SMS (Twilio)
