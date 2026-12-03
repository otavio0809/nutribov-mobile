Rural Fácil
O Rural Fácil é um aplicativo para auxiliar no manejo alimentar de bovinos de corte. O projeto foi desenvolvido para a disciplina de Dispositivos Móveis 2, do curso de Engenharia de Software.

A ideia surgiu de uma planilha de balanceamento nutricional. Na planilha, os dados do animal, a composição dos alimentos e a formulação da ração ficam em abas diferentes. No aplicativo, esse processo foi dividido em telas para que o usuário consiga informar os dados do animal, consultar o catálogo de alimentos e conferir o resultado da formulação pelo celular.

O projeto começou com o nome NutriBov e passou a adotar o nome e a identidade visual da Rural Fácil Consultoria Pecuária. A mudança trouxe a marca, a paleta de cores e a tipografia Montserrat para as telas do aplicativo.
O que o aplicativo faz
- Animal — calcula as exigências nutricionais com base no peso corporal, no ganho diário desejado, no sistema de produção, no sexo e no grupo genético. Os cálculos seguem as fórmulas BR-Corte presentes na planilha de referência.
- Alimentos — permite cadastrar, consultar, editar e excluir ingredientes, incluindo informações como matéria seca, proteína bruta, NDT, cálcio e fósforo.
- Ração — permite selecionar ingredientes, informar quantidades e preços e calcular a composição, o custo e o fornecimento diário da ração.
- Cadastro e login — permite criar uma conta com usuário e senha. Cada conta tem um catálogo próprio no dispositivo ou navegador em que o aplicativo está sendo usado.
Como foi desenvolvido
A interface foi criada em Flutter, com Dart, usando o Android Studio. O projeto segue a arquitetura MVVM. As Views exibem os dados e recebem as ações do usuário. Os ViewModels controlam o estado das telas. As regras de cálculo ficam na camada de domínio, e os repositórios cuidam da comunicação com a API e do armazenamento local.

O design system reúne as cores, a tipografia e os componentes reutilizados nas telas, como campos, botões, cartões e avisos. Isso mantém a identidade visual consistente e facilita alterações no tema.

O backend foi desenvolvido em Python com FastAPI e fica na pasta backend/. As contas são armazenadas em SQLite, com as senhas protegidas por hash. A documentação OpenAPI descreve as rotas, os dados enviados e as respostas da API. O Swagger permite consultar e testar essas rotas no navegador.

Os cálculos do app são executados no Flutter. O cadastro e o login dependem da API em execução. Os alimentos cadastrados ficam salvos localmente por conta.
Como executar no Windows
Na raiz do projeto, abra o PowerShell e inicie o backend. Na primeira execução, crie o ambiente com Python 3.12 e instale as dependências.
cd backend
py -3.12 -m venv .venv-rural
.\.venv-rural\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.txt
.\.venv-rural\Scripts\python.exe -m uvicorn main:app --reload

Com o servidor rodando, a documentação fica disponível no Swagger.

Abra outro terminal na raiz do projeto Flutter e execute:
flutter pub get
flutter run

No Android Studio, também é possível selecionar o emulador e clicar em Run. Na primeira abertura do aplicativo, selecione Criar conta para cadastrar um usuário e uma senha.