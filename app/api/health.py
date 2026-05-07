from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from redis.asyncio import Redis
from app.core.database import get_db
from app.core.redis import get_redis

router = APIRouter()

@router.get("/health")
async def health_check(
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
):
    # Check Postgres
    await db.execute(text("SELECT 1"))

    # Check Redis
    await redis.ping()

    return {
        "status": "ok",
        "postgres": "connected",
        "redis": "connected",
    }