from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.db.database import Base, engine
from app.api.routes import router as report_router
from app.api.routes import process_pool

# Таблицы базы данных
Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    process_pool.shutdown()

app = FastAPI(
    title="Kaspersky Test Task API",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(report_router, prefix="/public/report", tags=["report"])
