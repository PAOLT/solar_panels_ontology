# Fabric notebook source

# METADATA ********************

# META {
# META   "kernel_info": {
# META     "name": "synapse_pyspark"
# META   },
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

# MARKDOWN ********************

# # Data Loading to Delta

# CELL ********************

import importlib.util
from pyspark.sql.types import StructType
import json


# Dynamically import the helper module stored in Lakehouse Files
module_path = "/lakehouse/default/Files/solar_panel_schemas.py"

spec = importlib.util.spec_from_file_location("solar_panel_schemas", module_path)
solar_panel_schemas = importlib.util.module_from_spec(spec)
spec.loader.exec_module(solar_panel_schemas)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# first round of tablesù
table_names = [
    "plants",
    "plant_record",
    "panel_models",
    "plant_panel_model",
    "BatteryStorageUnits",
    "inverters",
    "inverter_models",
    "environmental_reports",
    "work_orders",
    "compliance_audits",
    "DroneFlightLogs",
    "DroneInspectionFindings",
    "electrical_performance",
    "operational_metrics",
    "mechanical_condition",
    "environmental_conditions",
    "alert"]

# second round of tablesù
table_names = [
    "work_order_updates",
    "work_order_procedures",
    "maintenance_procedures",
    "ClaimAppealDocuments",
    "WarrantyClaimFilings",
    "work_order_parts_usage",
    "spare_parts",
    "asset_manufacturers",
    "SupplyChainShipments",
    "ShipmentTrackingUpdates",
    "site_inventory",
    "technicians",
    "technician_certifications",
    "certifications",
    "training_sessions",
    "session_attendance",
    "SafetyIncidentReports",
    "SafetyCorrectiveActions"
]

csv_files_base = "Files/solar_panel_large"
table_schemas = solar_panel_schemas.table_schemas
verbose = True
do_size_check = True

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

errors = {}

for t in table_names:

    csv_path = f"{csv_files_base}/public_{t}.csv"
    print(f"{csv_path} --> {t}...", end='')

    try:    
        df = spark.read.format("csv").option("header", "true").option("quote", '"').option("escape", '"').schema(table_schemas[t]).load(csv_path)
        df.write.format("delta").mode("overwrite").saveAsTable(t)
        if do_size_check:
            _df = spark.read.table(t)
            assert df.count()==_df.count(), f"Table {t} have the wrong number of records - read {df.count()}, written {_df.count()}"
        print("OK")
    
    except Exception as e:
        print("Error")
        errors[t] = e

print(f"\nData loading completed with {len(errors)} errors")
if verbose:
    for it in errors.items():
        print(f"\n\n********* {it[0]}")
        print (it[1])


# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
