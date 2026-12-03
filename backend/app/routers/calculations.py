from fastapi import APIRouter

from app.errors import RESPOSTAS_DE_ERRO
from app.models import (
    CalculoExigenciasRequest,
    CalculoExigenciasResposta,
    CalculoFormulacaoRequest,
    CalculoFormulacaoResposta,
)
from app.repository import repositorio_alimentos
from app.services.formulation import calcular_formulacao
from app.services.nutrition import calcular_exigencias


router = APIRouter(tags=["Cálculos"])


@router.post(
    "/exigencias/calcular",
    response_model=CalculoExigenciasResposta,
    responses=RESPOSTAS_DE_ERRO,
    summary="Calcular exigências nutricionais",
    description=(
        "Calcula MS, NDT, PB, cálcio e fósforo em kg por animal por dia, "
        "usando as equações traduzidas da planilha BR-Corte."
    ),
    operation_id="calcular_exigencias_nutricionais",
)
def calcular_exigencias_nutricionais(
    dados: CalculoExigenciasRequest,
) -> CalculoExigenciasResposta:
    return calcular_exigencias(dados)


@router.post(
    "/formulacoes/calcular",
    response_model=CalculoFormulacaoResposta,
    responses=RESPOSTAS_DE_ERRO,
    summary="Calcular formulação",
    description=(
        "Calcula a composição e o custo de um lote. Quando o consumo de "
        "suplemento é informado, também calcula o fornecimento diário."
    ),
    operation_id="calcular_formulacao_racao",
)
def calcular_formulacao_racao(
    dados: CalculoFormulacaoRequest,
) -> CalculoFormulacaoResposta:
    return calcular_formulacao(dados, repositorio_alimentos)
