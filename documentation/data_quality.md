# Data Quality and Governance — EMADW

## 1. Strategy

Three layers of defence, each catching what the one before cannot:

1. **Generation-time** — the synthetic generator injects a known, bounded
   set of defects so the harness is provable rather than theoretical.
2. **In-pipeline** — dbt tests run inside the build; a failing `error`-level
   test stops the build.
3. **Post-load** — the DQ scorecard (`AUDIT.DQ_RESULTS`) records check
   outcomes over time so degradation is visible as a trend.

Rows that fail are **quarantined or flagged, never silently dropped**.

## 2. Injected defects and their detection

| Defect | Volume injected | Detected by | Live count |
|---|---|---|---|
| Negative fee amounts (sign inversion) | ~25 | `DQ-03`, `negative_amount_flag` | 25 |
| Exam scores outside 0–100 | 75 | `DQ-04`, `is_valid_score` | 75 |
| Missing attendance status (reader outage) | 1,000 | `DQ-05`, `unknown_status_count` | 1,000 |
| Duplicate receipt numbers | ~20 | `DQ-07` | see scorecard |
| Orphan enrolments (unknown class) | 12 per build | `DQ-02` | 0 (quarantined) |

The zero on `DQ-02` is the important number: the defect exists in the source,
and the warehouse removes it before it can reach a fact table.

## 3. Test inventory

| Type | Count | Examples |
|---|---|---|
| `unique` | 12 | Every fact business key, every dimension surrogate key |
| `not_null` | 18 | Keys, dates, required measures |
| `relationships` | 14 | Fact → dimension for student, course, class, fee type |
| `accepted_values` | 6 | Institution type, enrolment status, payment status, grade |
| Singular business-rule tests | 5 | Finance non-negative, grade scores in range, silent-loss guard |
| dbt source freshness | 31 | 24h warn / 72h error |

`dbt build` currently reports **140/140 nodes passing**.

## 4. Governance artefacts

| Artefact | Location | Purpose |
|---|---|---|
| Data dictionary | `documentation/data_dictionary.md` | Every column, type and meaning |
| Lineage | `AUDIT.LOAD_HISTORY` + dbt docs | Row-level traceability to batch and file |
| DQ scorecard | `AUDIT.DQ_RESULTS` | Pass/fail history per check |
| Masking policies | `snowflake/11_security_rbac/02_masking_policies.sql` | PII protection for analysts |
| Business rules | `documentation/business_rules.md` | 20 rules, each with an owner model |

## 5. Retention

| Data | Retention | Rationale |
|---|---|---|
| RAW landing tables | Current load + 1 prior batch | Rebuildable from source extracts |
| CORE facts | Indefinite (synthetic) | Historical analytics |
| `AUDIT.LOAD_HISTORY` | 90 days (pruned by procedure) | Operational debugging |
| `AUDIT.DQ_RESULTS` | 7 days rolling (procedure) | Short-horizon trend |
| Time Travel | 1 day (Standard edition) | Accidental-damage recovery only |

## 6. Known limitations

- Attendance status is nullable because physical badge readers fail; the
  warehouse flags these rather than assuming absence. A stricter policy
  would need a defined SLA with the estates team.
- Grade amendments are preserved as the current value with no full history;
  `int_grade_changes` would be the place to extend this.
- Cross-institution student transfers are recorded as two separate student
  records with no lineage link, matching how the source system behaves.
