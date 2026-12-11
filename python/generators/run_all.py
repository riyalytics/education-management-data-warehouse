"""Generate every EMADW dataset end to end.

Usage:
    python -m python.generators.run_all
    python -m python.generators.run_all --fast   # smaller volumes for a quick check
"""
from __future__ import annotations

import argparse
import json
import time
from dataclasses import asdict
from pathlib import Path

from python.generators import (
    generate_academic,
    generate_admissions,
    generate_attendance,
    generate_examination,
    generate_finance,
    generate_inventory,
    generate_library,
    generate_lms,
    generate_operations,
    generate_placements,
)
from python.generators.common import make_world, write_dataset
from python.utils.config import DATA_RAW_DIR, LOG_DIR, VOLUMES


def _write_reference(world) -> dict[str, dict]:
    return {
        "institutions": write_dataset(world.institutions, "institution", "institutions"),
        "campuses": write_dataset(world.campuses, "institution", "campuses"),
        "academic_years": write_dataset(world.academic_years, "academic", "academic_years"),
        "terms": write_dataset(world.terms, "academic", "terms"),
        "departments": write_dataset(world.departments, "academic", "departments"),
        "programs": write_dataset(world.programs, "academic", "programs"),
        "courses": write_dataset(world.courses, "academic", "courses"),
        "students": write_dataset(world.students, "student", "students"),
        "guardians": write_dataset(world.guardians, "student", "guardians"),
        "employees": write_dataset(world.employees, "hr", "employees"),
        "companies": write_dataset(world.companies, "placements", "companies"),
        "suppliers": write_dataset(world.suppliers, "inventory", "suppliers"),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate all EMADW datasets")
    parser.add_argument("--fast", action="store_true",
                        help="Generate reduced volumes (for a quick smoke test)")
    args = parser.parse_args(argv)

    if args.fast:
        import python.utils.config as cfg
        cfg.VOLUMES = cfg.Volumes(
            institutions=20, campuses=30, departments=60, programs=120,
            courses=300, students=2_000, guardians=2_000, applications=2_500,
            enrolments=6_000, attendance=15_000, examinations=5_000,
            fee_transactions=4_000, lms_activity=8_000, employees=250,
            faculty_attendance=5_000, library_books=500, library_transactions=2_000,
            suppliers=40, inventory_movements=1_500, hostel_allocations=400,
            transport_allocations=600, placements=500,
        )
        # Propagate into modules that imported the symbol directly.
        for mod in (generate_academic, generate_attendance, generate_examination,
                    generate_finance, generate_inventory, generate_library,
                    generate_lms, generate_operations, generate_placements,
                    generate_admissions):
            if hasattr(mod, "VOLUMES"):
                mod.VOLUMES = cfg.VOLUMES

    started = time.time()
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    print("Building reference world ...")
    world = make_world()

    summary: dict[str, dict] = {}
    summary.update(_write_reference(world))

    stages = [
        ("admissions", generate_admissions),
        ("academic", generate_academic),
        ("examination", generate_examination),
        ("attendance", generate_attendance),
        ("finance", generate_finance),
        ("lms", generate_lms),
        ("library", generate_library),
        ("inventory", generate_inventory),
        ("operations", generate_operations),
        ("placements", generate_placements),
    ]
    for name, module in stages:
        t0 = time.time()
        result = module.generate(world)
        summary.update(result)
        rows = sum(v["rows"] for v in result.values())
        print(f"  {name:<12} {rows:>9,} rows  ({time.time() - t0:.1f}s)")

    elapsed = time.time() - started
    total = sum(v["rows"] for v in summary.values())

    report = {
        "generated_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "seed": 42,
        "elapsed_seconds": round(elapsed, 1),
        "volumes": asdict(VOLUMES),
        "total_rows": total,
        "datasets": {k: v["rows"] for k, v in sorted(summary.items())},
    }
    out = DATA_RAW_DIR / "generation_summary.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print()
    print(f"  TOTAL {total:,} rows across {len(summary)} datasets in {elapsed:.1f}s")
    print(f"  summary -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
