from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import init_db
# 显式导入所有模型，确保 init_db 时被 metadata 注册
from app.models.company import Company  # noqa: F401
from app.models.history import SearchHistory  # noqa: F401
from app.api.company import router as company_router
from app.api.history import router as history_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="JobCheck API",
    description="企业健康度查询 - 面向求职者",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(company_router)
app.include_router(history_router)


@app.get("/health")
async def health():
    return {"status": "ok"}
