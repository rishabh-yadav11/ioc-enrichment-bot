import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from .config import settings

# Use PostgreSQL if DATABASE_URL is set, else fallback to SQLite
DATABASE_URL = os.getenv("DATABASE_URL")

if DATABASE_URL:
    # Ensure the URL is compatible with asyncpg
    if DATABASE_URL.startswith("postgres://"):
        DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+asyncpg://", 1)
else:
    DATABASE_URL = f"sqlite+aiosqlite:///{settings.DATA_DIR}/bot.db"

engine = create_async_engine(DATABASE_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, Text, JSON as SQLJSON
from sqlalchemy.sql import func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class CacheEntry(Base):
    __tablename__ = "cache"
    observable: Mapped[str] = mapped_column(String, primary_key=True)
    observable_type: Mapped[str] = mapped_column(String)
    data: Mapped[str] = mapped_column(Text)
    fetched_at_utc: Mapped[datetime] = mapped_column(DateTime, default=func.now())

class HistoryEntry(Base):
    __tablename__ = "history"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    lookup_time_utc: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    observable: Mapped[str] = mapped_column(String)
    observable_type: Mapped[str] = mapped_column(String)
    valid: Mapped[bool] = mapped_column(Boolean)
    risk_tag: Mapped[str] = mapped_column(String)
    confidence_score: Mapped[float] = mapped_column(Float)
    summary: Mapped[str] = mapped_column(Text)
    full_record: Mapped[str] = mapped_column(Text)

class ThreatFeed(Base):
    __tablename__ = "threat_feeds"
    indicator: Mapped[str] = mapped_column(String, primary_key=True)
    feed_name: Mapped[str] = mapped_column(String)
    added_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
