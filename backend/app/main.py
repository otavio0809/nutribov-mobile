from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.errors import instalar_tratadores_de_erro
from app.routers import auth, calculations, foods, health
import os


DESCRIPTION = """
API acadêmica do **Rural Fácil**, aplicativo para balanceamento nutricional de
bovinos de corte.

## Recursos

* Cadastro e consulta de alimentos.
* Cálculo das exigências nutricionais do animal.
* Cálculo da composição, do custo e do fornecimento diário da ração.

As quantidades nutricionais retornadas pelos cálculos usam **kg por animal por
dia**. As fórmulas seguem a planilha fornecida ao projeto.
"""

TAGS_METADATA = [
    {
        "name": "Saúde",
        "description": "Disponibilidade e versão do serviço.",
    },
    {
        "name": "Alimentos",
        "description": "Catálogo de forragens, insumos, rações e aditivos.",
    },
    {
        "name": "Cálculos",
        "description": "Exigências do animal e formulação da ração.",
    },
]


app = FastAPI(
    title="Rural Fácil API",
    summary="API para balanceamento nutricional de bovinos de corte",
    description=DESCRIPTION,
    version="1.0.0",
    contact={"name": "Projeto Rural Fácil"},
    license_info={"name": "Uso acadêmico"},
    openapi_tags=TAGS_METADATA,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in os.getenv(
        "RURAL_FACIL_WEB_ORIGINS", ""
    ).split(",") if origin.strip()],
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

instalar_tratadores_de_erro(app)
app.include_router(auth.router, prefix="/api/v1")
app.include_router(health.router, prefix="/api/v1")
app.include_router(foods.router, prefix="/api/v1")
app.include_router(calculations.router, prefix="/api/v1")
