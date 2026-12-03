from fastapi import APIRouter, Query, Response, status

from app.errors import RESPOSTAS_DE_ERRO
from app.models import (
    AlimentoAtualizacao,
    AlimentoCriacao,
    AlimentoResposta,
    GrupoAlimento,
    ListaAlimentosResposta,
)
from app.repository import repositorio_alimentos


router = APIRouter(prefix="/alimentos", tags=["Alimentos"])


@router.get(
    "",
    response_model=ListaAlimentosResposta,
    summary="Listar alimentos",
    description="Lista o catálogo e permite filtrar por grupo e por parte do nome.",
    operation_id="listar_alimentos",
)
def listar_alimentos(
    grupo: GrupoAlimento | None = Query(None, description="Grupo do alimento."),
    busca: str | None = Query(None, min_length=1, description="Trecho do nome."),
) -> ListaAlimentosResposta:
    itens = repositorio_alimentos.listar()
    if grupo is not None:
        itens = [item for item in itens if item.grupo == grupo]
    if busca is not None:
        busca_normalizada = busca.casefold()
        itens = [item for item in itens if busca_normalizada in item.nome.casefold()]
    return ListaAlimentosResposta(itens=itens, total=len(itens))


@router.get(
    "/{alimento_id}",
    response_model=AlimentoResposta,
    responses=RESPOSTAS_DE_ERRO,
    summary="Consultar alimento",
    description="Retorna a identificação e a composição nutricional de um alimento.",
    operation_id="consultar_alimento",
)
def consultar_alimento(alimento_id: str) -> AlimentoResposta:
    return repositorio_alimentos.buscar(alimento_id)


@router.post(
    "",
    response_model=AlimentoResposta,
    status_code=status.HTTP_201_CREATED,
    responses=RESPOSTAS_DE_ERRO,
    summary="Cadastrar alimento",
    description="Cadastra uma forragem, insumo, ração, núcleo ou aditivo.",
    operation_id="cadastrar_alimento",
)
def cadastrar_alimento(dados: AlimentoCriacao) -> AlimentoResposta:
    return repositorio_alimentos.criar(dados)


@router.put(
    "/{alimento_id}",
    response_model=AlimentoResposta,
    responses=RESPOSTAS_DE_ERRO,
    summary="Atualizar alimento",
    description="Substitui todos os dados de um alimento existente.",
    operation_id="atualizar_alimento",
)
def atualizar_alimento(
    alimento_id: str,
    dados: AlimentoAtualizacao,
) -> AlimentoResposta:
    return repositorio_alimentos.atualizar(alimento_id, dados)


@router.delete(
    "/{alimento_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=RESPOSTAS_DE_ERRO,
    summary="Excluir alimento",
    description="Remove um alimento do catálogo em memória.",
    operation_id="excluir_alimento",
)
def excluir_alimento(alimento_id: str) -> Response:
    repositorio_alimentos.excluir(alimento_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
