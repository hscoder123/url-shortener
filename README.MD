# 🔗 URL Shortener

A production-ready URL shortener built with **FastAPI**, **PostgreSQL**, and **Redis**.

---

## 🚀 Tech Stack

| Layer | Technology |
|---|---|
| Backend | FastAPI (Python) |
| Database | PostgreSQL (asyncpg) |
| Cache | Redis |
| ORM | SQLAlchemy (async) |
| Migrations | Alembic |
| Validation | Pydantic v2 |

---

## 📁 Project Structure

```
backend/
├── app/
│   ├── core/
│   │   ├── config.py        # Settings via pydantic-settings
│   │   ├── database.py      # Async SQLAlchemy engine & session
│   │   └── redis.py         # Redis connection
│   ├── models/
│   │   └── url.py           # URL SQLAlchemy model
│   ├── routers/
│   │   ├── url.py           # POST /url - shorten a URL
│   │   └── health.py        # GET /health - postgres & redis check
│   └── main.py              # FastAPI app entry point
├── alembic/
│   ├── versions/            # Migration files
│   └── env.py               # Alembic async config
├── alembic.ini
├── .env                     # Environment variables (not committed)
├── .env.example             # Example env file
└── requirements.txt
```

---

## ⚙️ Setup

### Prerequisites
- Python 3.11+
- Docker (for PostgreSQL and Redis)

### 1. Clone the repository
```bash
git clone https://github.com/hscoder123/url-shortener.git
cd url-shortener/backend
```

### 2. Create virtual environment
```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS/Linux
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment
```bash
cp .env.example .env
```

Edit `.env` with your values:
```env
POSTGRES_USER=urluser
POSTGRES_PASSWORD=urlpass123
POSTGRES_DB=urlshortener
POSTGRES_HOST=localhost
POSTGRES_PORT=5432

REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=redispass123
REDIS_DB=0
```

### 5. Start Docker services
```bash
docker-compose up -d
```

### 6. Run database migrations
```bash
alembic upgrade head
```

### 7. Start the server
```bash
uvicorn app.main:app --reload
```

Server runs at `http://localhost:8000`

---

## 📖 API Reference

### `POST /url` — Shorten a URL

**Request:**
```json
{
  "long_url": "https://www.example.com/some/very/long/url",
  "alias": "mylink"
}
```

| Field | Type | Required | Description |
|---|---|---|---|
| `long_url` | string | ✅ | The original URL to shorten |
| `alias` | string | ❌ | Custom short code (max 50 chars) |

**Response:**
```json
{
  "id": "b3d2e1a0-...",
  "long_url": "https://www.example.com/some/very/long/url",
  "short_url": "mylink",
  "alias": "mylink",
  "expires_at": "2026-08-07T10:00:00Z"
}
```

---

### `GET /health` — Health Check

**Response:**
```json
{
  "status": "ok",
  "postgres": "connected",
  "redis": "connected"
}
```

---

## 🔑 Key Design Decisions

- **Short code generation** — `62^8 = ~218 trillion` combinations using alphanumeric characters, with DB lookup to guarantee uniqueness before insert
- **Collision handling** — retries up to 5 times on the rare duplicate before returning a 500 error
- **Custom alias** — returns `409 Conflict` immediately if alias is already taken
- **Expiry** — all URLs expire automatically after 90 days (set server-side, not by the user)
- **Async throughout** — FastAPI + asyncpg + Redis async client for non-blocking I/O

---

## 🗄️ Database Schema

```sql
-- Schema: app
CREATE TABLE app.urls (
    id          UUID PRIMARY KEY,
    long_url    TEXT NOT NULL,
    short_url   VARCHAR(10) UNIQUE NOT NULL,  -- indexed
    alias       VARCHAR(50) UNIQUE,
    created_at  TIMESTAMPTZ DEFAULT now(),
    expires_at  TIMESTAMPTZ
);
```

---

## 🐳 Docker

Connect to PostgreSQL:
```bash
docker exec -it urlshortener_postgres psql -U urluser -d urlshortener
```

Useful psql commands:
```sql
SET search_path TO app;
\dt                     -- list tables
\d urls                 -- describe urls table
SELECT * FROM urls;     -- view all URLs
```

---

## 📝 License

MIT
