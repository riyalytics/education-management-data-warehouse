"""Execute Snowflake SQL files in order.

Usage:
    python -m python.utils.run_sql snowflake/01_environment_setup/*.sql
    python -m python.utils.run_sql --role ACCOUNTADMIN snowflake/03_raw_tables/01_create_raw_tables.sql
"""
from __future__ import annotations

import argparse
import glob
import sys
from pathlib import Path

from python.utils.config import SnowflakeConfig


def split_statements(script: str) -> list[str]:
    """Split on semicolons, but never inside a $$ ... $$ procedure body.

    Snowflake stored procedures embed semicolons inside the dollar-quoted
    block, so a naive split destroys them.
    """
    text = "\n".join(
        line for line in script.splitlines()
        if not line.strip().startswith("--")
    )
    statements: list[str] = []
    current: list[str] = []
    in_block = False
    idx = 0
    while idx < len(text):
        if text.startswith("$$", idx):
            in_block = not in_block
            current.append("$$")
            idx += 2
            continue
        char = text[idx]
        if char == ";" and not in_block:
            stmt = "".join(current).strip()
            if stmt:
                statements.append(stmt)
            current = []
        else:
            current.append(char)
        idx += 1
    tail = "".join(current).strip()
    if tail:
        statements.append(tail)
    return statements


def run_file(cur, path: Path) -> int:
    script = path.read_text(encoding="utf-8")
    statements = split_statements(script)
    executed = 0
    for stmt in statements:
        try:
            cur.execute(stmt)
            executed += 1
        except Exception as exc:  # noqa: BLE001 - surface and continue
            head = stmt.splitlines()[0][:90]
            print(f"  ! failed: {head} -> {str(exc).splitlines()[0][:160]}")
    return executed


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Run Snowflake SQL files")
    p.add_argument("files", nargs="+")
    p.add_argument("--role", default=None)
    args = p.parse_args(argv)

    cfg = SnowflakeConfig.from_env()
    if args.role:
        cfg = SnowflakeConfig(**{**cfg.__dict__, "role": args.role})
    con = cfg.connect()
    cur = con.cursor()
    total = 0
    try:
        for pattern in args.files:
            for name in sorted(glob.glob(pattern)):
                path = Path(name)
                n = run_file(cur, path)
                total += n
                print(f"  {path.name:<40} {n:>3} statements")
    finally:
        cur.close()
        con.close()
    print(f"  total: {total} statements executed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
