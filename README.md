# lakehouse-economie-maroc
# 🇲🇦 Lakehouse Économique — Maroc & Voisins

Un lakehouse moderne (architecture **Bronze / Silver / Gold**) construit avec **Databricks + PySpark**, sur des données économiques réelles de la Banque mondiale, comparant le Maroc à ses voisins africains et européens.

Projet réalisé dans le cadre de la construction d'un portfolio Data Engineering, pour appliquer concrètement les concepts d'architecture lakehouse moderne.

---

## 🏗️ Architecture

```
World Bank API (JSON)
        │
        ▼
 🥉 BRONZE   → données brutes, telles quelles + métadonnées d'ingestion
        │
        ▼
 🥈 SILVER   → JSON parsé, typé, dédupliqué, filtré sur les 7 pays ciblés
        │
        ▼
 🥇 GOLD     → métriques agrégées, prêtes pour l'analyse et la visualisation
        │
        ▼
 📊 Dashboard Streamlit + Plotly
```

Chaque couche est un notebook distinct, persisté en table **Delta Lake**, pour refléter un vrai pipeline de production où chaque étape peut être rejouée indépendamment.

---

## 📊 Données

- **Source** : [World Bank Open Data API](https://data.worldbank.org/)
- **Indicateurs** :
  - `NY.GDP.MKTP.CD` — PIB (US$ courants)
  - `NY.GDP.MKTP.KD.ZG` — Croissance du PIB (% annuel)
  - `FP.CPI.TOTL.ZG` — Inflation, prix à la consommation (% annuel)
- **Pays** : Maroc, Algérie, Tunisie, Mauritanie, Espagne, Portugal, France
- **Période** : 2000–2023

---

## 🛠️ Stack technique

| Catégorie | Outils |
|---|---|
| Traitement des données | PySpark, Delta Lake |
| Plateforme | Databricks Free Edition (compute serverless) |
| Visualisation | Streamlit, Plotly |
| Langage | Python |
| Versioning | Git / GitHub |

---

## 📁 Structure du repo

```
lakehouse-economie-maroc/
├── notebooks/
│   ├── 01_bronze_ingestion.py    # Ingestion brute depuis l'API World Bank
│   ├── 02_silver_cleaning.py     # Parsing JSON, typage, nettoyage
│   └── 03_gold_aggregation.py    # Agrégations et métriques de comparaison
├── data/
│   ├── economy_by_country_year.csv
│   └── morocco_vs_neighbors.csv
├── screenshots/
│   ├── pib_evolution.png
│   ├── ecart_croissance.png
│   └── classement_pib.png
├── app.py                        # Dashboard Streamlit
├── requirements.txt
└── README.md
```

---

## 🥉 Bronze — Ingestion brute

Appel direct à l'API World Bank pour les 3 indicateurs et les 7 pays ciblés. Les données sont stockées **sans transformation**, avec des métadonnées de traçabilité (date d'ingestion, source), dans `bronze.economy_row`. Cette philosophie "on ne transforme rien" permet de rejouer tout le pipeline si la logique de nettoyage évolue, sans refaire d'appel API.

## 🥈 Silver — Nettoyage et structuration

Le JSON brut est parsé (schéma déduit avec `schema_of_json`), les champs sont extraits en colonnes typées (`country_name`, `year` en entier, `value` en double), et les données sont vérifiées : aucune valeur manquante, aucun doublon, et uniquement les 7 pays ciblés (les agrégats régionaux renvoyés par l'API, comme *"Africa Eastern and Southern"*, sont exclus). Résultat : `silver.economy_clean`.

## 🥇 Gold — Métriques métier

Les données sont pivotées (une ligne par pays/année, un indicateur par colonne) puis utilisées pour calculer une table de comparaison : le Maroc face à la **moyenne** de ses 6 voisins, avec des écarts calculés (`gdp_growth_gap`, `inflation_gap`). Résultat : `gold.economy_by_country_year` et `gold.morocco_vs_neighbors`.

---

## 📈 Visualisations

### Évolution du PIB par pays (échelle logarithmique)
![Évolution du PIB](screenshots/pib_evolution.png)

### Écart de croissance : Maroc vs moyenne des voisins
![Écart de croissance](screenshots/ecart_croissance.png)

### Classement par PIB (dernière année disponible)
![Classement PIB](screenshots/classement_pib.png)

---

## 🔍 Quelques observations

- Le Maroc a surperformé la moyenne de ses voisins sur plusieurs années clés (2001, 2008-2009, 2011-2013, 2021).
- Le choc de 2020 (COVID) a touché le Maroc et ses voisins de façon comparable (-7.2% vs -6.8% en moyenne régionale).
- 2022 a été une année plus difficile pour le Maroc relativement à ses voisins (-3.06 points d'écart de croissance).

---

## ⚠️ Limites connues

La moyenne des voisins mélange des économies de tailles très différentes (la France et l'Espagne pèsent bien plus lourd que la Mauritanie ou la Tunisie dans un calcul de moyenne simple). Une amélioration possible serait de pondérer cette moyenne, ou de segmenter les comparaisons par groupe économique plutôt que par simple proximité géographique.

---

## 🚀 Reproduire ce projet

### 1. Pipeline Databricks
1. Créer un compte [Databricks Free Edition](https://www.databricks.com/)
2. Importer les notebooks du dossier `notebooks/`
3. Exécuter dans l'ordre : `01_bronze_ingestion` → `02_silver_cleaning` → `03_gold_aggregation`

### 2. Dashboard local
```bash
python -m venv venv
venv\Scripts\activate       # Windows
pip install -r requirements.txt
streamlit run app.py
```
Les tables Gold doivent être exportées en CSV depuis Databricks vers le dossier `data/` avant de lancer le dashboard.

---

## 🔮 Pistes d'amélioration

- Orchestration automatique du pipeline (Databricks Jobs planifiés)
- Tests de qualité de données automatisés
- Ajout d'indicateurs supplémentaires (population, PIB par habitant)

---

## 👩‍💻 Auteure

**Manal Azizi** — Étudiante en construction d'un portfolio Data Engineering & AI Engineering.