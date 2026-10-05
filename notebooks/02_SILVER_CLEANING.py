# Databricks notebook source
df_bronze=spark.table("bronze.economy_row")

# COMMAND ----------

from pyspark.sql.types import(
 StructType, StructField, StringType, DoubleType)

# COMMAND ----------

record_schema = StructType([

    StructField("indicator", StructType([
        StructField("id", StringType(), True),
        StructField("value", StringType(), True)
    ]), True),

    StructField("country", StructType([
        StructField("id", StringType(), True),
        StructField("value", StringType(), True)
    ]), True),

    StructField("countryiso3code", StringType(), True),

    StructField("date", StringType(), True),

    StructField("value", DoubleType(), True),

    StructField("obs_status", StringType(), True),

    StructField("decimal", DoubleType(), True)

])

# COMMAND ----------

from pyspark.sql.functions import from_json, col

# COMMAND ----------

df_parsed=df_bronze.withColumn(
    "parsed",
    from_json(col("raw_record"), record_schema))


# COMMAND ----------

df_parsed.printSchema()

# COMMAND ----------

from pyspark.sql.functions import schema_of_json, lit

# COMMAND ----------

#methode 2 demandes à Spark de deviner sa structure et les types des champs.au lieu de donner comment la structure est elle

sample_json=df_bronze.select("raw_record").limit(1).collect()[0]["raw_record"]#Récupérer un JSON depuis df_bronze on prend seulement une ligne pour test
#Récupérer un JSON depuis df_bronze
sample_str=df_bronze.select("raw_record").limit(1).collect()[0]["raw_record"]
print(sample_str)
inferred_schema=spark.range(1).select(schema_of_json(lit(sample_str))).collect()[0][0]
#Donne cette chaîne JSON à Spark et demande-lui : "Quel serait le schema de ce JSON
print(inferred_schema)



# COMMAND ----------

df_silver=df_parsed.select(
    col("parsed.country.value").alias("country_name"),
    col("parsed.countryiso3code").alias("country_code"),
    col("parsed.indicator.id").alias("indicator_code"),
    col("parsed.indicator.value").alias("indicator_name"),
    col("parsed.date").cast("int").alias("year"),
    col("parsed.value").alias("value"),
    col("ingestion_timestamp"),
    col("source")
)

# COMMAND ----------

df_silver.printSchema()

# COMMAND ----------

df_silver.filter(col("value").isNull()).count()

# COMMAND ----------

df_silver.select("country_name","country_code").distinct().show(20,truncate=False)

# COMMAND ----------

print(df_silver.count())
print(df_silver.dropDuplicates().count())

# COMMAND ----------

df_silver.write.format("delta").mode("overwrite").saveAsTable("silver.economy_clean")

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM silver.economy_clean LIMIT 10;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT country_code,indicator_code, COUNT(*) AS number_of_rows
# MAGIC FROM silver.economy_clean
# MAGIC GROUP BY country_code, indicator_code
# MAGIC ORDER BY country_code, indicator_code