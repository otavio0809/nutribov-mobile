from app.errors import RegraNegocioErro
from app.models import (
    CalculoFormulacaoRequest,
    CalculoFormulacaoResposta,
    FornecimentoDiario,
    NutrientesMassa,
    ResumoLote,
)
from app.repository import RepositorioAlimentos


def calcular_formulacao(
    dados: CalculoFormulacaoRequest,
    repositorio: RepositorioAlimentos,
) -> CalculoFormulacaoResposta:
    quantidade_total = 0.0
    custo_total = 0.0
    materia_seca = 0.0
    ndt = 0.0
    proteina_bruta = 0.0
    calcio = 0.0
    fosforo = 0.0

    for ingrediente in dados.ingredientes:
        alimento = repositorio.buscar(ingrediente.alimento_id)
        composicao = alimento.composicao
        quantidade_total += ingrediente.quantidade_kg
        custo_total += ingrediente.quantidade_kg * ingrediente.preco_por_kg
        ms_ingrediente = ingrediente.quantidade_kg * composicao.ms_percentual / 100
        materia_seca += ms_ingrediente
        ndt += ms_ingrediente * composicao.ndt_percentual / 100
        proteina_bruta += ms_ingrediente * composicao.pb_percentual / 100
        calcio += ms_ingrediente * composicao.calcio_percentual / 100
        fosforo += ms_ingrediente * composicao.fosforo_percentual / 100

    if materia_seca <= 0:
        raise RegraNegocioErro(
            codigo="FORMULACAO_INVALIDA",
            mensagem="A formulação deve fornecer matéria seca maior que zero.",
        )

    composicao_lote = NutrientesMassa(
        materia_seca_kg=materia_seca,
        ndt_kg=ndt,
        proteina_bruta_kg=proteina_bruta,
        calcio_kg=calcio,
        fosforo_kg=fosforo,
    )
    custo_por_kg = custo_total / quantidade_total
    fornecimento = None
    if dados.consumo_suplemento_kg_ms_dia is not None:
        fator_diario = dados.consumo_suplemento_kg_ms_dia / materia_seca
        quantidade_diaria = quantidade_total * fator_diario
        fornecimento = FornecimentoDiario(
            quantidade_materia_natural_kg_dia=quantidade_diaria,
            custo_reais_dia=quantidade_diaria * custo_por_kg,
            nutrientes=NutrientesMassa(
                materia_seca_kg=materia_seca * fator_diario,
                ndt_kg=ndt * fator_diario,
                proteina_bruta_kg=proteina_bruta * fator_diario,
                calcio_kg=calcio * fator_diario,
                fosforo_kg=fosforo * fator_diario,
            ),
        )

    return CalculoFormulacaoResposta(
        nome=dados.nome,
        lote=ResumoLote(
            quantidade_total_kg=quantidade_total,
            custo_total_reais=custo_total,
            custo_por_kg_reais=custo_por_kg,
            composicao_lote=composicao_lote,
        ),
        fornecimento_diario=fornecimento,
    )
