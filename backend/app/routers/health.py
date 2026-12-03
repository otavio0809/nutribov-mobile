from fastapi import APIRouter

from app.models import RespostaSaude


router = APIRouter(tags=["Saúde"])


@router.get(
    "/health",
    response_model=RespostaSaude,
    summary="Verificar disponibilidade da API",
    description="Retorna o estado, o nome e a versão do serviço.",
    operation_id="verificar_saude",
)
def verificar_saude() -> RespostaSaude:
    return RespostaSaude(status="online", servico="Rural Fácil API", versao="1.0.0")
