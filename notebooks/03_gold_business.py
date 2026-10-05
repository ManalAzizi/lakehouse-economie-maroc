# Databricks notebook source
df_silver=spark.table("silver.economy_clean")


# COMMAND ----------

df_wide = df_silver.groupBy("country_name", "country_code", "year") \
    .pivot("indicator_code") \
    .sum("value")

# COMMAND ----------

df_wide=df_wide\
    .withColumnRenamed("NY.GDP.MKTP.CD","gdp_usd")\
    .withColumnRenamed("NY.GDP.MKTP.KD.ZG","gdp_growth_pct")\
    .withColumnRenamed("FP.CPI.TOTL.ZG","inflation_pct")
df_wide.printSchema()
df_wide.show()

# COMMAND ----------

df_wide = df_wide.withColumnRenamed("NY.GDP.MKTP.KD.ZG", "gdp_growth_pct")
df_wide.printSchema()

# COMMAND ----------

df_wide.write\
    .format("delta")\
    .mode("overwrite")\
        .saveAsTable("gold.economy_indicators")

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM gold.economy_indicators LIMIT 10;

# COMMAND ----------

#separer maroc et ses voisins
from pyspark.sql.functions import col

df_morocco = df_wide.filter(col("country_code") == "MAR") \
    .select("year", "gdp_usd", "gdp_growth_pct", "inflation_pct")

df_neighbors = df_wide.filter(col("country_code") != "MAR")

# COMMAND ----------

from pyspark.sql.functions import avg
df_neighbors_avg=df_neighbors.groupBy("year").agg(
    avg("gdp_usd").alias("neighbors_avg_gdp_usd"),
    avg("gdp_growth_pct").alias("neighbors_avg_gdp_growth_pct"),
    avg("inflation_pct").alias("neighbors_avg_inflation_pct")
    )


# COMMAND ----------

df_comparaison=df_morocco.join(df_neighbors_avg, on="year",how="inner")

df_comparaison.orderBy("year").show(30)
display(df_comparaison)

# COMMAND ----------

from pyspark.sql.functions import round as spark_round

df_comparaison = df_comparaison.withColumn(
    "gdp_growth_gap", spark_round(col("gdp_growth_pct") - col("neighbors_avg_gdp_growth_pct"), 2)
).withColumn(
    "inflation_gap", spark_round(col("inflation_pct") - col("neighbors_avg_inflation_pct"), 2)
)

# COMMAND ----------

display(df_comparaison)

# COMMAND ----------

df_comparaison.write.format("delta").mode("overwrite").saveAsTable("gold.morocco_vs_neighbors")

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT year , gdp_growth_pct, neighbors_avg_gdp_growth_pct, gdp_growth_gap, inflation_gap FROM gold.morocco_vs_neighbors
# MAGIC ORDER BY year;