import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Lakehouse Économie Maroc", layout="wide")

# Thème Plotly épuré, cohérent sur tous les graphiques
PLOTLY_TEMPLATE = "plotly_white"
COLOR_SEQUENCE = px.colors.qualitative.Set2

st.title("🇲🇦 Lakehouse Économique — Maroc & Voisins")
st.caption("Pipeline Bronze → Silver → Gold construit avec Databricks + PySpark | Source : World Bank Open Data")


@st.cache_data
def load_data():
    df_countries = pd.read_csv("data/economy_by_country_year.csv")
    df_comparison = pd.read_csv("data/morocco_vs_neighbors.csv")
    # Tri indispensable : Plotly relie les points dans l'ordre du DataFrame,
    # pas dans l'ordre des années. Sans ce tri, les courbes zigzaguent.
    df_countries = df_countries.sort_values(["country_name", "year"])
    df_comparison = df_comparison.sort_values("year")
    return df_countries, df_comparison


df_countries, df_comparison = load_data()

# --- Graphique 1 : évolution du PIB par pays (échelle log) ---
st.header("Évolution du PIB par pays")
st.caption("Échelle logarithmique : les économies vont de ~10 Md$ à ~3 000 Md$, "
            "une échelle linéaire écraserait les plus petites.")

fig_gdp = px.line(
    df_countries,
    x="year",
    y="gdp_usd",
    color="country_name",
    log_y=True,
    template=PLOTLY_TEMPLATE,
    color_discrete_sequence=COLOR_SEQUENCE,
    labels={"gdp_usd": "PIB (US$, échelle log)", "year": "Année", "country_name": "Pays"}
)
fig_gdp.update_traces(line=dict(width=2.5), hovertemplate="%{y:$.3s}<extra></extra>")
fig_gdp.update_layout(legend_title_text="Pays", hovermode="x unified")
st.plotly_chart(fig_gdp, use_container_width=True)

# --- Graphique 2 : écart de croissance Maroc vs voisins ---
st.header("Écart de croissance : Maroc vs moyenne des voisins")
df_comparison["Performance"] = df_comparison["gdp_growth_gap"].apply(
    lambda x: "Au-dessus de la moyenne" if x > 0 else "En-dessous de la moyenne"
)
fig_gap = px.bar(
    df_comparison,
    x="year",
    y="gdp_growth_gap",
    color="Performance",
    template=PLOTLY_TEMPLATE,
    color_discrete_map={
        "Au-dessus de la moyenne": "#2E8B57",
        "En-dessous de la moyenne": "#C0392B"
    },
    labels={"gdp_growth_gap": "Écart (points de %)", "year": "Année"}
)
fig_gap.update_layout(legend_title_text="")
st.plotly_chart(fig_gap, use_container_width=True)

# --- Graphique 3 : classement par PIB, dernière année disponible ---
st.header("Classement par PIB (dernière année disponible)")
latest_year = df_countries["year"].max()
df_latest = df_countries[df_countries["year"] == latest_year].sort_values("gdp_usd", ascending=True)

fig_rank = px.bar(
    df_latest,
    x="gdp_usd",
    y="country_name",
    orientation="h",
    template=PLOTLY_TEMPLATE,
    color="gdp_usd",
    color_continuous_scale="Teal",
    labels={"gdp_usd": "PIB (US$)", "country_name": ""}
)
fig_rank.update_traces(hovertemplate="%{x:$.3s}<extra></extra>")
fig_rank.update_layout(coloraxis_showscale=False)
st.plotly_chart(fig_rank, use_container_width=True)

st.caption(f"Données jusqu'en {latest_year}")