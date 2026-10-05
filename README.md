# 🇲🇦 Lakehouse Économique — Maroc & Voisins

[![Databricks](https://img.shields.io/badge/Databricks-FF3621?style=flat&logo=databricks&logoColor=white)](https://databricks.com)
[![PySpark](https://img.shields.io/badge/PySpark-E25A1C?style=flat&logo=apachespark&logoColor=white)](https://spark.apache.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat&logo=streamlit&logoColor=white)](https://streamlit.io)

Un lakehouse moderne (architecture **Bronze / Silver / Gold**) construit avec **Databricks + PySpark**, sur des données économiques réelles de la Banque mondiale, comparant le Maroc à ses voisins africains et européens.

Projet réalisé dans le cadre de la construction d'un portfolio Data Engineering, pour appliquer concrètement les concepts d'architecture lakehouse moderne sur un cas d'usage réel.

## Table des matières

- [Architecture](#️-architecture)
- [Données](#-données)
- [Stack technique](#️-stack-technique)
- [Structure du repo](#-structure-du-repo)
- [Détail des couches](#-détail-des-couches)
- [Visualisations](#-visualisations)
- [Observations](#-quelques-observations)
- [Limites connues](#️-limites-connues)
- [Reproduire ce projet](#-reproduire-ce-projet)
- [Pistes d'amélioration](#-pistes-damélioration)

---

##  Architecture

```
World Bank API (JSON)
        │
        ▼
 BRONZE   bronze.economy_row
             données brutes, telles quelles + métadonnées d'ingestion
        │
        ▼
 SILVER   silver.economy_clean
             JSON parsé, typé, dédupliqué, filtré sur les 7 pays ciblés
        │
        ▼
GOLD     gold.economy_indicators + gold.morocco_vs_neighbors
             métriques agrégées, prêtes pour l'analyse
        │
        ▼
 Dashboard Streamlit + Plotly
```

Chaque couche est un notebook distinct, persisté en table **Delta Lake**. Cette séparation reflète un vrai pipeline de production : chaque étape peut être rejouée indépendamment, sans dépendre de l'exécution complète du pipeline.

---

##  Données

- **Source** : [World Bank Open Data API](https://data.worldbank.org/)
- **Indicateurs** :
  | Code | Description |
  |---|---|
  | `NY.GDP.MKTP.CD` | PIB (US$ courants) |
  | `NY.GDP.MKTP.KD.ZG` | Croissance du PIB (% annuel) |
  | `FP.CPI.TOTL.ZG` | Inflation, prix à la consommation (% annuel) |
- **Pays** : Maroc, Algérie, Tunisie, Mauritanie, Espagne, Portugal, France
- **Période** : 2000–2023

---

##  Stack technique

| Catégorie | Outils |
|---|---|
| Traitement des données | PySpark, Delta Lake |
| Plateforme | Databricks Free Edition (compute serverless) |
| Visualisation | Streamlit, Plotly |
| Langage | Python |
| Versioning | Git / GitHub |

---

##  Structure du repo

```
lakehouse-economie-maroc/
├── notebooks/
│   ├── 01_bronze_ingestion.py    # Ingestion brute depuis l'API World Bank
│   ├── 02_silver_cleaning.py     # Parsing JSON, typage, nettoyage
│   └── 03_gold_business.py       # Agrégations et métriques de comparaison
├── data/
│   ├── economy_by_country_year.csv
│   └── morocco_vs_neighbors.csv
├── screenshots/
│   ├── pib_evolution.png
│   ├── ecart_croissance.png
│   └── classement_pib.png
├── app.py                        # Dashboard Streamlit
├── requirements.txt
├── .gitignore
└── README.md
```

---

##  Détail des couches

### Bronze — Ingestion brute (`01_bronze_ingestion.py`)

Appel direct à l'API World Bank pour les 3 indicateurs et les 7 pays ciblés (`MAR;DZA;TUN;MRT;ESP;PRT;FRA`). Chaque enregistrement JSON est stocké **sans transformation**, avec des métadonnées de traçabilité (`ingestion_timestamp`, `source`), dans `bronze.economy_row`. Cette philosophie "on ne transforme rien" permet de rejouer tout le pipeline si la logique de nettoyage évolue, sans refaire d'appel API.

### Silver — Nettoyage et structuration (`02_silver_cleaning.py`)

Le schéma du JSON est déduit avec `schema_of_json` (plutôt que codé en dur), puis chaque champ est extrait en colonne typée via `from_json` : `country_name`, `country_code`, `indicator_code`, `year` (entier), `value` (double). Contrôles qualité effectués :
- 0 valeur manquante sur `value`
- Exactement les 7 pays ciblés, aucun agrégat régional parasite (ex: *"Africa Eastern and Southern"*, renvoyé par défaut par l'API)
- 0 doublon

Résultat persisté dans `silver.economy_clean`.

### Gold — Métriques métier (`03_gold_business.py`)

Les données sont pivotées (`.pivot("indicator_code")`) pour passer d'un format long à un format large — une ligne par pays/année, un indicateur par colonne (`gold.economy_indicators`). À partir de là, une table de comparaison est construite : le Maroc face à la **moyenne** de ses 6 voisins, avec des écarts calculés (`gdp_growth_gap`, `inflation_gap`) persistés dans `gold.morocco_vs_neighbors`.

---

##  Visualisations

### Évolution du PIB par pays (échelle logarithmique)
![Évolution du PIB](screenshots/pib_evolution.png)

### Écart de croissance : Maroc vs moyenne des voisins
![Écart de croissance](screenshots/ecart_croissance.png)

### Classement par PIB (dernière année disponible)
![Classement PIB](screenshots/classement_pib.png)

---

##  Quelques observations

- Le Maroc a surperformé la moyenne de ses voisins sur plusieurs années clés (2001, 2008-2009, 2011-2013, 2021).
- Le choc de 2020 (COVID) a touché le Maroc et ses voisins de façon comparable (-7.2 % vs -6.8 % en moyenne régionale).
- 2022 a été une année plus difficile pour le Maroc relativement à ses voisins (-3.06 points d'écart de croissance).

---

##  Limites connues

La moyenne des voisins mélange des économies de tailles très différentes — la France et l'Espagne pèsent bien plus lourd que la Mauritanie ou la Tunisie dans un calcul de moyenne simple, surtout pour le PIB en valeur absolue. Une amélioration possible serait de pondérer cette moyenne, ou de segmenter les comparaisons par groupe économique plutôt que par simple proximité géographique.

---

## Reproduire ce projet

### 1. Pipeline Databricks

1. Créer un compte [Databricks Free Edition](https://www.databricks.com/)
2. Importer les notebooks du dossier `notebooks/`
3. Exécuter dans l'ordre : `01_bronze_ingestion` → `02_silver_cleaning` → `03_gold_business`
4. Exporter les tables Gold en CSV vers le dossier `data/`

### 2. Dashboard local

```bash
python -m venv venv
venv\Scripts\activate       # Windows
pip install -r requirements.txt
streamlit run app.py
```

---

## Pistes d'amélioration

- Orchestration automatique du pipeline (Databricks Jobs planifiés)
- Tests de qualité de données automatisés
- Pondération de la moyenne des pays voisins par poids économique
- Ajout d'indicateurs supplémentaires (population, PIB par habitant)

---

##  Auteure

**Manal Azizi** — Étudiante en Data Engineering & AI Engineering.
[GitHub](https://github.com/ManalAzizi)