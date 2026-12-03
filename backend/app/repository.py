from threading import Lock

from app.errors import RegraNegocioErro
from app.models import (
    AlimentoAtualizacao,
    AlimentoCriacao,
    AlimentoResposta,
    ComposicaoNutricional,
    GrupoAlimento,
)


class RepositorioAlimentos:
    def __init__(self) -> None:
        self._lock = Lock()
        self._proximo_id = 2
        milho = AlimentoResposta(
            id="INS001",
            nome="Milho Moído",
            grupo=GrupoAlimento.INSUMO,
            tipo="Concentrado energético",
            origem_dados="CQBAL 4.0",
            composicao=ComposicaoNutricional(
                ms_percentual=87.88,
                ndt_percentual=86.11,
                pb_percentual=8.96,
                calcio_percentual=0.03,
                fosforo_percentual=0.26,
                ee_percentual=4.0,
                fdn_percentual=13.42,
                fda_percentual=3.69,
            ),
            observacao_fonte="Alimento inicial da planilha NutriBov.",
        )
        self._itens: dict[str, AlimentoResposta] = {milho.id: milho}

    def listar(self) -> list[AlimentoResposta]:
        return list(self._itens.values())

    def buscar(self, alimento_id: str) -> AlimentoResposta:
        alimento = self._itens.get(alimento_id)
        if alimento is None:
            raise RegraNegocioErro(
                codigo="ALIMENTO_NAO_ENCONTRADO",
                mensagem=f"O alimento {alimento_id} não foi encontrado.",
                campo="alimento_id",
                status_code=404,
            )
        return alimento

    def criar(self, dados: AlimentoCriacao) -> AlimentoResposta:
        with self._lock:
            self._validar_nome_unico(dados.nome)
            prefixo = {
                GrupoAlimento.FORRAGEM: "FOR",
                GrupoAlimento.INSUMO: "INS",
                GrupoAlimento.RACAO: "RAC",
                GrupoAlimento.NUCLEO_ADITIVO: "NUC",
            }[dados.grupo]
            alimento_id = f"{prefixo}{self._proximo_id:03d}"
            self._proximo_id += 1
            alimento = AlimentoResposta(id=alimento_id, **dados.model_dump())
            self._itens[alimento_id] = alimento
            return alimento

    def atualizar(
        self,
        alimento_id: str,
        dados: AlimentoAtualizacao,
    ) -> AlimentoResposta:
        with self._lock:
            self.buscar(alimento_id)
            self._validar_nome_unico(dados.nome, ignorar_id=alimento_id)
            alimento = AlimentoResposta(id=alimento_id, **dados.model_dump())
            self._itens[alimento_id] = alimento
            return alimento

    def excluir(self, alimento_id: str) -> None:
        with self._lock:
            self.buscar(alimento_id)
            del self._itens[alimento_id]

    def _validar_nome_unico(self, nome: str, ignorar_id: str | None = None) -> None:
        nome_normalizado = nome.casefold()
        if any(
            item.id != ignorar_id and item.nome.casefold() == nome_normalizado
            for item in self._itens.values()
        ):
            raise RegraNegocioErro(
                codigo="ALIMENTO_JA_CADASTRADO",
                mensagem="Já existe um alimento com esse nome.",
                campo="nome",
                status_code=409,
            )


repositorio_alimentos = RepositorioAlimentos()
