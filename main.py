import os
from contextlib import asynccontextmanager

import asyncpg
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from postgres_repository import PostgresTaskRepository
from routers.tasks import router as tasks_router

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    pool = await asyncpg.create_pool(os.environ["DATABASE_URL"])
    app.state.repo = PostgresTaskRepository(pool)
    try:
        yield
    finally:
        await pool.close()


app = FastAPI(title="Task API", version="2.0", lifespan=lifespan)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={"error": exc.detail})


@app.get("/", description="API info: name, version, available endpoints.")
async def root():
    return {"name": "Task API", "version": "2.0", "endpoints": ["/tasks"]}


@app.get("/health", description="Liveness check for the server.")
async def health():
    return {"status": "ok"}


app.include_router(tasks_router)
