from contextlib import closing
from hashlib import scrypt
from hmac import compare_digest
import os
from pathlib import Path
from secrets import token_hex
import sqlite3
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.errors import RESPOSTAS_DE_ERRO, RegraNegocioErro


router = APIRouter(prefix="/auth", tags=["Autenticação"])


class Credenciais(BaseModel):
    usuario: str = Field(min_length=3, max_length=40, pattern=r"^[a-zA-Z0-9_.-]+$")
    senha: str = Field(min_length=8, max_length=128)


class Conta(BaseModel):
    id: str
    usuario: str


def abrir_banco() -> sqlite3.Connection:
    padrao = Path(__file__).resolve().parents[2] / "rural-facil.sqlite3"
    banco = sqlite3.connect(os.getenv("RURAL_FACIL_DB", str(padrao)))
    banco.execute(
        """CREATE TABLE IF NOT EXISTS contas (
            id TEXT PRIMARY KEY, usuario TEXT UNIQUE NOT NULL,
            salt TEXT NOT NULL, hash_senha BLOB NOT NULL
        )"""
    )
    return banco


def derivar_senha(senha: str, salt: str) -> bytes:
    return scrypt(senha.encode(), salt=bytes.fromhex(salt),
                  n=2**17, r=8, p=1, maxmem=192 * 1024**2)


@router.post("/cadastro", response_model=Conta, status_code=201,
             responses={code: RESPOSTAS_DE_ERRO[code] for code in (409, 422)},
             summary="Cadastrar conta")
def cadastrar(dados: Credenciais) -> Conta:
    conta = Conta(id=token_hex(16), usuario=dados.usuario.lower())
    salt = token_hex(16)
    hash_senha = derivar_senha(dados.senha, salt)
    try:
        with closing(abrir_banco()) as banco, banco:
            banco.execute("INSERT INTO contas VALUES (?, ?, ?, ?)",
                          (conta.id, conta.usuario, salt, hash_senha))
    except sqlite3.IntegrityError as erro:
        raise RegraNegocioErro("USUARIO_EXISTENTE", "Esse usuário já está cadastrado.",
                               "usuario", 409) from erro
    return conta


@router.post("/login", response_model=Conta,
             responses={401: {"model": RESPOSTAS_DE_ERRO[400]["model"],
                               "description": "Credenciais inválidas."},
                        422: RESPOSTAS_DE_ERRO[422]},
             summary="Validar credenciais e identificar a conta")
def entrar(dados: Credenciais) -> Conta:
    usuario = dados.usuario.lower()
    with closing(abrir_banco()) as banco:
        registro = banco.execute(
            "SELECT id, salt, hash_senha FROM contas WHERE usuario = ?", (usuario,)
        ).fetchone()
    salt = registro[1] if registro else "0" * 32
    tentativa = derivar_senha(dados.senha, salt)
    if not registro or not compare_digest(tentativa, registro[2]):
        raise RegraNegocioErro("CREDENCIAIS_INVALIDAS", "Usuário ou senha inválidos.",
                               status_code=401)
    return Conta(id=registro[0], usuario=usuario)
