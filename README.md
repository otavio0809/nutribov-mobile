# Rural Fácil

Veja [RURAL-FACIL.md](RURAL-FACIL.md) para iniciar o backend de autenticação, testar o cadastro e configurar a publicação web.

Aplicativo Flutter para Dispositivos Móveis 2, no 6º período de Engenharia de Software. O NutriBov implementa o catálogo, o cálculo de exigências e a formulação da planilha **MANEJO ALIMENTAR BOVINOCULTURA CORTE.xlsx**.

## Executar no Android Studio

1. Extraia o ZIP e abra a pasta `nutribov` (a que contém `pubspec.yaml`) no Android Studio com os plugins Flutter e Dart.
2. Use Flutter 3.38 ou mais recente, com o SDK do Android configurado. Abra um emulador Android ou conecte um aparelho com depuração USB.
3. No terminal do projeto, execute `flutter doctor` para checar seu ambiente, `flutter pub get` para instalar as dependências e `flutter run` para iniciar o app. Também é possível usar **Run** com o arquivo `lib/main.dart`.
4. Para verificar o projeto localmente, execute `flutter analyze` e `flutter test`.

A pasta Android inclui o projeto Gradle e seu wrapper. A primeira execução no computador pode baixar dependências do Flutter, Gradle e Android. Após a instalação, o catálogo e os cálculos funcionam localmente.

## Roteiro de demonstração

1. Em **Início**, toque em **Calcular exigências**.
2. Mantenha os dados do Excel (pasto, zebuíno, macho não castrado, 400 kg, 1,25 kg/dia de ganho e 0,50 kg de suplemento em MS/dia). Toque em **Calcular exigências**.
3. Confira os resultados aproximados em kg/animal/dia.

| Nutriente | Exigência |
|---|---:|
| MS | 6,1354 |
| NDT | 5,3987 |
| PB | 1,0253 |
| Ca | 0,0254 |
| P | 0,0165 |

4. Abra **Alimentos** e consulte ou edite o Milho Moído. É possível cadastrar forragens, insumos, rações e núcleos/aditivos.
5. Abra **Ração**, adicione um ingrediente e selecione 100 kg de Milho Moído. A matéria seca do lote é 87,88 kg e a porção na matéria natural é aproximadamente 0,569 kg/animal/dia para fornecer 0,50 kg de MS. Com preço de R$ 2,00/kg, o lote custa R$ 200,00 e a porção diária custa aproximadamente R$ 1,14.

## Arquitetura MVVM

| Pasta | Responsabilidade |
|---|---|
| `lib/app/` | Composição do app, navegação e ciclo de vida dos ViewModels |
| `lib/core/design_system/` | Tema Material 3, tokens e componentes de interface |
| `lib/features/` | Views e ViewModels por funcionalidade |
| `lib/domain/` | Entidades do catálogo e calculadoras puras em Dart |
| `lib/data/` | Contrato de repositório e persistência local com SharedPreferences |
| `test/` | Regressão com valores da planilha e cobertura dos perfis de animal |

As Views usam `ListenableBuilder` para reagir aos ViewModels. O estado de formulário fica sob responsabilidade das Views. Os ViewModels, baseados em `ChangeNotifier`, coordenam operações e expõem resultados ou erros. O repositório é injetado no aplicativo e pode ser substituído na futura integração com o backend.

## Design system

- Verde floresta (#193D2C) e verde folha (#396948) na marca e nas ações.
- Palha (#F0DFAB) para destaque, terra (#6C5139) como cor secundária e creme (#F6F5ED) no fundo.
- Escala de espaçamento de 8, 16 e 24 dp. Cartões arredondados, botões de 50 dp e campos com unidade e validação.
- Interface em português do Brasil. Os campos numéricos aceitam vírgula ou ponto decimal.

## Regras e escopo desta etapa

- A aba **BR-CORTE** atende os nove perfis de confinamento da planilha e um perfil de pasto. As equações calculam ganho positivo. Os resultados usam a precisão completa internamente e arredondam apenas na tela.
- Quantidades de ingredientes são em matéria natural. O teor de MS é informado na matéria natural. NDT, PB, cálcio e fósforo são informados na matéria seca. A comparação diária usa a quantidade fornecida pela formulação e as exigências totais do animal na mesma unidade.
- Os alimentos cadastrados persistem no aparelho. O perfil animal e a formulação atual são mantidos enquanto o app está aberto. O backend e seu mock ficam para a etapa seguinte.
- As fórmulas foram traduzidas para Dart a partir da planilha. O exemplo de referência é um cenário acadêmico para demonstrar o funcionamento.
