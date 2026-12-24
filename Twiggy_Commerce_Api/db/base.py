from sqlalchemy.ext.asyncio import (
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase
 


DATABASE_URL = "sqlite+aiosqlite:///./restaurants.db"

engine = create_async_engine(DATABASE_URL, echo=False)

class Base(DeclarativeBase):
    pass