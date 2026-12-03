from math import isfinite

from app.errors import RegraNegocioErro
from app.models import (
    CalculoExigenciasRequest,
    CalculoExigenciasResposta,
    ExigenciasNutricionais,
    GrupoGenetico,
    Sexo,
    SistemaProducao,
)


COEFICIENTES_PESO_VAZIO = {
    GrupoGenetico.ZEBUINO: {
        Sexo.MACHO_NAO_CASTRADO: (0.8126, 1.0134, 517),
        Sexo.MACHO_CASTRADO: (0.6241, 1.0608, 433),
        Sexo.FEMEA: (0.611, 1.0667, 402),
    },
    GrupoGenetico.CRUZADO_CORTE: {
        Sexo.MACHO_NAO_CASTRADO: (0.7248, 1.0314, 560),
        Sexo.MACHO_CASTRADO: (0.6586, 1.0499, 482),
        Sexo.FEMEA: (0.6314, 1.0602, 417),
    },
    GrupoGenetico.CRUZADO_LEITE: {
        Sexo.MACHO_NAO_CASTRADO: (0.7248, 1.0314, 616),
        Sexo.MACHO_CASTRADO: (0.6586, 1.0499, 532),
        Sexo.FEMEA: (0.6314, 1.0602, 493),
    },
}


def calcular_exigencias(
    dados: CalculoExigenciasRequest,
) -> CalculoExigenciasResposta:
    pasto = dados.sistema_producao == SistemaProducao.PASTO
    if pasto and (
        dados.grupo_genetico != GrupoGenetico.ZEBUINO
        or dados.sexo != Sexo.MACHO_NAO_CASTRADO
    ):
        raise RegraNegocioErro(
            codigo="CALCULO_NAO_DISPONIVEL",
            mensagem=(
                "No pasto, a planilha calcula somente para macho zebuíno "
                "não castrado."
            ),
        )

    peso = dados.peso_corporal_kg
    ganho = dados.gmd_kg_dia
    suplemento = dados.suplemento_kg_ms_dia
    cruzado_leite = dados.grupo_genetico == GrupoGenetico.CRUZADO_LEITE
    zebuino = dados.grupo_genetico == GrupoGenetico.ZEBUINO

    if pasto:
        fator_vazio, expoente_vazio, peso_maduro = 0.8507, 1.0002, 517
    else:
        fator_vazio, expoente_vazio, peso_maduro = COEFICIENTES_PESO_VAZIO[
            dados.grupo_genetico
        ][dados.sexo]

    peso_jejum = (0.9247 if cruzado_leite else 0.8915) * peso ** (
        1.0085 if cruzado_leite else 1.0151
    )
    peso_vazio = fator_vazio * peso_jejum**expoente_vazio
    peso_vazio_equivalente = peso_vazio / peso_maduro * 517
    ganho_peso_vazio = 0.963 * ganho**1.0151
    peso_metabolico = peso**0.75

    if pasto:
        materia_seca = (
            -0.4684
            + 0.7732 * suplemento
            + 0.0742 * peso_metabolico
            + 0.7953 * ganho
            - 0.9047 * ganho**2
        )
    elif dados.grupo_genetico == GrupoGenetico.ZEBUINO:
        materia_seca = (
            -2.1948 + 0.08338 * peso_metabolico + 3.9328 * ganho - 0.903 * ganho**2
        )
    elif dados.grupo_genetico == GrupoGenetico.CRUZADO_CORTE:
        materia_seca = (
            -0.6273 + 0.06453 * peso_metabolico + 3.871 * ganho - 0.614 * ganho**2
        )
    else:
        materia_seca = (
            -2.8836
            + 0.08435 * peso_metabolico
            + 4.5145 * ganho
            - 0.9631 * ganho**2
        )

    if not isfinite(materia_seca) or materia_seca <= 0 or suplemento > materia_seca:
        raise RegraNegocioErro(
            codigo="RESULTADO_FORA_DO_INTERVALO",
            mensagem=(
                "O consumo estimado deve ser positivo e cobrir o suplemento informado."
            ),
        )

    energia_mantenca = 0.075 * peso_vazio**0.75
    energia_ganho = (
        (0.052 if pasto else 0.061)
        * peso_vazio_equivalente**0.75
        * ganho_peso_vazio ** (1.062 if pasto else 1.035)
    )
    proteina_retida = 1.14 * (energia_ganho / ganho_peso_vazio) ** -1.137
    eficiencia_ganho = 0.327 / (0.539 + proteina_retida)
    fator_mantenca = {
        GrupoGenetico.ZEBUINO: 0.1,
        GrupoGenetico.CRUZADO_CORTE: 0.073,
        GrupoGenetico.CRUZADO_LEITE: 0.01,
    }[dados.grupo_genetico]
    eficiencia_mantenca = (
        0.513 + 0.173 * eficiencia_ganho + fator_mantenca * ganho_peso_vazio
    ) * (0.92 if pasto else 1.0)
    energia_total = (
        energia_mantenca / eficiencia_mantenca + energia_ganho / eficiencia_ganho
    )
    ndt = ((energia_total / materia_seca + 0.3032) / 0.9455) * materia_seca / 4.4
    proteina_mantenca = (3.9 if pasto else 3.6) * peso_jejum**0.75
    proteina_ganho = (
        176.01 * ganho_peso_vazio
        - 0.381 * peso_vazio_equivalente**0.75 * ganho_peso_vazio**1.035
    )
    eficiencia_proteina = (
        84.665 - 0.1179 * peso_vazio_equivalente if peso_jejum < 340 else 47.4
    )
    proteina_total = proteina_mantenca + proteina_ganho / (eficiencia_proteina / 100)
    proteina_bruta = (
        0.2 * (-53.07 + 90.8 * ndt - 3.13 * ndt**2) + 1.25 * proteina_total
    ) / 0.93902 / 1000

    ganho_calcio = (
        ganho_peso_vazio
        * (147 if zebuino else 66)
        * peso_vazio ** (-0.5 if zebuino else -0.32)
        if peso_vazio < (462 if zebuino else 453)
        else 0.0
    )
    ganho_fosforo = (
        ganho_peso_vazio
        * (38.6 if zebuino else 25.4)
        * peso_vazio ** (-0.36 if zebuino else -0.25)
        if peso_vazio < (445 if zebuino else 479)
        else 0.0
    )
    calcio = (11.7 * peso / 1000 + ganho_calcio) / 0.568 / 1000
    fosforo = (13.5 * peso / 1000 + ganho_fosforo) / 0.678 / 1000
    resultados = [materia_seca, ndt, proteina_bruta, calcio, fosforo]
    if any(not isfinite(valor) or valor < 0 for valor in resultados):
        raise RegraNegocioErro(
            codigo="RESULTADO_FORA_DO_INTERVALO",
            mensagem="Os dados geraram resultados fora do intervalo de cálculo.",
        )

    return CalculoExigenciasResposta(
        status="calculo_disponivel",
        exigencias=ExigenciasNutricionais(
            materia_seca_kg_dia=materia_seca,
            ndt_kg_dia=ndt,
            proteina_bruta_kg_dia=proteina_bruta,
            calcio_kg_dia=calcio,
            fosforo_kg_dia=fosforo,
        ),
    )
