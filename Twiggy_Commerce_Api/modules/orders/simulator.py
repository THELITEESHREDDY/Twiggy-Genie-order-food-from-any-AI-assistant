import asyncio
import logging
from datetime import datetime, timezone

from sqlalchemy import select

from db.session import SessionLocal
from .models import Order, OrderStatus
from .services import advance_order

logger = logging.getLogger(__name__)


async def run_simulator():
    while True:
        try:
            async with SessionLocal() as db:
                order_ids = (await db.scalars(
                    select(Order.id).where(
                        Order.next_transition_at <= datetime.now(timezone.utc),
                        Order.status.notin_([
                            OrderStatus.DELIVERED,
                            OrderStatus.CANCELLED,
                        ])
                    )
                )).all()

            for order_id in order_ids:
                try:
                    async with SessionLocal() as db:
                        await advance_order(db, order_id)
                except Exception:
                    logger.exception("Failed to advance order %s", order_id)

        except Exception:
            logger.exception("Simulator polling failed")

        await asyncio.sleep(5)