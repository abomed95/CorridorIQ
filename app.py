"""
CorridorIQ - Predictive Logistics Platform
==========================================
Point d'entrée de l'application Streamlit.

Architecture :
    app.py                  -> orchestration / mise en page (ce fichier)
    modules/ingestion.py    -> données (mock aujourd'hui, vraies API demain)
    modules/inference.py    -> logique métier pure (testable, sans Streamlit)
    modules/ui_components.py-> composants visuels réutilisables
    .streamlit/config.toml  -> thème graphique natif Streamlit

Lancement :  streamlit run app.py
"""

import streamlit as st

from modules import ingestion, inference, ui_components as ui

# ------------------------------------------------------------------
# Configuration de la page (doit être le 1er appel Streamlit)
# ------------------------------------------------------------------
st.set_page_config(
    page_title="CorridorIQ - Predictive Logistics Platform",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded",
)

ui.inject_custom_css()
df_corridor = ingestion.load_mock_corridor_data()
menu = ui.render_sidebar()


# ==================================================================
# MODULE 1 : CONTROL TOWER (OVERVIEW)
# ==================================================================
if menu == "🎛️ Control Tower (Overview)":
    st.title("🎛️ Corridor Control Tower")
    st.subheader("Analyse en temps réel et supervision des goulots d'étranglement")

    # --- KPIs calculés depuis les données (plus de valeurs inventées) ---
    high_risk_count = int((df_corridor["Risk_Category"] == "High Risk").sum())
    avg_delay = round(df_corridor["Congestion_Delay_Hours"].mean(), 1)
    blocked = int((df_corridor["Congestion_Delay_Hours"] >= 24).sum())

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Conteneurs suivis", len(df_corridor))
    col2.metric("Alertes Critiques (High Risk)", high_risk_count,
                delta=f"{blocked} bloqués >24h", delta_color="inverse")
    col3.metric("Retard Moyen / Corridor", f"{avg_delay} H")
    col4.metric("Dwell Time Moyen (Doraleh)", "4.2 Jours",
                help="Valeur de démonstration — sera calculée depuis l'API DP World")

    st.markdown("---")

    # --- Graphiques d'aide à la décision ---
    g1, g2 = st.columns(2)
    with g1:
        st.markdown("### 📊 Distribution des conteneurs par Segment et Risque")
        st.plotly_chart(ui.segment_histogram(df_corridor), use_container_width=True)
    with g2:
        st.markdown("### ⏳ Impact de la congestion sur l'ETA (Heures)")
        st.plotly_chart(ui.eta_scatter(df_corridor), use_container_width=True)

    # --- Vue granulaire filtrable ---
    st.markdown("### 🔍 Vue granulaire des anomalies de l'Hinterland")
    risk_filter = st.multiselect(
        "Filtrer par sévérité du risque :",
        ["High Risk", "Medium Risk", "Low Risk"],
        default=["High Risk", "Medium Risk"],
    )
    filtered_df = df_corridor[df_corridor["Risk_Category"].isin(risk_filter)]
    st.dataframe(
        filtered_df[["Container_ID", "Current_Segment", "Congestion_Delay_Hours",
                     "Dynamic_ETA_Hours", "Risk_Category"]]
        .sort_values(by="Congestion_Delay_Hours", ascending=False),
        use_container_width=True,
    )


# ==================================================================
# MODULE 2 : PREDICTIVE INFERENCE ENGINE
# ==================================================================
elif menu == "🧠 Predictive Inference Engine":
    st.title("🧠 Moteur d'Inférence IA (Predictive Core)")
    st.subheader("Simulation et calcul d'ETA Dynamique avant chargement")

    st.markdown(
        "Ce module permet aux grands transitaires et importateurs de soumettre "
        "les paramètres de fret pour évaluer instantanément l'**Indice de "
        "Friction** et d'anticiper les surestaries."
    )

    col_input, col_output = st.columns(2)

    with col_input:
        st.info("📥 Paramètres d'entrée du fret")
        container_id = st.text_input("Identifiant Conteneur / Booking ID", "MSCU882910")
        shipping_line = st.selectbox("Armateur Maritime",
                                     ["Maersk", "MSC", "CMA CGM", "COSCO"])
        origin_terminal = st.selectbox(
            "Terminal de départ (Djibouti)",
            ["Doraleh Container Terminal (DCT)",
             "Doraleh Multipurpose Port (DMP)", "SGTD"],
        )
        transport_mode = st.radio("Vecteur de transport Hinterland",
                                  ["Routier (Camions)", "Ferroviaire (EDR Railway)"])
        border_queue = st.slider(
            "Files d'attente estimées à la frontière Galafi (Nbr Camions)",
            10, 200, 45,
        )
        weather_condition = st.selectbox(
            "Conditions météo / Alertes infrastructure",
            ["Standard", "Inondation / Dégradation Route", "Tempête de sable"],
        )

    with col_output:
        st.success("🔮 Prédictions de l'algorithme CorridorIQ")

        # Toute la logique métier vit dans modules/inference.py
        pred = inference.predict_eta(transport_mode, border_queue, weather_condition)

        badge = ui.risk_badge(pred.risk_category, pred.risk_score)
        st.markdown(f"### Statut du Risque : {badge}", unsafe_allow_html=True)

        st.plotly_chart(ui.risk_gauge(pred.risk_score), use_container_width=True)

        st.markdown(f"**Temps de transit nominal :** {pred.base_eta_hours} heures")
        st.markdown(f"**Retard d'infrastructure prédit :** +{pred.delay_hours} heures")
        st.markdown(
            f"🎯 **ETA Révisé Proactif :** **{pred.final_eta_hours} heures** "
            f"(soit {pred.final_eta_days} jours)"
        )

        st.markdown("---")
        st.markdown("### 📲 Système d'Alerte Automatisé (WhatsApp/SMS B2B)")
        st.info(pred.recommendation)


# ==================================================================
# MODULE 3 : DATA INGESTION PIPELINE
# ==================================================================
elif menu == "🔌 Data Ingestion Pipeline":
    st.title("🔌 Hub d'Interopérabilité (Data Ingestion)")
    st.subheader("Statut de santé et d'intégration des API tiers")

    st.markdown(
        "Pour garantir la robustesse des modèles prédictifs, CorridorIQ unifie "
        "les silos de données de l'écosystème logistique régional."
    )

    st.markdown("### 🖥️ État de connexion des connecteurs asynchrones")
    st.table(ingestion.get_data_sources_status())

    st.markdown("### 📊 Données nettoyées injectées dans le modèle ce jour")
    st.line_chart(ingestion.get_daily_ingestion_volumes())

    st.success(
        "✅ Intégrité des schémas de données : 100% conforme aux modèles "
        "d'inférence de l'architecture CorridorIQ."
    )
