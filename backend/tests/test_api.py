from fastapi.testclient import TestClient
from pytest import approx

from app.main import app


client = TestClient(app)


def test_health() -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "online"


def test_listar_alimentos_inclui_milho() -> None:
    response = client.get("/api/v1/alimentos")
    assert response.status_code == 200
    assert response.json()["itens"][0]["id"] == "INS001"


def test_calculo_reproduz_exemplo_da_planilha() -> None:
    response = client.post(
        "/api/v1/exigencias/calcular",
        json={
            "sistema_producao": "Pasto",
            "grupo_genetico": "Zebuíno",
            "sexo": "Macho não castrado",
            "peso_corporal_kg": 400,
            "gmd_kg_dia": 1.25,
            "suplemento_kg_ms_dia": 0.5,
        },
    )
    assert response.status_code == 200
    exigencias = response.json()["exigencias"]
    assert exigencias["materia_seca_kg_dia"] == approx(6.135381007, abs=1e-7)
    assert exigencias["ndt_kg_dia"] == approx(5.398704607, abs=1e-7)
    assert exigencias["proteina_bruta_kg_dia"] == approx(1.025344325, abs=1e-7)
    assert exigencias["calcio_kg_dia"] == approx(0.02538236672, abs=1e-7)
    assert exigencias["fosforo_kg_dia"] == approx(0.01646660117, abs=1e-7)


def test_perfil_de_pasto_indisponivel_retorna_erro_documentado() -> None:
    response = client.post(
        "/api/v1/exigencias/calcular",
        json={
            "sistema_producao": "Pasto",
            "grupo_genetico": "Zebuíno",
            "sexo": "Fêmea",
            "peso_corporal_kg": 400,
            "gmd_kg_dia": 1.25,
            "suplemento_kg_ms_dia": 0.5,
        },
    )
    assert response.status_code == 400
    assert response.json()["codigo"] == "CALCULO_NAO_DISPONIVEL"


def test_validacao_retorna_formato_padronizado() -> None:
    response = client.post(
        "/api/v1/exigencias/calcular",
        json={
            "sistema_producao": "Pasto",
            "grupo_genetico": "Zebuíno",
            "sexo": "Macho não castrado",
            "peso_corporal_kg": -1,
            "gmd_kg_dia": 1.25,
            "suplemento_kg_ms_dia": 0.5,
        },
    )
    assert response.status_code == 422
    assert response.json()["codigo"] == "DADOS_INVALIDOS"
    assert response.json()["detalhes"][0]["campo"] == "peso_corporal_kg"


def test_formulacao_reproduz_exemplo_do_milho() -> None:
    response = client.post(
        "/api/v1/formulacoes/calcular",
        json={
            "nome": "Ração de exemplo",
            "consumo_suplemento_kg_ms_dia": 0.5,
            "ingredientes": [
                {
                    "alimento_id": "INS001",
                    "quantidade_kg": 100,
                    "preco_por_kg": 2,
                }
            ],
        },
    )
    assert response.status_code == 200
    resultado = response.json()
    assert resultado["lote"]["composicao_lote"]["materia_seca_kg"] == approx(87.88)
    assert resultado["lote"]["custo_total_reais"] == approx(200)
    assert resultado["fornecimento_diario"][
        "quantidade_materia_natural_kg_dia"
    ] == approx(0.5689576695)


def test_openapi_documenta_rotas_exemplos_e_erros() -> None:
    schema = client.get("/openapi.json").json()
    path = schema["paths"]["/api/v1/exigencias/calcular"]["post"]
    assert path["summary"] == "Calcular exigências nutricionais"
    assert "400" in path["responses"]
    assert "422" in path["responses"]
    request_schema = schema["components"]["schemas"]["CalculoExigenciasRequest"]
    assert request_schema["examples"][0]["peso_corporal_kg"] == 400
