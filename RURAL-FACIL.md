# Rural Fácil Consultoria Pecuária

O projeto aplica a paleta, a marca e a tipografia Montserrat da referência visual.
As telas Início, Animal, Alimentos e Ração mantêm seus fluxos. A autenticação
usa uma View, um ViewModel e um repositório HTTP.

## Executar no Windows

No PowerShell, a partir da raiz do projeto:

```powershell
cd backend
py -3.12 -m venv .venv-rural
.\.venv-rural\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.txt
.\.venv-rural\Scripts\python.exe -m uvicorn main:app --reload
```

Em outro terminal, na raiz do Flutter, execute `flutter pub get` e então
`flutter run -d chrome` ou selecione o emulador no Android Studio e execute o app
em modo debug. Abra `http://127.0.0.1:8000/docs` para consultar o contrato.

## Contas e dados

- `POST /api/v1/auth/cadastro` recebe `usuario` e `senha` e retorna `201`
  com `id` e `usuario`. Um nome duplicado retorna `409`.
- `POST /api/v1/auth/login` usa os mesmos campos e retorna `200` com a
  identificação da conta. Credenciais incorretas retornam `401`.
- As contas persistem em SQLite. Defina `RURAL_FACIL_DB` com o caminho para um
  volume persistente em hospedagem. A sessão do app dura até sair ou reabrir
  a página. O catálogo usa uma chave por conta no dispositivo, sem sincronização
  entre navegadores ou migração automática do catálogo antigo.
- O cadastro e o login liberam as telas do app. As rotas acadêmicas de
  catálogo e cálculos da API são independentes da sessão do Flutter.

## Publicar a versão web autenticada

Hospede o FastAPI em HTTPS. Configure `RURAL_FACIL_WEB_ORIGINS` no backend
com `https://otavio0809.github.io`. Configure a variável de repositório
`RURAL_FACIL_API_URL` no GitHub Actions com a URL HTTPS da API incluindo
`/api/v1`, sem barra final. O workflow usa essa variável ao compilar e interrompe
a publicação quando o endereço está ausente. Para disponibilizar o cadastro
publicamente, configure limitação de tentativas nas rotas de autenticação no
serviço de hospedagem.
