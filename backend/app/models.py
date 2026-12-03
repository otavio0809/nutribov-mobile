from datetime import date
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, model_validator


class SistemaProducao(StrEnum):
    PASTO = "Pasto"
    CONFINAMENTO = "Confinamento"


class GrupoGenetico(StrEnum):
    ZEBUINO = "Zebuíno"
    CRUZADO_CORTE = "Cruzado de corte"
    CRUZADO_LEITE = "Cruzado de leite"


class Sexo(StrEnum):
    MACHO_NAO_CASTRADO = "Macho não castrado"
    MACHO_CASTRADO = "Macho castrado"
    FEMEA = "Fêmea"


class GrupoAlimento(StrEnum):
    FORRAGEM = "Forragem"
    INSUMO = "Insumo"
    RACAO = "Ração"
    NUCLEO_ADITIVO = "Núcleo / aditivo"


class DetalheErro(BaseModel):
    campo: str | None = Field(None, description="Campo relacionado ao erro.")
    mensagem: str = Field(description="Descrição legível do problema.")


class RespostaErro(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "codigo": "DADOS_INVALIDOS",
                    "mensagem": "Revise os dados enviados.",
                    "detalhes": [
                        {
                            "campo": "peso_corporal_kg",
                            "mensagem": "O valor deve ser maior que zero.",
                        }
                    ],
                }
            ]
        }
    )

    codigo: str = Field(examples=["DADOS_INVALIDOS"])
    mensagem: str = Field(examples=["Revise os dados enviados."])
    detalhes: list[DetalheErro] = Field(default_factory=list)


class RespostaSaude(BaseModel):
    status: str = Field(examples=["online"])
    servico: str = Field(examples=["NutriBov API"])
    versao: str = Field(examples=["1.0.0"])


class ComposicaoNutricional(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "ms_percentual": 87.88,
                    "ndt_percentual": 86.11,
                    "pb_percentual": 8.96,
                    "calcio_percentual": 0.03,
                    "fosforo_percentual": 0.26,
                    "ee_percentual": 4.0,
                    "fdn_percentual": 13.42,
                    "fda_percentual": 3.69,
                }
            ]
        }
    )

    ms_percentual: float = Field(gt=0, le=100, description="Matéria seca na matéria natural.")
    ndt_percentual: float = Field(ge=0, le=100, description="NDT na matéria seca.")
    pb_percentual: float = Field(ge=0, le=100, description="Proteína bruta na matéria seca.")
    calcio_percentual: float = Field(ge=0, le=100, description="Cálcio na matéria seca.")
    fosforo_percentual: float = Field(ge=0, le=100, description="Fósforo na matéria seca.")
    ee_percentual: float | None = Field(None, ge=0, le=100)
    fdn_percentual: float | None = Field(None, ge=0, le=100)
    fda_percentual: float | None = Field(None, ge=0, le=100)
    nitrogenio_percentual: float | None = Field(None, ge=0, le=100)


class AlimentoBase(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        json_schema_extra={
            "examples": [
                {
                    "nome": "Milho Moído",
                    "grupo": "Insumo",
                    "tipo": "Concentrado energético",
                    "origem_dados": "CQBAL 4.0",
                    "fabricante": None,
                    "composicao": {
                        "ms_percentual": 87.88,
                        "ndt_percentual": 86.11,
                        "pb_percentual": 8.96,
                        "calcio_percentual": 0.03,
                        "fosforo_percentual": 0.26,
                        "ee_percentual": 4.0,
                        "fdn_percentual": 13.42,
                        "fda_percentual": 3.69,
                    },
                    "observacao_fonte": "Valor de referência da planilha.",
                }
            ]
        },
    )

    nome: str = Field(min_length=2, max_length=120)
    grupo: GrupoAlimento
    tipo: str = Field(min_length=2, max_length=80)
    origem_dados: str = Field(min_length=2, max_length=120)
    fabricante: str | None = Field(None, max_length=120)
    composicao: ComposicaoNutricional
    dose_recomendada: float | None = Field(None, ge=0)
    unidade_dose: str | None = Field(None, max_length=40)
    observacao_fonte: str | None = Field(None, max_length=500)

    @model_validator(mode="after")
    def validar_dose(self) -> "AlimentoBase":
        if self.dose_recomendada is not None and not self.unidade_dose:
            raise ValueError("unidade_dose é obrigatória quando há dose_recomendada")
        return self


class AlimentoCriacao(AlimentoBase):
    pass


class AlimentoAtualizacao(AlimentoBase):
    pass


class AlimentoResposta(AlimentoBase):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "id": "INS001",
                    "nome": "Milho Moído",
                    "grupo": "Insumo",
                    "tipo": "Concentrado energético",
                    "origem_dados": "CQBAL 4.0",
                    "fabricante": None,
                    "composicao": {
                        "ms_percentual": 87.88,
                        "ndt_percentual": 86.11,
                        "pb_percentual": 8.96,
                        "calcio_percentual": 0.03,
                        "fosforo_percentual": 0.26,
                    },
                    "dose_recomendada": None,
                    "unidade_dose": None,
                    "observacao_fonte": "Valor de referência da planilha.",
                }
            ]
        }
    )

    id: str = Field(examples=["INS001"])


class ListaAlimentosResposta(BaseModel):
    itens: list[AlimentoResposta]
    total: int = Field(ge=0)


class CalculoExigenciasRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "sistema_producao": "Pasto",
                    "grupo_genetico": "Zebuíno",
                    "sexo": "Macho não castrado",
                    "peso_corporal_kg": 400,
                    "gmd_kg_dia": 1.25,
                    "suplemento_kg_ms_dia": 0.5,
                }
            ]
        }
    )

    sistema_producao: SistemaProducao
    grupo_genetico: GrupoGenetico
    sexo: Sexo
    peso_corporal_kg: float = Field(gt=0, le=1500)
    gmd_kg_dia: float = Field(gt=0, le=5)
    suplemento_kg_ms_dia: float = Field(ge=0, le=30)


class ExigenciasNutricionais(BaseModel):
    materia_seca_kg_dia: float
    ndt_kg_dia: float
    proteina_bruta_kg_dia: float
    calcio_kg_dia: float
    fosforo_kg_dia: float


class CalculoExigenciasResposta(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "status": "calculo_disponivel",
                    "exigencias": {
                        "materia_seca_kg_dia": 6.135381007,
                        "ndt_kg_dia": 5.398704607,
                        "proteina_bruta_kg_dia": 1.025344325,
                        "calcio_kg_dia": 0.025382367,
                        "fosforo_kg_dia": 0.016466601,
                    },
                }
            ]
        }
    )

    status: str = Field(examples=["calculo_disponivel"])
    exigencias: ExigenciasNutricionais


class IngredienteFormulacao(BaseModel):
    alimento_id: str = Field(examples=["INS001"])
    quantidade_kg: float = Field(gt=0, examples=[100])
    preco_por_kg: float = Field(ge=0, examples=[2.0])


class CalculoFormulacaoRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "nome": "Ração de exemplo",
                    "data": "2026-11-20",
                    "observacao": "Formulação acadêmica",
                    "consumo_suplemento_kg_ms_dia": 0.5,
                    "ingredientes": [
                        {
                            "alimento_id": "INS001",
                            "quantidade_kg": 100,
                            "preco_por_kg": 2.0,
                        }
                    ],
                }
            ]
        }
    )

    nome: str | None = Field(None, max_length=120)
    data: date | None = None
    observacao: str | None = Field(None, max_length=500)
    consumo_suplemento_kg_ms_dia: float | None = Field(None, gt=0, le=30)
    ingredientes: list[IngredienteFormulacao] = Field(min_length=1, max_length=15)


class NutrientesMassa(BaseModel):
    materia_seca_kg: float
    ndt_kg: float
    proteina_bruta_kg: float
    calcio_kg: float
    fosforo_kg: float


class ResumoLote(BaseModel):
    quantidade_total_kg: float
    custo_total_reais: float
    custo_por_kg_reais: float
    composicao_lote: NutrientesMassa


class FornecimentoDiario(BaseModel):
    quantidade_materia_natural_kg_dia: float
    custo_reais_dia: float
    nutrientes: NutrientesMassa


class CalculoFormulacaoResposta(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "nome": "Ração de exemplo",
                    "lote": {
                        "quantidade_total_kg": 100,
                        "custo_total_reais": 200,
                        "custo_por_kg_reais": 2,
                        "composicao_lote": {
                            "materia_seca_kg": 87.88,
                            "ndt_kg": 75.673468,
                            "proteina_bruta_kg": 7.874048,
                            "calcio_kg": 0.026364,
                            "fosforo_kg": 0.228488,
                        },
                    },
                    "fornecimento_diario": {
                        "quantidade_materia_natural_kg_dia": 0.5689576695,
                        "custo_reais_dia": 1.137915339,
                        "nutrientes": {
                            "materia_seca_kg": 0.5,
                            "ndt_kg": 0.43055,
                            "proteina_bruta_kg": 0.0448,
                            "calcio_kg": 0.00015,
                            "fosforo_kg": 0.0013,
                        },
                    },
                }
            ]
        }
    )

    nome: str | None
    lote: ResumoLote
    fornecimento_diario: FornecimentoDiario | None
