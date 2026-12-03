from dataclasses import dataclass

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.models import DetalheErro, RespostaErro


@dataclass(slots=True)
class RegraNegocioErro(Exception):
    codigo: str
    mensagem: str
    campo: str | None = None
    status_code: int = 400


def instalar_tratadores_de_erro(app: FastAPI) -> None:
    @app.exception_handler(RegraNegocioErro)
    async def regra_negocio_handler(
        _request: Request,
        exc: RegraNegocioErro,
    ) -> JSONResponse:
        detalhes = []
        if exc.campo:
            detalhes.append(DetalheErro(campo=exc.campo, mensagem=exc.mensagem))
        resposta = RespostaErro(
            codigo=exc.codigo,
            mensagem=exc.mensagem,
            detalhes=detalhes,
        )
        return JSONResponse(status_code=exc.status_code, content=resposta.model_dump())

    @app.exception_handler(RequestValidationError)
    async def validacao_handler(
        _request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        detalhes = [
            DetalheErro(
                campo=".".join(str(item) for item in erro["loc"] if item != "body"),
                mensagem=erro["msg"],
            )
            for erro in exc.errors()
        ]
        resposta = RespostaErro(
            codigo="DADOS_INVALIDOS",
            mensagem="Revise os dados enviados.",
            detalhes=detalhes,
        )
        return JSONResponse(status_code=422, content=resposta.model_dump())


RESPOSTAS_DE_ERRO = {
    400: {
        "model": RespostaErro,
        "description": "Regra de negócio ou combinação de dados inválida.",
    },
    404: {
        "model": RespostaErro,
        "description": "Recurso não encontrado.",
    },
    409: {
        "model": RespostaErro,
        "description": "Conflito com um recurso já cadastrado.",
    },
    422: {
        "model": RespostaErro,
        "description": "Erro de validação dos campos enviados.",
    },
}
