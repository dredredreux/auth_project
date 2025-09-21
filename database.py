import asyncpg
import redis.asyncio as redis
from typing import AsyncGenerator, Optional
import os
import asyncio
from tenacity import retry, stop_after_attempt, wait_fixed

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5432/auth_db")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")

pool_: Optional[asyncpg.pool.Pool] = None

@retry(stop=stop_after_attempt(3), wait=wait_fixed(2))
async def create_pool():
    global pool_
    try:
        pool_ = await asyncpg.create_pool(
            DATABASE_URL,
            min_size=1,
            max_size=10,
            timeout=30
        )
        print("Пул подключений PostgreSQL создан")
        return pool_
    except Exception as e:
        print(f"Ошибка при создании подключений: {e}")
        raise

async def init_db():
    global pool_
    if pool_ is None:
        await create_pool()
    
    try:
        async with pool_.acquire() as conn:
            await conn.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    hashed_password VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            print("Таблица users создана или уже существует")
            
            await conn.execute('''
                CREATE TABLE IF NOT EXISTS profiles (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    email VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            print("Таблица profiles создана или уже существует")
    except Exception as e:
        print(f"Ошибка при инициализации баз данных: {e}")
        raise

async def get_db() -> AsyncGenerator[asyncpg.Connection, None]:
    global pool_
    if pool_ is None:
        await create_pool()
    
    try:
        async with pool_.acquire() as connection:
            yield connection
    except Exception as e:
        print(f"Ошибка при получении подключения: {e}")
        raise

async def get_redis() -> AsyncGenerator[redis.Redis, None]:
    try:
        redis_client = redis.from_url(REDIS_URL)
        yield redis_client
    except Exception as e:
        print(f"Ошибка при подключении к Redis: {e}")
        raise
    finally:
        await redis_client.close()

async def close_pool():
    global pool_
    if pool_ is not None:
        await pool_.close()
        pool_ = None
        print("Пул подключений закрыт")