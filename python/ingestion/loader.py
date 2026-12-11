"""RAW loader: CSV extracts -> Snowflake internal stage -> COPY INTO.

Column order comes from python/utils/generate_ddl.SCHEMA, the same map that
generates the table DDL, so the CSV, the table and the COPY statement can
never drift apart.
"""
from __future__ import annotations

import argparse
import datetime as dt
import sys
import uuid
from pathlib import Path

from python.utils.config import DATA_RAW_DIR, SnowflakeConfig
from python.utils.generate_ddl import SCHEMA


def count_rows(path: Path) -> int:
    with path.open(encoding="utf-8") as fh:
        return max(sum(1 for _ in fh) - 1, 0)


def validate_extracts(raw_dir: Path = DATA_RAW_DIR) -> list[str]:
    problems: list[str] = []
    for dataset, (domain, columns) in SCHEMA.items():
        path = raw_dir / domain / f"{dataset}.csv"
        if not path.exists():
            problems.append(f"missing file: {path}")
            continue
        with path.open(encoding="utf-8") as fh:
            header = fh.readline().strip().split(",")
        expected = [c for c, _ in columns]
        if header != expected:
            problems.append(
                f"{dataset}: header mismatch\n  expected {expected}\n  got      {header}")
        with path.open(encoding="utf-8") as fh:
            next(fh, None)
            if next(fh, None) is None:
                problems.append(f"{dataset}: no data rows")
    return problems


def load(raw_dir: Path = DATA_RAW_DIR, cfg: SnowflakeConfig | None = None,
         only: list[str] | None = None) -> dict[str, int]:
    cfg = cfg or SnowflakeConfig.from_env()
    problems = validate_extracts(raw_dir)
    if problems:
        raise SystemExit("Extract validation failed:\n" + "\n".join(problems))

    batch_id = dt.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ_") + uuid.uuid4().hex[:6]
    con = cfg.connect()
    cur = con.cursor()
    loaded: dict[str, int] = {}
    try:
        cur.execute(f"USE SCHEMA {cfg.database}.RAW")
        for dataset, (domain, columns) in SCHEMA.items():
            if only and dataset not in only:
                continue
            table = dataset.upper()
            path = (raw_dir / domain / f"{dataset}.csv").resolve()
            stage = f"@RAW.STG_{domain.upper()}/{batch_id}"
            cur.execute(f"TRUNCATE TABLE IF EXISTS RAW.{table}")
            cur.execute(
                f"PUT file://{path} {stage} "
                f"AUTO_COMPRESS=TRUE OVERWRITE=TRUE PARALLEL=8")
            collist = ", ".join(c for c, _ in columns)
            select_list = ", ".join(f"${i}" for i in range(1, len(columns) + 1))
            cur.execute(
                f"COPY INTO RAW.{table} ({collist}) "
                f"FROM (SELECT {select_list} FROM {stage}) "
                f"FILE_FORMAT = (FORMAT_NAME = RAW.FF_CSV_STANDARD) "
                f"ON_ERROR = 'ABORT_STATEMENT' PURGE = TRUE")
            cur.execute(
                f"UPDATE RAW.{table} SET _load_batch_id = %s, _source_file = %s, "
                f"_loaded_at = CURRENT_TIMESTAMP() WHERE _load_batch_id IS NULL",
                (batch_id, str(path)))
            cur.execute(f"SELECT COUNT(*) FROM RAW.{table}")
            rows = cur.fetchone()[0]
            loaded[dataset] = rows
            cur.execute(
                f"INSERT INTO AUDIT.LOAD_HISTORY "
                f"(batch_id, dataset, target_table, source_file, rows_loaded, "
                f" status, completed_at) "
                f"VALUES (%s, %s, %s, %s, %s, 'SUCCESS', CURRENT_TIMESTAMP())",
                (batch_id, dataset, f"RAW.{table}", str(path), rows))
            print(f"  {dataset:<26} {rows:>9,}")
    finally:
        cur.close()
        con.close()
    print(f"  batch {batch_id} complete: {sum(loaded.values()):,} rows")
    return loaded


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Load EMADW extracts into RAW")
    p.add_argument("--in", dest="raw_dir", default=str(DATA_RAW_DIR))
    p.add_argument("--validate-only", action="store_true")
    p.add_argument("--only", nargs="*", default=None)
    args = p.parse_args(argv)

    if args.validate_only:
        problems = validate_extracts(Path(args.raw_dir))
        if problems:
            print("INVALID")
            for problem in problems:
                print(" -", problem)
            return 1
        print(f"OK: {len(SCHEMA)} datasets present with matching headers")
        return 0

    load(Path(args.raw_dir), only=args.only)
    return 0


if __name__ == "__main__":
    sys.exit(main())
