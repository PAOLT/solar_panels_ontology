# Fabric notebook source

# METADATA ********************

# META {
# META   "dependencies": {
# META     "lakehouse": {
# META       "default_lakehouse": "ba57e7db-8d53-44fe-ad5f-cbca3ac563a6",
# META       "default_lakehouse_name": "solar_panels_data",
# META       "default_lakehouse_workspace_id": "5256abf3-7843-419c-a24a-ce53d70bfa66",
# META       "known_lakehouses": [
# META         {
# META           "id": "ba57e7db-8d53-44fe-ad5f-cbca3ac563a6"
# META         }
# META       ]
# META     }
# META   }
# META }

# CELL ********************

import json
from functools import reduce
from operator import or_

import notebookutils
from pyspark.sql import functions as F

TABLE_KEYS = {
    "work_order_procedures": ["WorkOrderLink", "ProcedureLink"],
    "work_order_parts_usage": ["WorkOrderRef", "PartRef"],
    "site_inventory": ["LocationTag", "StockItemSKU"],
    "technician_certifications": ["TechnicianRef", "CertificationRef"],
    "session_attendance": ["AttendeeNum", "CourseRef"],
}
KEY_COLUMN = "ontology_entity_key"
CATALOG = "`solar_panels`.`solar_panels_data`.`dbo`"
OUTPUT = "Files/ontology_extension_20261204/source_metadata.json"
report = {"keyPreparation": {}, "tables": {}}
before_versions = {}

for table, keys in TABLE_KEYS.items():
    qualified = f"{CATALOG}.`{table}`"
    df = spark.table(qualified)
    if not set(keys).issubset(df.columns):
        raise ValueError(f"{table}: composite primary-key columns are missing")
    if df.filter(reduce(or_, [F.col(c).isNull() for c in keys])).limit(1).count():
        raise ValueError(f"{table}: composite primary key contains nulls")
    if df.groupBy(*keys).count().filter("count > 1").limit(1).count():
        raise ValueError(f"{table}: composite primary key is not unique")
    if KEY_COLUMN in df.columns:
        if df.schema[KEY_COLUMN].dataType.simpleString() != "string":
            raise ValueError(f"{table}: existing surrogate-key column is not string")
        expected = F.to_json(F.array(*[F.col(c).cast("string") for c in keys]))
        if df.filter(F.col(KEY_COLUMN).isNotNull() & (F.col(KEY_COLUMN) != expected)).limit(1).count():
            raise ValueError(f"{table}: existing surrogate key does not match its composite key")
    version = spark.sql(f"DESCRIBE HISTORY {qualified} LIMIT 1").first()["version"]
    before_versions[table] = version

for table, keys in TABLE_KEYS.items():
    qualified = f"{CATALOG}.`{table}`"
    version = before_versions[table]
    original = spark.sql(f"SELECT * FROM {qualified} VERSION AS OF {version}")
    original_columns = [c for c in original.columns if c != KEY_COLUMN]
    if KEY_COLUMN not in spark.table(qualified).columns:
        spark.sql(f"ALTER TABLE {qualified} ADD COLUMNS (`{KEY_COLUMN}` STRING)")
    expression = "to_json(array(" + ", ".join(f"CAST(`{c}` AS STRING)" for c in keys) + "))"
    spark.sql(
        f"UPDATE {qualified} SET `{KEY_COLUMN}` = {expression} "
        f"WHERE `{KEY_COLUMN}` IS NULL"
    )
    after = spark.table(qualified)
    projected = after.select(*original_columns)
    original = original.select(*original_columns)
    if original.schema != projected.schema:
        raise ValueError(f"{table}: original column schema changed")
    if original.exceptAll(projected).limit(1).count() or projected.exceptAll(original).limit(1).count():
        raise ValueError(f"{table}: original column values changed")
    expected = F.to_json(F.array(*[F.col(c).cast("string") for c in keys]))
    if after.filter(F.col(KEY_COLUMN).isNull() | (F.col(KEY_COLUMN) != expected)).limit(1).count():
        raise ValueError(f"{table}: surrogate-key validation failed")
    stats = after.agg(F.count("*").alias("rows"), F.countDistinct(KEY_COLUMN).alias("distinctKeys")).first()
    if stats["rows"] != stats["distinctKeys"]:
        raise ValueError(f"{table}: surrogate keys are not unique")
    report["keyPreparation"][table] = {
        "sourceColumns": keys,
        "keyColumn": KEY_COLUMN,
        "encoding": "Spark to_json(array(string(key1), string(key2)))",
        "rows": stats["rows"],
        "distinctKeys": stats["distinctKeys"],
        "beforeVersion": version,
        "afterVersion": spark.sql(f"DESCRIBE HISTORY {qualified} LIMIT 1").first()["version"],
        "originalDataUnchanged": True,
    }

for entry in spark.sql(f"SHOW TABLES IN {CATALOG}").collect():
    table = entry["tableName"]
    if entry["isTemporary"]:
        continue
    qualified = f"{CATALOG}.`{table}`"
    detail = spark.sql(f"DESCRIBE DETAIL {qualified}").first().asDict()
    report["tables"][table] = {
        "schema": json.loads(spark.table(qualified).schema.json()),
        "format": detail["format"],
        "properties": detail["properties"],
        "location": detail["location"],
    }

notebookutils.fs.mkdirs("Files/ontology_extension_20261204")
notebookutils.fs.put(OUTPUT, json.dumps(report, ensure_ascii=True), True)
print(json.dumps(report["keyPreparation"], ensure_ascii=True))
notebookutils.notebook.exit(OUTPUT)

