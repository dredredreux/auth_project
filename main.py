from fastapi import FastAPI
from auth import router as auth_router
from profile_router import router as profile_router
from database import create_pool, close_pool, init_db
import asyncio

app = FastAPI(title="Auth Service", version="1.0.0")

app.include_router(auth_router)
app.include_router(profile_router)

@app.on_event("startup")
async def startup_event():
    try:
        await create_pool()
        print("Пул подключений создан успешно!")
        
        await init_db()
            
            
    except Exception as e:
        print(f"Ошибка при создании пула подключений: {e}")
        raise

@app.on_event("shutdown")
async def shutdown_event():
    await close_pool()
    print("Пул подключений закрыт")

@app.get("/")
async def root():
    return {"message": "Auth Service is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)