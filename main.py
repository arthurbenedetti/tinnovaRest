from contextlib import asynccontextmanager
import requests
import uvicorn
import os 
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()
from app.exceptions.exceptions import BaseAPIException
from app.exceptions.http_handler import base_api_exception_handler, format_http_error
from app.infrastructure import logger
from app.api.controllers.vehicles_controller import router as vehicles_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.config_access_log()
    yield

app = FastAPI(
    title="VehiclesAPI",
    description="Vehicle's API",
    version="1.0.0",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
    redoc_url=None,
    lifespan=lifespan
)

allowed_urls = os.getenv('ALLOW_ORIGINS').split(",") ## Obtendo URLs permitidas a partir das variáveis de ambiente

## Configurando o middleware de CORS para permitir origens específicas, credenciais e métodos HTTP
app.add_middleware(
    CORSMiddleware,
    allow_origins = allowed_urls, ## Permitir rotas
    allow_credentials = True,
    allow_methods = ["*"], ## Permitir todos os métodos HTTP
    allow_headers = [
       "Content-Type",
       "Authorization",
       "X-Requested-With",
       "X-Frame-Options",
       "X-Content-Type-Options",
       "X-XSS-Protection",
       "X-Download-Options",
       "Strict-Transport-Security",
       "Referrer-Policy",
       "Content-Security-Policy",
       "Cross-Origin-Embedder-Policy",
       "Cross-Origin-Opener-Policy",
       "Cross-Origin-Resource-Policy",
       "Clear-Site-Data",
       "Cache-Control",
       "Origin-Agent-Cluster"
    ]
)

@app.exception_handler(requests.exceptions.HTTPError)
async def http_error_handler(request: Request, exc: requests.exceptions.HTTPError):
    return format_http_error(exc)

app.add_exception_handler(BaseAPIException, base_api_exception_handler)

# Include routers
app.include_router(vehicles_router, prefix="/api")

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)