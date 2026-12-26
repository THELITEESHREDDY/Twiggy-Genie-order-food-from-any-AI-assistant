import asyncio
import csv
import json
from datetime import time
from decimal import Decimal
from pathlib import Path

from db.session import SessionLocal
from modules.restaurants.models import Restaurant
from modules.dishes.models import Dish

DATA_DIR = Path(__file__).resolve().parents[1] / "data"

PRICE_BANDS = {"1": "Low", "2": "Mid", "3": "High"}


def read_csv(filename: str) -> list[dict[str, str]]:
    with (DATA_DIR / filename).open(
        encoding="utf-8-sig", newline=""
    ) as file:
        return list(csv.DictReader(file))


def parse_bool(value: str) -> bool:
    value = value.strip().lower()
    if value in {"true", "1"}:
        return True
    if value in {"false", "0"}:
        return False
    raise ValueError(f"Invalid boolean: {value}")


async def seed():
    async with SessionLocal() as db:
        for row in read_csv("restaurants.csv"):
            if await db.get(Restaurant, row["id"]):
                continue

            opening, closing = row["open_hours"].split("-")

            db.add(Restaurant(
                id=row["id"],
                name=row["name"],
                city=row["city"],
                cuisine=row["cuisine"],
                description=row["description"],
                lat=float(row["lat"]),
                lng=float(row["lng"]),
                rating=float(row["rating"]),
                open_time=time.fromisoformat(opening.strip()),
                close_time=time.fromisoformat(closing.strip()),
                is_open=parse_bool(row["is_open"]),
                price_band=PRICE_BANDS[row["price_band"].strip()],
            ))

        await db.flush()

        for row in read_csv("dishes.csv"):
            if await db.get(Dish, row["id"]):
                continue

            db.add(Dish(
                id=row["id"],
                restaurant_id=row["restaurant_id"],
                name=row["name"],
                veg_type=row["veg_type"].strip().upper(),
                jain_friendly=parse_bool(row["jain_friendly"]),
                spice_level=int(row["spice_level"]),
                allergens=[
                    item.strip()
                    for item in row["allergens"].split(";")
                    if item.strip()
                ],
                price=Decimal(row["price"]),
                prep_minutes=int(row["prep_minutes"]),
                rating=float(row["rating"]),
            ))

        await db.commit()


if __name__ == "__main__":
    asyncio.run(seed())