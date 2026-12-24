from contextlib import asynccontextmanager

from fastapi import FastAPI

from db.base import Base, engine
from modules.restaurants.models import Restaurant
from modules.dishes.models import Dish
from modules.restaurants.router import router as restaurant_router
from modules.search.router import router as search_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

    await engine.dispose()


app = FastAPI(lifespan=lifespan)
app.include_router(restaurant_router)
app.include_router(search_router)
