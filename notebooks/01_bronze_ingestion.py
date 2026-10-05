# Databricks notebook source
# MAGIC %sql
# MAGIC CREATE SCHEMA IF NOT EXISTS bronze;
# MAGIC CREATE SCHEMA IF NOT EXISTS silver;
# MAGIC CREATE SCHEMA IF NOT EXISTS gold;

# COMMAND ----------

# MAGIC %sql
# MAGIC SHOW SCHEMAS

# COMMAND ----------

import requests
from pyspark.sql import Row
from datetime import datetime
import json




# COMMAND ----------

indicators=["NY.GDP.MKTP.CD" , "NY.GDP.MKTP.KD.ZG", "FP.CPI.TOTL.ZG"]
countries="MAR;DZA;TUN;MRT;ESP;PRT;FRA"

# COMMAND ----------


all_rows=[]
for indicator in indicators:
    url = f"https://api.worldbank.org/v2/country/{countries}/indicator/{indicator}?format=json&per_page=2000&date=2000:2023"
    response=requests.get(url)#Python envoie une requête HTTP.
    response.raise_for_status()#Si l'API a retourné une erreur HTTP, arrête le programme et signale l'erreur
    data=response.json()#observations et metadata
    for record in data[1]:
        all_rows.append(Row(
            raw_record=json.dumps(record),
            #metadonnees
            ingestion_timestamp=datetime.now().isoformat(),
            source="worldbank_api",
            indicator=indicator#tracabilite
    
        ))
  

# COMMAND ----------

print(type(data))
print(len(data))
print(data[0])#"metadata"
print(data[1][0])

# COMMAND ----------

print(response.status_code)
print(data[0])
print(data[1][0])#premiere observation

# COMMAND ----------

df_bronze=spark.createDataFrame(all_rows)#all_rows liste Python

# COMMAND ----------

df_bronze.printSchema()

# COMMAND ----------


df_bronze.write.format("delta").mode("overwrite").saveAsTable("bronze.economy_row")

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT*FROM bronze.economy_row LIMIT 5;

# COMMAND ----------

print(df_bronze.count())

# COMMAND ----------

# MAGIC %sql
# MAGIC SHOW TABLES IN bronze;

# COMMAND ----------

df_bronze=spark.table("bronze.economy_row")