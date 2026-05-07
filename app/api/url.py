import uuid
import string
import random
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.url import URL
from pydantic import BaseModel
from datetime import datetime, timezone, timedelta

router = APIRouter()

# --- Pydantic Schemas ---
class ShortenRequest(BaseModel):
    long_url: str
    alias: str | None = None

class ShortenResponse(BaseModel):
    id: uuid.UUID
    long_url: str
    short_url: str
    alias: str | None
    expires_at: datetime

    class Config:
        from_attributes = True

# --- Helper ---
# 62^8 = ~218 trillion combinations
def generate_short_code(length: int = 8) -> str:
    chars = string.ascii_letters + string.digits  # a-z, A-Z, 0-9 = 62 chars
    return "".join(random.choices(chars, k=length))

async def generate_unique_short_code(db: AsyncSession, max_retries: int = 5) -> str:
    for attempt in range(1, max_retries + 1):
        code = generate_short_code()  # 62^8 ~218 trillion possibilities
        result = await db.execute(select(URL).where(URL.short_url == code))
        if result.scalar_one_or_none() is None:
            return code  # unique, safe to use
        # duplicate found, retry
    raise HTTPException(
        status_code=500,
        detail=f"Failed to generate a unique short code after {max_retries} attempts"
    )

# --- Route ---
@router.post("/url", response_model=ShortenResponse)
async def shorten_url(
    payload: ShortenRequest,
    db: AsyncSession = Depends(get_db),
):
    # Alias: validate it's not already taken
    if payload.alias:
        result = await db.execute(select(URL).where(URL.short_url == payload.alias))
        if result.scalar_one_or_none() is not None:
            raise HTTPException(status_code=409, detail="Alias already taken")
        short_code = payload.alias
    else:
        short_code = await generate_unique_short_code(db)

    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(days=90)  # 3 months

    url_entry = URL(
        id=uuid.uuid4(),
        long_url=payload.long_url,
        short_url=short_code,
        alias=payload.alias,
        expires_at=expires_at,
    )

    db.add(url_entry)

    try:
        await db.commit()
        await db.refresh(url_entry)
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=400, detail=f"Could not save URL: {str(e)}")

    return url_entry