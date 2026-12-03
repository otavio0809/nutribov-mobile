# Documentação da NutriBov API

## Visão geral

A NutriBov API disponibiliza o catálogo de alimentos, o cálculo de exigências
nutricionais e o cálculo de formulações. O contrato segue OpenAPI 3.1 e usa JSON
em todas as requisições e respostas com conteúdo.

Ao executar a aplicação localmente, a documentação interativa fica disponível
em:

- Swagger UI em `http://127.0.0.1:8000/docs`
- ReDoc em `http://127.0.0.1:8000/redoc`
- OpenAPI JSON em `http://127.0.0.1:8000/openapi.json`

O prefixo das rotas da primeira versão é `/api/v1`.

Para o Flutter Web, a URL-base local é
`http://127.0.0.1:8000/api/v1`. No emulador Android, use
`http://10.0.2.2:8000/api/v1`, pois esse endereço encaminha para o computador
que está executando o FastAPI.

## Endpoints

| Método | Rota | Sucesso | Finalidade |
|---|---|---:|---|
| GET | `/api/v1/health` | 200 | Verificar disponibilidade da API |
| GET | `/api/v1/alimentos` | 200 | Listar e filtrar alimentos |
| GET | `/api/v1/alimentos/{alimento_id}` | 200 | Consultar um alimento |
| POST | `/api/v1/alimentos` | 201 | Cadastrar um alimento |
| PUT | `/api/v1/alimentos/{alimento_id}` | 200 | Atualizar um alimento |
| DELETE | `/api/v1/alimentos/{alimento_id}` | 204 | Excluir um alimento |
| POST | `/api/v1/exigencias/calcular` | 200 | Calcular exigências nutricionais |
| POST | `/api/v1/formulacoes/calcular` | 200 | Calcular composição e custo da ração |

## Cálculo de exigências

### Request

```json
{
  "sistema_producao": "Pasto",
  "grupo_genetico": "Zebuíno",
  "sexo": "Macho não castrado",
  "peso_corporal_kg": 400,
  "gmd_kg_dia": 1.25,
  "suplemento_kg_ms_dia": 0.5
}
```

### Response 200

```json
{
  "status": "calculo_disponivel",
  "exigencias": {
    "materia_seca_kg_dia": 6.135381007,
    "ndt_kg_dia": 5.398704607,
    "proteina_bruta_kg_dia": 1.025344325,
    "calcio_kg_dia": 0.025382367,
    "fosforo_kg_dia": 0.016466601
  }
}
```

## Cálculo de formulação

### Request

```json
{
  "nome": "Ração de exemplo",
  "data": "2026-11-20",
  "observacao": "Formulação acadêmica",
  "consumo_suplemento_kg_ms_dia": 0.5,
  "ingredientes": [
    {
      "alimento_id": "INS001",
      "quantidade_kg": 100,
      "preco_por_kg": 2.0
    }
  ]
}
```

### Response 200

```json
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
      "fosforo_kg": 0.228488
    }
  },
  "fornecimento_diario": {
    "quantidade_materia_natural_kg_dia": 0.5689576695,
    "custo_reais_dia": 1.137915339,
    "nutrientes": {
      "materia_seca_kg": 0.5,
      "ndt_kg": 0.43055,
      "proteina_bruta_kg": 0.0448,
      "calcio_kg": 0.00015,
      "fosforo_kg": 0.0013
    }
  }
}
```

## Respostas de erro

Todas as falhas seguem a mesma estrutura.

```json
{
  "codigo": "DADOS_INVALIDOS",
  "mensagem": "Revise os dados enviados.",
  "detalhes": [
    {
      "campo": "peso_corporal_kg",
      "mensagem": "Input should be greater than 0"
    }
  ]
}
```

| Status | Significado |
|---:|---|
| 400 | Combinação inválida ou regra de negócio indisponível |
| 404 | Alimento não encontrado |
| 409 | Alimento com o mesmo nome já cadastrado |
| 422 | Campo ausente, tipo incorreto ou valor fora dos limites |

## Observações de implementação

O catálogo deste mock fica em memória e começa com o Milho Moído da planilha.
Os dados cadastrados são reiniciados quando o servidor é encerrado. As fórmulas
de exigências e formulação foram traduzidas da planilha para permitir que o
Swagger execute exemplos reais durante a apresentação.

Esta versão acadêmica local não exige autenticação. Uma versão publicada deverá
definir autenticação e armazenamento persistente antes de ser usada por vários
usuários.
