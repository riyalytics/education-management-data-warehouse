"""Campus operations: hostel allocations and transport usage."""
from __future__ import annotations

import numpy as np
import pandas as pd

from python.generators.common import World, write_dataset
from python.utils.config import VOLUMES

ROUTES = ("R01", "R02", "R03", "R04", "R05", "R06", "R07", "R08")
VEHICLES = ("BUS", "MINIBUS", "VAN")


def build_hostel_allocations(world: World) -> pd.DataFrame:
    n = VOLUMES.hostel_allocations
    students = world.students.to_numpy()
    campuses = world.campuses["campus_id"].to_numpy()
    picks = world.rng.integers(0, len(students), size=n)
    start = pd.to_datetime("2023-06-01") + pd.to_timedelta(
        world.rng.integers(0, 700, size=n), unit="D")
    months = world.rng.integers(3, 24, size=n)
    end = start + pd.to_timedelta(months * 30, unit="D")

    return pd.DataFrame({
        "hostel_allocation_id": [f"HOS{i + 1:07d}" for i in range(n)],
        "student_id": students[picks, 0],
        "institution_id": students[picks, 1],
        "campus_id": [campuses[int(world.rng.integers(0, len(campuses)))] for _ in range(n)],
        "block_name": world.rng.choice(["A", "B", "C", "D"], size=n),
        "room_number": [f"{int(world.rng.integers(100, 499))}" for _ in range(n)],
        "bed_code": world.rng.choice(["B1", "B2", "B3"], size=n),
        "allocated_from": start.date,
        "allocated_to": end.date,
        "monthly_fee": np.round(world.rng.uniform(3500, 12000, size=n), 2),
        "occupancy_status": world.rng.choice(
            ["OCCUPIED", "VACATED"], size=n, p=[0.72, 0.28]),
    })


def build_transport_allocations(world: World) -> pd.DataFrame:
    n = VOLUMES.transport_allocations
    students = world.students.to_numpy()
    picks = world.rng.integers(0, len(students), size=n)
    start = pd.to_datetime("2023-06-01") + pd.to_timedelta(
        world.rng.integers(0, 700, size=n), unit="D")
    end = start + pd.to_timedelta(world.rng.integers(90, 700, size=n), unit="D")

    return pd.DataFrame({
        "transport_allocation_id": [f"TRN{i + 1:07d}" for i in range(n)],
        "student_id": students[picks, 0],
        "institution_id": students[picks, 1],
        "route_code": world.rng.choice(ROUTES, size=n),
        "vehicle_type": world.rng.choice(VEHICLES, size=n, p=[0.6, 0.3, 0.1]),
        "stop_name": [f"Stop {int(v)}" for v in world.rng.integers(1, 40, size=n)],
        "allocated_from": start.date,
        "allocated_to": end.date,
        "monthly_fee": np.round(world.rng.uniform(800, 3500, size=n), 2),
        "is_active": world.rng.random(n) < 0.78,
    })


def generate(world: World) -> dict[str, dict]:
    world.hostel_allocations = build_hostel_allocations(world)
    world.transport_allocations = build_transport_allocations(world)
    return {
        "hostel_allocations": write_dataset(
            world.hostel_allocations, "placements", "hostel_allocations"),
        "transport_allocations": write_dataset(
            world.transport_allocations, "placements", "transport_allocations"),
    }
