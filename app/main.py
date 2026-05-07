from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.redis import init_redis, close_redis
from app.api.health import router as health_router
from app.api.url import router as url_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_redis()       # startup
    yield
    await close_redis()      # shutdown

app = FastAPI(title="URL Shortener API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Next.js dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix="/api")
app.include_router(url_router, prefix="/api")