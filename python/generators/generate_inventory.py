"""Inventory and procurement: items and stock movements."""
from __future__ import annotations

import numpy as np
import pandas as pd

from python.generators.common import ASSET_CATEGORIES, World, write_dataset
from python.utils.config import VOLUMES


def build_inventory_items(world: World) -> pd.DataFrame:
    campuses = world.campuses["campus_id"].to_numpy()
    suppliers = world.suppliers.to_numpy()
    n = 5_000
    rows = []
    for i in range(n):
        category = str(world.rng.choice(ASSET_CATEGORIES))
        rows.append((
            f"ITM{i + 1:06d}",
            f"{category.title()} Item {i + 1}",
            category,
            str(campuses[int(world.rng.integers(0, len(campuses)))]),
            suppliers[int(world.rng.integers(0, len(suppliers)))][0],
            int(world.rng.integers(1, 400)),
            int(world.rng.integers(1, 60)),
            float(np.round(world.rng.uniform(200, 120000), 2)),
        ))
    return pd.DataFrame(rows, columns=[
        "item_id", "item_name", "category", "campus_id", "supplier_id",
        "quantity_on_hand", "reorder_level", "unit_cost",
    ])


def build_inventory_movements(world: World, items: pd.DataFrame) -> pd.DataFrame:
    n = VOLUMES.inventory_movements
    item_arr = items.to_numpy()
    picks = world.rng.integers(0, len(item_arr), size=n)
    movement_type = world.rng.choice(
        ["PURCHASE", "ISSUE", "RETURN", "DISPOSAL", "ADJUSTMENT"],
        size=n, p=[0.34, 0.42, 0.12, 0.06, 0.06])
    qty = world.rng.integers(1, 50, size=n)
    signed_qty = np.where(movement_type == "ISSUE", -qty, qty)
    dates = pd.to_datetime("2023-01-01") + pd.to_timedelta(
        world.rng.integers(0, 1000, size=n), unit="D")

    return pd.DataFrame({
        "movement_id": [f"MOV{i + 1:07d}" for i in range(n)],
        "item_id": item_arr[picks, 0],
        "campus_id": item_arr[picks, 3],
        "supplier_id": item_arr[picks, 4],
        "movement_type": movement_type,
        "quantity": signed_qty,
        "unit_cost": item_arr[picks, 7].astype(float),
        "movement_value": np.round(
            np.abs(signed_qty.astype(float)) * item_arr[picks, 7].astype(float), 2),
        "movement_date": dates.date,
        "purchase_order_ref": [
            f"PO{int(v):08d}" for v in world.rng.integers(1, 10**7, size=n)],
    })


def generate(world: World) -> dict[str, dict]:
    world.inventory_items = build_inventory_items(world)
    world.inventory_movements = build_inventory_movements(world, world.inventory_items)
    return {
        "inventory_items": write_dataset(world.inventory_items, "inventory", "inventory_items"),
        "inventory_movements": write_dataset(
            world.inventory_movements, "inventory", "inventory_movements"),
    }
