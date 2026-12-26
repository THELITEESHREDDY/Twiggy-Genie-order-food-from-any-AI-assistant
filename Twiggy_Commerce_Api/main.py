import asyncio
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI

from db.base import Base, engine
from modules.restaurants.models import Restaurant
from modules.dishes.models import Dish
from modules.restaurants.router import router as restaurant_router
from modules.search.router import router as search_router
from modules.orders.router import router as orders_router
from modules.orders.simulator import run_simulator
from modules.users.routers import router as users_router
from modules.chat.router import router as chats_router
from modules.carts.router import router as cart_router
from modules.chat import models as chat_models

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

    await engine.dispose()

    task = asyncio.create_task(run_simulator())
    try:
        yield
    finally:
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task


app = FastAPI(lifespan=lifespan)
app.include_router(restaurant_router)
app.include_router(search_router)
app.include_router(orders_router)
app.include_router(users_router)
app.include_router(chats_router)
app.include_router(cart_router)