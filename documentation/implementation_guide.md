# Implementation Guide — EMADW

## Prerequisites

- Python 3.10+
- A Snowflake account (trial is sufficient)
- Git

## 1. Clone and install

```bash
git clone https://github.com/riyalytics/education-management-data-warehouse.git
cd education-management-data-warehouse
pip install -r requirements.txt
```

## 2. Configure credentials

```bash
cp .env.example .env
# edit .env with your Snowflake account, user, password
cp profiles.yml.example profiles.yml
set -a && source .env && set +a
```

No credential is ever written into a tracked file.

## 3. Provision Snowflake

Run the DDL in order. Each file is idempotent.

```bash
python -m python.utils.run_sql \
  snowflake/01_environment_setup/*.sql \
  snowflake/02_database_schemas/*.sql \
  snowflake/04_file_formats_stages/*.sql \
  snowflake/05_data_loading/01_load_audit.sql \
  snowflake/03_raw_tables/01_create_raw_tables.sql \
  snowflake/11_security_rbac/01_roles_grants.sql
```

## 4. Generate the synthetic data

```bash
python -m python.generators.run_all          # full: 1.6M rows, ~2 minutes
python -m python.generators.run_all --fast   # smoke test: ~200k rows
```

Output: `data/raw/<domain>/*.csv` plus `data/raw/generation_summary.json`.
A committed sample of each dataset lives under `datasets/`.

## 5. Load RAW

```bash
python -m python.ingestion.loader                      # load everything
python -m python.ingestion.loader --validate-only      # check headers only
```

## 6. Build the warehouse

```bash
dbt run --select staging --profiles-dir .
dbt snapshot --profiles-dir .
dbt build --profiles-dir .
dbt docs generate --profiles-dir .
```

Order matters: staging views must exist before the SCD2 snapshot, and the
snapshot must exist before `DIM_STUDENT`.

## 7. Run the analytics

```bash
python -m python.validation.business_queries
# writes documentation/business_query_results.md with real output
```

## 8. Advanced features

```bash
python -m python.utils.run_sql snowflake/09_stored_procedures/*.sql
python -m python.utils.run_sql snowflake/10_streams_tasks/*.sql
python -m python.utils.run_sql snowflake/12_data_quality/02_dq_summary.sql
```

Then call the DQ procedure:

```sql
CALL AUDIT.RUN_DQ_CHECKS();
SELECT * FROM AUDIT.DQ_RESULTS ORDER BY check_id;
```

## 9. Verify a clean build

```bash
python -m pytest tests -v          # 15+ unit tests, no Snowflake needed
dbt build --profiles-dir .         # expect 140/140 pass
```

## 10. Cleanup

```sql
DROP DATABASE IF EXISTS EDUCATION_DW_DEV;
DROP DATABASE IF EXISTS EDUCATION_DW_DEV_CLONE;
DROP WAREHOUSE IF EXISTS EMADW_WH_BUILD;
DROP WAREHOUSE IF EXISTS EMADW_WH;
DROP ROLE IF EXISTS EMADW_READER;
DROP ROLE IF EXISTS EMADW_ANALYST;
DROP ROLE IF EXISTS EMADW_ENGINEER;
DROP ROLE IF EXISTS EMADW_ADMIN;
DROP ROLE IF EXISTS EMADW_ROLE;
```

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `Schema PUBLIC_STAGING does not exist` | Missing `generate_schema_name` macro | Ensure `dbt/macros/generate_schema_name.sql` exists |
| `Object STAGING.STG_* does not exist` | Snapshot run before staging | `dbt run --select staging` first |
| `Invalid identifier` in a KPI | Column added to a fact but not the KPI | Re-run `dbt build --select +<model>` |
| Loader reports header mismatch | Generator changed but data not regenerated | `python -m python.generators.run_all` |
