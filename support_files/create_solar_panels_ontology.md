# Create a solar panels ontology

Create a Fabric ontology using the following attached reference files:

- `solar_panel_large_schema.txt`: source columns, data types, primary keys, and foreign keys.
- `solar_panel_large_column_meaning_base.json`: column meanings for generating meaningful property names and filling in property descriptions.

## Entity types and source tables

Use these exact entity type names and physical source tables:

| Entity type | Source table |
|---|---|
| plant | solar_panels_lh.dbo.plants |
| panel_model | solar_panels_lh.dbo.panel_models |
| battery_storage_unit | solar_panels_lh.dbo.batterystorageunits |
| inverter | solar_panels_lh.dbo.inverters |
| inverter_model | solar_panels_lh.dbo.inverter_models |
| environmental_report | solar_panels_lh.dbo.environmental_reports |
| work_order | solar_panels_lh.dbo.work_orders |
| compliance_audit | solar_panels_lh.dbo.compliance_audits |
| drone_flight_log | solar_panels_lh.dbo.droneflightlog |
| drone_inspection_finding | solar_panels_lh.dbo.droneinspectionfinding |
| electrical_performance | solar_panels_eh.electrical_performance |
| operational_metric | solar_panels_eh.operational_metrics |
| mechanical_condition | solar_panels_eh.mechanical_condition |
| environmental_condition | solar_panels_eh.environmental_conditions |
| alert | solar_panels_eh.alert |

`solar_panels_lh` is the Lakehouse. `solar_panels_eh` is both the Eventhouse name and its KQL database name.

## Properties and bindings

- Create one property per source column. Generate meaningful names from the column descriptions, while keeping physical source column names unchanged in bindings.
- Fill in every property's description using its corresponding column description in `solar_panel_large_column_meaning_base.json`. For JSON columns, use the top-level `column_meaning`.
- Keep each JSON column as a single object property; do not flatten nested fields.
- Map source data types to supported ontology types without changing source data.
- Derive entity keys from documented primary keys, preserving composite keys.
- Validate binding requirements before creating anything. For Eventhouse time-series bindings, confirm the required Lakehouse static binding, matching keys, and timestamp column. A primary key alone does not establish a valid time-series binding.

## Relationships

- Create and bind relationships using the documented foreign-key-to-primary-key references, preserving all columns of composite references.
- If a reference involves an unlisted entity or requires a bridge table, ask how to handle it before proceeding. Do not silently omit it, add entities, or invent indirect relationships.

## Clarification and validation

- Ask for the target ontology and workspace if the current Fabric context does not identify them unambiguously. Do not overwrite an existing ontology without approval.
- If a name, description, key, relationship, source mapping, or binding requirement is missing, conflicting, or ambiguous, stop and ask. Do not guess or modify source tables.
- Present the proposed entities, property mappings and descriptions, keys, bindings, and relationships for approval before applying changes.
- After applying changes, verify that the saved ontology matches the approved proposal. Report any unsupported or unsuccessful operation explicitly.
