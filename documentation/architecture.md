# Technical Architecture — EMADW

## 1. Layered warehouse

```
 Synthetic generators (python/generators)
        │  CSV extracts — 1,615,444 rows across 31 datasets
        ▼
 Snowflake internal stages  (@RAW.STG_<DOMAIN>/<batch_id>)
        │  PUT + COPY INTO  ON_ERROR=ABORT_STATEMENT
        ▼
 ┌─────────────────────────────────────────────────────────────┐
 │ EDUCATION_DW_DEV                                            │
 │                                                             │
 │  RAW          typed landing tables + audit columns          │
 │    │          _load_batch_id, _source_file, _loaded_at      │
 │    ▼                                                        │
 │  STAGING      one view per source, deduplicated, flagged    │
 │    │                                                        │
 │    ▼                                                        │
 │  CORE         16 dimensions + 13 facts (star schema)        │
 │    │          SCD2 dims via dbt snapshots                   │
 │    ▼                                                        │
 │  ANALYTICS    10 KPI marts (business logic lives here)      │
 │    │                                                        │
 │    ▼                                                        │
 │  REPORTING    Power BI-facing views, denormalised           │
 │                                                             │
 │  AUDIT        LOAD_HISTORY, DQ_RESULTS, lineage             │
 └─────────────────────────────────────────────────────────────┘
        │
        ▼
 Power BI (5 dashboards) · ad-hoc SQL · dbt docs
```

## 2. Layer responsibilities

| Layer | Owns | Materialisation | Never does |
|---|---|---|---|
| RAW | Fidelity to the source. Nothing is cleaned. | Tables, truncated per load | Business rules, joins |
| STAGING | Typing, dedupe by business key, trivial flags | Views | Aggregation, joins |
| CORE | Conformed dimensions, facts at a declared grain, surrogate keys | Tables | Institution-specific logic |
| ANALYTICS | Business definitions and KPIs | Tables | Raw source access |
| REPORTING | Presentation shapes for BI | Views | New logic |
| AUDIT | Lineage, load status, DQ results | Tables | Business data |

## 3. Why dbt for transformation

The transformation graph is 55+ models with non-trivial dependencies
(staging → snapshot → dimensions → facts → KPIs). dbt gives dependency
resolution, testing in the same DAG, generated documentation and lineage,
and environment-independent builds. The hand-written SQL under
`snowflake/` documents the equivalent layer contracts and provides the
things dbt does not do: DDL, RBAC, streams, tasks and procedures.

## 4. Warehouse sizing and cost

| Warehouse | Size | Auto-suspend | Purpose |
|---|---|---|---|
| `EMADW_WH` | XSMALL | 60s | Daily refresh and analyst queries |
| `EMADW_WH_BUILD` | MEDIUM | 60s | Full rebuild only |

A resource monitor caps the account at 50 credits/month with notifications
at 75% and 90%. No clustering keys are used; the largest fact
(`FACT_ATTENDANCE`, 500k rows) does not justify them, and clustering would
add cost without measurable benefit at this scale.

## 5. Security model

Four-role hierarchy: `EMADW_ADMIN → EMADW_ENGINEER → EMADW_ANALYST →
EMADW_READER`. The loader and dbt run as `EMADW_ROLE`, never as
`ACCOUNTADMIN`. Dynamic masking policies protect student email, phone and
date of birth below `EMADW_ENGINEER`.

## 6. Failure and recovery

- `ON_ERROR = 'ABORT_STATEMENT'` — a malformed file fails the load rather
  than silently dropping rows.
- RAW is truncated and reloaded per dataset, so re-running a batch is
  idempotent.
- Time Travel (1 day on Standard) plus a zero-copy clone pattern for
  pre-release validation, documented in `snowflake/11_security_rbac/03_time_travel_clone.sql`.
