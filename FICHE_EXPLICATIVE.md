# 📘 Fiche Explicative — CorridorIQ v1.1

> Plateforme de logistique prédictive pour le corridor **Djibouti 🇩🇯 → Éthiopie 🇪🇹**
> Document rédigé pour comprendre le projet, son architecture et les améliorations apportées.

---

## 1. C'est quoi, CorridorIQ ?

CorridorIQ est une application web (construite avec **Streamlit**, un framework Python)
destinée aux transitaires, importateurs et logisticiens qui font transiter des
conteneurs entre le port de Djibouti et Addis-Abeba.

Elle répond à trois questions concrètes :

| Question métier | Écran qui y répond |
|---|---|
| « Où en sont mes conteneurs, lesquels sont en danger ? » | 🎛️ **Control Tower** |
| « Si j'expédie maintenant, quand est-ce que ça arrive ? » | 🧠 **Inference Engine** |
| « Les données qui alimentent tout ça sont-elles fiables ? » | 🔌 **Data Ingestion** |

---

## 2. Comment le code est organisé (et pourquoi)

```
CorridorIQ/
├── app.py                    # Le "chef d'orchestre" : mise en page des 3 écrans
├── modules/
│   ├── ingestion.py          # LES DONNÉES : simulées pour le MVP, vraies API demain
│   ├── inference.py          # LE CERVEAU : calculs métier purs, sans interface
│   └── ui_components.py      # LE VISUEL : jauge, badges, graphiques réutilisables
├── tests/
│   └── test_inference.py     # 22 tests automatiques du cerveau
├── .streamlit/config.toml    # Thème graphique
├── requirements.txt          # Dépendances de l'application
└── requirements-dev.txt      # Dépendances de développement (pytest)
```

**Le principe clé : la séparation des responsabilités.**

- `inference.py` ne connaît **pas** Streamlit. C'est du Python pur : on lui donne
  des paramètres (mode de transport, file d'attente, météo), il rend une prédiction.
  Conséquence : on peut le tester automatiquement, et demain le brancher sur une
  API FastAPI ou remplacer ses règles par un vrai modèle ML **sans toucher à l'interface**.
- `ingestion.py` génère aujourd'hui des données simulées, mais son "contrat" (les
  colonnes du tableau retourné) est figé : quand les vraies API (DP World, ASYCUDA,
  EDR Railway) seront branchées, seul le corps de ce fichier changera.
- `ui_components.py` centralise le visuel : si on change une couleur ou la jauge,
  on ne le fait qu'à un seul endroit.

---

## 3. Comment fonctionne le moteur de prédiction

Le calcul de l'ETA (heure d'arrivée estimée) suit 4 étapes, dans `modules/inference.py` :

1. **ETA de base** selon le vecteur de transport :
   - Ferroviaire (EDR Railway) : **42 h**
   - Routier (camions) : **58 h**

2. **Retards additionnels** selon les conditions :
   | Condition | Retard ajouté |
   |---|---|
   | File > 100 camions à Galafi | +18 h |
   | File > 50 camions | +8 h |
   | Inondation / route dégradée | +24 h |
   | Tempête de sable | +6 h |

3. **Indice de Friction (0–100)** : le retard total est normalisé sur un maximum
   modélisé de 48 h, plus une composante continue liée à la file d'attente
   (pour que le score réagisse finement au curseur). Le calcul est **100 %
   déterministe** : mêmes entrées → même résultat (pas d'aléatoire qui ferait
   fluctuer le risque sans raison).

4. **Catégorie + recommandation** :
   - Score > 70 → 🔴 **High Risk** → réallouer sur le rail / retarder le Gate Out
   - Score > 35 → 🟡 **Medium Risk** → alerter les équipes de dépotage à Addis
   - Sinon → 🟢 **Low Risk** → flux nominal

---

## 4. Les améliorations apportées dans cette version

### 🐛 Correction : seuils de risque incohérents entre les écrans

**Le problème.** Le Control Tower (via `ingestion.py`) classait les risques avec les
seuils **75/40**, tandis que le moteur d'inférence utilisait **70/35**. Un conteneur
avec un score de 72 apparaissait donc :
- 🔴 « High Risk » sur l'écran de prédiction,
- 🟡 « Medium Risk » sur le Control Tower.

Pour un client, ce genre d'incohérence détruit la confiance dans l'outil.

**La solution.** Les seuils et la fonction de classification `classify_risk()` sont
désormais définis **une seule fois**, dans `inference.py` (le module métier), et
importés par `ingestion.py`. Une seule source de vérité → impossible que les deux
écrans divergent à nouveau.

### ✅ Ajout : 22 tests automatiques (`pytest`)

C'était le premier point de la roadmap du README. La suite `tests/test_inference.py`
vérifie notamment :
- les ETA de base rail/route ;
- les **seuils exacts** de déclenchement des retards (50/51 camions, 100/101…) ;
- le cumul des retards (file critique + inondation) ;
- que le score reste borné entre 0 et 100 même dans le pire scénario ;
- le **déterminisme** du modèle (mêmes entrées = même sortie) ;
- la cohérence entre la catégorie prédite et `classify_risk()`.

Résultat : **22/22 tests passent**. Ces tests servent de filet de sécurité : le jour
où les règles seront remplacées par un modèle ML, on saura immédiatement si le
comportement attendu est cassé.

### ⚙️ Ajout : intégration continue (GitHub Actions)

Le fichier `.github/workflows/ci.yml` exécute automatiquement la suite
de tests **à chaque push** sur le dépôt. Si un changement
casse le moteur, GitHub l'affiche en rouge avant même le déploiement.

---

## 5. Lancer le projet

```bash
# 1. Installer les dépendances
pip install -r requirements.txt

# 2. Lancer l'application (s'ouvre sur http://localhost:8501)
streamlit run app.py

# 3. Lancer les tests
pip install -r requirements-dev.txt
pytest tests/ -v
```

---

## 6. Prochaines étapes (roadmap)

- [ ] Brancher les vraies API dans `modules/ingestion.py` (le schéma de colonnes est prêt)
- [ ] Remplacer les règles de `modules/inference.py` par un modèle ML entraîné sur l'historique
- [x] ~~Ajouter des tests pytest~~ ✅ fait dans cette version
- [ ] Alertes réelles WhatsApp/SMS via Twilio
