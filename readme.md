# OrdersAPI

Projeto de estudo de uma API de encomendas de pizzaria, usando FastAPI, SQLAlchemy, SQLite e Alembic.

> [!NOTE]
> Este README descreve o código tal como está. `auth_routes.py` contém um erro de sintaxe que impede a importação da aplicação depois de as configurações de `main.py` serem processadas; se `ACCESS_TOKEN_EXPIRE_MINUTES` não for um inteiro, a conversão dessa variável falha ainda antes. Por isso, o servidor e `/docs` não ficam disponíveis até estas condições serem resolvidas. As restantes observações sobre rotas descrevem o fluxo do código e indicam quando dependem de corrigir esses bloqueios.

O texto explicativo está em português europeu (pt-PT). Nomes de bibliotecas, identificadores do código, comandos e títulos oficiais mantêm a forma original, incluindo inglês dos EUA (en-US) quando aplicável.

---

## Índice

- [Estrutura do projeto](#estrutura-do-projeto)
- [Modelo de dados](#modelo-de-dados)
- [Ficheiros locais e dados sensíveis](#ficheiros-locais-e-dados-sensíveis)
- [Base de dados e Alembic](#base-de-dados-e-alembic)
- [Problemas conhecidos ao executar](#problemas-conhecidos-ao-executar)
  - [Matriz de decisão](#matriz-de-decisão-para-resolução-de-problemas)
- [Guia de estudo: fundamentos e percurso de aprendizagem](#guia-de-estudo-fundamentos-e-percurso-de-aprendizagem)
  - [Arquitetura HTTP](#1-arquitetura-do-pedido-http-à-resposta)
  - [Parâmetros e validação](#2-parâmetros-corpos-e-validação-de-pedidos)
  - [Injeção de dependências e sessões](#3-injeção-de-dependências-e-ciclo-de-vida-da-sessão)
  - [Modelos e integridade dos dados](#4-modelos-orm-esquema-relacional-e-integridade-dos-dados)
    - [Integridade no SQLite](#integridade-referencial-no-sqlite)
  - [Migrações](#5-migrações-e-reprodutibilidade-do-esquema)
  - [Palavras-passe e segredos](#6-palavras-passe-hash-e-gestão-de-segredos)
  - [Erros e observabilidade](#7-erros-códigos-de-estado-e-observabilidade)
    - [Códigos HTTP](#como-interpretar-os-códigos-http-neste-projeto)
    - [Semântica dos métodos](#semântica-dos-métodos-http)
  - [Testes](#8-testes-e-níveis-de-verificação)
    - [Matriz de testes](#matriz-inicial-de-testes-para-uma-futura-implementação)
  - [Análise guiada do erro de registo](#análise-guiada-do-erro-de-registo)
    - [Protocolo de diagnóstico](#protocolo-de-diagnóstico-reprodutível)
  - [Transações e caminhos da base de dados](#transações-e-caminhos-da-base-de-dados)
  - [Glossário técnico](#glossário-técnico)
  - [Ambiente e dependências](#9-ambiente-python-e-dependências)
  - [Exercícios e percurso](#10-percurso-de-aprendizagem-e-exercícios)
  - [Avaliação de aprendizagem](#avaliação-de-aprendizagem)
  - [Referências de estudo](#referências-de-estudo)
- [Windows 🪟](#windows)
  - [Instalar dependências](#instalar-dependências-no-windows)
  - [Ativar o ambiente virtual (opcional)](#ativar-o-ambiente-virtual-no-windows-opcional)
  - [Iniciar a aplicação](#iniciar-a-aplicação-no-windows)
  - [Comandos Alembic](#comandos-alembic-no-windows)
  - [Reinstalar o ambiente](#reinstalar-o-ambiente-no-windows)
  - [Desinstalar o ambiente](#desinstalar-o-ambiente-no-windows)
- [Linux, macOS e GitHub Codespaces 🐧](#linux-macos-e-github-codespaces)
  - [Instalar dependências](#instalar-dependências-em-linux-macos-e-codespaces)
  - [Iniciar a aplicação](#iniciar-a-aplicação-em-linux-macos-e-codespaces)
  - [Comandos Alembic](#comandos-alembic-em-linux-macos-e-codespaces)
  - [Reinstalar o ambiente](#reinstalar-o-ambiente-em-linux-macos-e-codespaces)
  - [Desinstalar o ambiente](#desinstalar-o-ambiente-em-linux-macos-e-codespaces)
- [Rotas disponíveis](#rotas-disponíveis)
- [Estado atual](#estado-atual)

---

## Estrutura do projeto

| Ficheiro ou pasta | Função |
|---|---|
| `main.py` | Define a aplicação FastAPI, carrega as variáveis de `.env`, configura o contexto de hash bcrypt e inclui os conjuntos de rotas; a importação falha quando tenta carregar `auth_routes.py` devido ao erro de sintaxe atual. |
| `auth_routes.py` | Declara `GET /auth/`, `POST /auth/register`, `POST /auth/login`, `authenticate_user()` e `create_token()`. A expressão `dic_info {"sub": ...}` em `create_token()` não é sintaxe Python válida e impede a importação do módulo. |
| `order_routes.py` | Declara `GET /orders/`, uma rota de demonstração, e `POST /orders/register_order`; esta última passa um único argumento ao construtor `Order`, que exige quatro. |
| `dependencies.py` | Fornece a sessão SQLAlchemy usada pelas rotas. |
| `models.py` | Define os modelos `User`, `Order` e `OrderItem` e o motor SQLAlchemy ligado ao SQLite. |
| `schemas.py` | Contém `UserSchema`, `OrderSchema` e `LoginSchema`, usados respetivamente no registo, na criação de encomendas e no login. |
| `alembic.ini` e `alembic/` | Configuram o Alembic e guardam o ambiente e a migração existentes; as regras atuais de `.gitignore` excluem a pasta `alembic`. |
| `.gitignore` | Ignora `schemas.py`, `.env` e `alembic`; as duas primeiras regras de código/configuração podem deixar de fora ficheiros necessários ao projeto quando este é partilhado pelo Git. |
| `.vscode/settings.json` | Ativa o carregamento do ficheiro de ambiente no terminal Python do VS Code. |
| `.env` | Ficheiro local de variáveis de ambiente; não partilhe nem publique valores secretos. |
| `readme.md` | Este guia de instalação, execução e estado do projeto. |

O projeto não tem atualmente um `requirements.txt`, um ficheiro de bloqueio de versões nem um conjunto de testes automatizados. As instruções abaixo indicam diretamente os pacotes usados pelo código; como não há versões fixadas, instalações feitas em datas diferentes podem obter versões distintas. `python-jose` é necessário porque `auth_routes.py` importa `jose.jwt` e `jose.JWTError`; `python-multipart` não é necessário para o estado atual. `UserSchema`, `LoginSchema` e `OrderSchema` são usados pelas rotas de registo, login e criação de encomendas, respetivamente. Os esquemas Pydantic validam a entrada, mas não alinham por si só os campos `name`/`username`, os argumentos exigidos pelo construtor ORM ou o esquema físico da base de dados.

---

## Modelo de dados

| Tabela | Colunas definidas pelo modelo | Observações |
|---|---|---|
| `users` | `id`, `username`, `email`, `password`, `is_active` | `username` e `email` são únicos. `is_admin` é atribuído pelo construtor, mas não é uma coluna mapeada. |
| `orders` | `id`, `user`, `email`, `status`, `price` | `user` tem uma chave estrangeira para `users.id`; não há uma relação ORM configurada. |
| `order_items` | `id`, `order`, `flavor`, `size`, `quantity` | `order` tem uma chave estrangeira para `orders.id`; não há uma relação ORM configurada. |

`OrderSchema` aceita apenas `user_id`. Porém, `Order.__init__` exige `user`, `email`, `status` e `price` (este último tem valor predefinido), enquanto `POST /orders/register_order` chama `Order(order_schema.user_id)`. Depois de ultrapassado o erro de sintaxe global, esta chamada ainda falha por falta dos argumentos `email` e `status`; o esquema também não recolhe esses dados.

O construtor de `OrderItem` tenta chamar `get_unit_price`, que não está definido, para atribuir o resultado a `unit_price`; a chamada falha antes da atribuição, e a tabela também não declara uma coluna `unit_price`. Não crie instâncias desta classe assumindo que esse cálculo funciona.

Se o fluxo de registo chegar à construção do modelo, `password_crypt if user_schema.active is not None else None` pode substituir o hash por `None` quando `active` recebe `null`. Como `password` é uma coluna não anulável, esse caminho não constitui um registo seguro nem válido. `is_admin` também é passado ao construtor, mas não tem uma coluna mapeada em `User`.

`schemas.py` contém `UserSchema`, `LoginSchema` e `OrderSchema`. Os três são usados, respetivamente, pelo registo, pelo login e pela tentativa de criação de encomenda. `UserSchema.name` descreve `name`, enquanto `User.username` é a coluna persistida; `OrderSchema` só aceita `user_id`, enquanto o construtor `Order` exige também `email` e `status`. Assim, os esquemas Pydantic existentes não resolvem essas discrepâncias; importar um esquema isoladamente também não alteraria o SQLAlchemy nem o ficheiro SQLite.

---

## Ficheiros locais e dados sensíveis

`main.py` tenta carregar `.env` e lê `SECRET_KEY`, `ALGORITHM` e `ACCESS_TOKEN_EXPIRE_MINUTES`; o último valor assume 30 minutos se não estiver definido. Um valor não inteiro para `ACCESS_TOKEN_EXPIRE_MINUTES` causa `ValueError` durante a importação de `main.py`. `create_token()` contém código destinado a assinar um JWT com estas configurações, mas uma expressão mal formada impede a importação de `auth_routes.py`. Se essa falha de sintaxe for corrigida, a função ainda depende de `SECRET_KEY` e `ALGORITHM` válidos. O terminal Python do VS Code está configurado para carregar variáveis do ficheiro de ambiente. Não publique valores secretos nem use credenciais reais com este projeto.

O `.gitignore` atual contém as regras `schemas.py`, `.env` e `alembic`. Estas regras podem impedir que Git comece a rastrear `schemas.py` e os ficheiros de migração que ainda não estejam rastreados; não removem automaticamente ficheiros já rastreados. `git check-ignore -v -- schemas.py alembic/` permite verificar as regras aplicadas. O ficheiro também não ignora `.venv` nem bases de dados SQLite. Antes de partilhar o projeto, reveja as regras para incluir o código e as migrações necessários sem expor `.env`, `.venv` ou bases de dados locais. Não partilhe o conteúdo de `.env` nem de ficheiros SQLite.

---

## Base de dados e Alembic

Atualmente, `alembic.ini` aponta para `pizzaria.db`, enquanto o motor SQLAlchemy configurado em `models.py` aponta para `database.db`. São ficheiros SQLite diferentes. Assim, `alembic upgrade head` atualiza `pizzaria.db`, mas a aplicação usa `database.db`; a migração atual não prepara o esquema da base de dados que a aplicação abre. Neste checkout existe `pizzaria.db`, mas ainda não existe necessariamente `database.db`: o motor SQLite pode criar o ficheiro quando a aplicação estabelece uma ligação pela primeira vez. Tenha esta diferença em conta antes de executar qualquer migração ou apagar bases de dados; este README preserva a configuração original.

---

## Problemas conhecidos ao executar

| Sintoma | Causa conhecida / ação |
|---|---|
| A aplicação não arranca e, após processar a configuração, a importação aponta para `auth_routes.py` | `create_token()` contém `dic_info {"sub": ...}` sem `=`, o que causa `SyntaxError` ao importar o módulo. Corrigir dependências ou bases de dados não corrige um erro de sintaxe. Enquanto persistir, nenhuma rota nem `/docs` fica disponível. |
| A aplicação não arranca e a exceção aponta para a conversão da expiração | `ACCESS_TOKEN_EXPIRE_MINUTES` não é um inteiro válido; `main.py` converte o valor durante a importação. |
| `GET /` responde `404` | Depois de corrigido o erro de importação e iniciado o servidor, não existe rota raiz; o FastAPI deverá disponibilizar a documentação em `/docs`. |
| `POST /auth/register` com todos os parâmetros obrigatórios falha | Depois de corrigido o erro de sintaxe, a rota consulta `users.name`, mas o modelo define `users.username`; a resolução da coluna falha antes da consulta e do cálculo do hash. Se faltar um campo obrigatório, a validação do FastAPI rejeita o pedido com `422` antes de executar a função. |
| `POST /auth/login` falha | Depois de corrigido o erro de sintaxe, `authenticate_user()` devolve `True` ou `False`, mas a rota tenta usar `user.id`; credenciais válidas levam a `AttributeError`, e credenciais inválidas geram `400`. A função de token contém uma tentativa de gerar JWT, mas não pode ser executada enquanto o módulo não for analisável. |
| `POST /orders/register_order` falha | `OrderSchema` fornece apenas `user_id`; a rota chama `Order()` sem os argumentos `email` e `status` exigidos pelo modelo. |
| `active` é enviado como `null` no registo | Depois de ultrapassada a falha anterior da consulta, o código pode substituir o hash da palavra-passe por `None` no construtor, embora a coluna `password` não aceite nulos. |
| Uma migração parece não alterar a base de dados da aplicação | O Alembic usa `pizzaria.db` e a aplicação usa `database.db`; são ficheiros diferentes. |
| A criação de um `OrderItem` falha | O construtor chama `get_unit_price`, que não está implementado; além disso, `unit_price` não é uma coluna do modelo. |
| `schemas.py` parece não resolver o registo | `UserSchema` é usado pela rota de registo, mas continua a expor `name`; a consulta ORM usa `User.__table__.c.name`, inexistente no modelo `username`. |
| Alterações de esquema ou migração não aparecem em Git | `.gitignore` pode ignorar ficheiros ainda não rastreados em `schemas.py` e na pasta `alembic`; confirme com `git check-ignore -v` e reveja as regras antes de partilhar o código. |

Estes problemas são do código/configuração atual; reinstalar as dependências não os corrige. No estado atual, o erro de sintaxe impede a aplicação de iniciar e servir `/docs`. Depois de corrigido, ainda será necessário resolver as falhas independentes de contrato, lógica e persistência descritas acima.

#### Matriz de decisão para resolução de problemas

| Evidência | Correção adequada | O que não fazer |
|---|---|---|
| Erro de sintaxe ao importar `auth_routes.py` | Corrigir a expressão Python e repetir uma verificação de sintaxe | Reinstalar dependências ou executar Alembic |
| Importação falha, módulo/pacote em falta ou `pip check` mostra conflitos | Reparar ou reinstalar apenas `.venv` | Apagar bases de dados ou executar Alembic |
| Importação e `/docs` funcionam depois da correção de sintaxe, mas uma rota falha | Rever traceback, contrato HTTP, consulta ORM e modelo | Reinstalar pacotes repetidamente |
| FastAPI responde `422` antes da função da rota | Corrigir ou fornecer os parâmetros obrigatórios no formato real da API | Investigar a base de dados antes de validar o pedido |
| Alembic termina sem apresentar erro, mas a aplicação não vê as tabelas | Confirmar os URLs, os diretórios de trabalho e os ficheiros SQLite | Executar `downgrade` ou `reset` sem cópia de segurança |
| A aplicação precisa de dados reais já existentes | Preservar a cópia de segurança e corrigir o código/esquema | Usar os procedimentos opcionais de eliminação de bases |
| A falha está apenas no ambiente de Python | Recriar `.venv` sem tocar em `.env` ou SQLite | Criar um segundo ambiente sobre uma pasta parcialmente removida |

Esta matriz separa a categoria da falha da ação de recuperação. Quando o sintoma se encontra em várias linhas, comece pela evidência anterior no fluxo: ambiente -> interface HTTP -> lógica -> modelo ORM -> esquema físico -> dados.

---

## Guia de estudo: fundamentos e percurso de aprendizagem

Este guia liga conceitos de desenvolvimento de APIs ao código deste repositório. Distingue o comportamento que existe hoje das práticas recomendadas para uma aplicação completa. Os exemplos de leitura e os exercícios são educativos: **não use credenciais reais nem execute migrações sem compreender qual ficheiro SQLite será alterado**.

### Objetivos de aprendizagem

Depois de estudar esta secção, deverá conseguir:

1. Descrever o caminho de um pedido HTTP desde o cliente até à rota FastAPI.
2. Distinguir rota, validação, dependência, modelo ORM, sessão e transação.
3. Explicar a diferença entre modelos SQLAlchemy e migrações Alembic.
4. Distinguir um bloqueio de importação global de uma falha numa rota, depois de a aplicação poder arrancar.
5. Distinguir o cálculo de hashes de palavras-passe da gestão de segredos e da autenticação.
6. Planear testes que verifiquem comportamento, e não apenas instalação.

---

### 1. Arquitetura: do pedido HTTP à resposta

Uma API recebe pedidos HTTP e devolve respostas HTTP. Um pedido contém, entre outros elementos, um método (`GET`, `POST`), um caminho, cabeçalhos e, quando aplicável, parâmetros ou um corpo. A resposta inclui um código de estado e, frequentemente, um corpo JSON.

Neste projeto, `main.py` define a aplicação FastAPI e inclui dois conjuntos de rotas. Estes agrupam operações por domínio: autenticação usa o prefixo `/auth` e encomendas usa `/orders`. A função associada a `GET /orders/` devolve atualmente apenas uma mensagem; `POST /orders/register_order` tenta criar uma encomenda, mas os argumentos fornecidos não correspondem ao construtor do modelo. No estado atual, o erro de sintaxe em `auth_routes.py` impede que `main.py` carregue a aplicação.

Um percurso simplificado do pedido é:

```text
Cliente
  -> servidor ASGI (Uvicorn)
  -> encaminhamento e resolução de parâmetros/dependências (FastAPI)
  -> função da rota
  -> consulta ou operação ORM (SQLAlchemy)
  -> base de dados configurada para esse processo
  -> resposta HTTP
```

O fluxo concreto pode terminar antes de chegar à base de dados. No erro de registo, a referência à coluna inexistente falha enquanto a consulta SQLAlchemy é construída; não é necessário que o SQLite execute SQL para ocorrer essa exceção.

Quando a aplicação consegue ser importada, o FastAPI gera o esquema OpenAPI a partir das rotas e dos parâmetros declarados e apresenta uma interface de exploração em `/docs`. O erro de sintaxe atual impede esse carregamento. Mesmo depois de corrigido, o OpenAPI documenta a interface que o código expõe; **não garante** que a lógica da operação esteja correta ou que a base de dados tenha sido migrada.

**Leitura aplicada ao projeto:** depois de corrigir a sintaxe, abra `/docs` e compare os métodos e caminhos com [Rotas disponíveis](#rotas-disponíveis). Antes disso, a primeira investigação deve ser o erro de importação, não o `404` da rota raiz nem uma falha de execução de rota.

---

### 2. Parâmetros, corpos e validação de pedidos

O `POST /auth/register` declara `user_schema: UserSchema`, por isso recebe um corpo JSON validado pelo Pydantic. Os campos são `name`, `email`, `password`, `active` e `admin`. `POST /auth/login` usa `LoginSchema` (`email` e `password`), e `POST /orders/register_order` usa `OrderSchema` (`user_id`). O Pydantic valida tipos e campos obrigatórios antes de executar cada função; não corrige referências ORM inválidas nem fornece os campos `email` e `status` que o construtor `Order` exige.

Para dados estruturados, uma API costuma declarar um modelo de entrada (por exemplo, um modelo Pydantic) como corpo do pedido. A validação pode então verificar campos obrigatórios, tipos, formatos e regras antes de chamar a lógica de negócio. Uma API também deve definir respostas adequadas para dados inválidos, conflitos e falhas internas.

É útil separar três representações que podem ter campos diferentes:

1. **Esquema de entrada:** define o que o cliente pode enviar e valida esse conteúdo.
2. **Modelo ORM:** representa colunas e regras de persistência.
3. **Esquema de saída:** define o que a API devolve ao cliente.

O projeto declara esquemas Pydantic de entrada, mas não esquemas de saída dedicados. Numa API real, separar essas representações evita expor acidentalmente colunas internas, como um resumo criptográfico da palavra-passe (hash), e permite que a interface pública evolua sem obrigar a alterar diretamente o modelo da base de dados.

O corpo do pedido é adequado para credenciais porque não fica incorporado no URL, mas isto não substitui HTTPS, proteção de registos, validação de formatos, limitação de pedidos e respostas que não revelem dados sensíveis. O projeto usa Pydantic, mas ainda não está pronto para credenciais reais; não envie dados reais para experimentar.

**Perguntas de estudo:**

- Que parâmetros o OpenAPI lista para `/auth/register` e em que localização: `query` (consulta) ou `body` (corpo)?
- Que resposta deve receber um cliente quando falta um campo obrigatório?
- Como deve uma API indicar que já existe uma conta com o mesmo identificador, sem revelar informação desnecessária?

---

### 3. Injeção de dependências e ciclo de vida da sessão

Injeção de dependências é uma técnica em que um componente recebe os recursos de que precisa, em vez de os construir diretamente. A dependência não é, por definição, apenas uma função; pode ser qualquer recurso ou componente fornecido por outro mecanismo.

Em `auth_routes.py`, `Depends(get_session)` declara que a rota precisa de uma sessão SQLAlchemy. O FastAPI chama `get_session`, que cria a sessão, usa `yield` para a disponibilizar durante o pedido e fecha-a no bloco `finally`. Isto separa a criação e a limpeza da sessão da lógica da rota e torna o ciclo de vida explícito.

Uma sessão SQLAlchemy representa uma unidade de trabalho com a base de dados; não é a própria base de dados nem uma ligação que deva ficar aberta indefinidamente. Alterações são confirmadas com `commit`; em fluxos robustos, falhas durante a transação devem também ser tratadas com reversão (`rollback`) e a limpeza deve continuar garantida. O código atual não chama `rollback()` explicitamente e fecha a sessão tanto em ramos da rota como no `finally` da dependência; a responsabilidade é duplicada e deve ser centralizada numa futura refatoração.

**Exercício de leitura:** siga `Depends(get_session)` desde a rota até `dependencies.py`. Identifique onde a sessão é criada, disponibilizada, confirmada e fechada. Não altere a base de dados para completar o exercício.

---

### 4. Modelos ORM, esquema relacional e integridade dos dados

Os modelos em `models.py` descrevem tabelas e colunas através do mapeamento objeto-relacional (ORM). As chaves estrangeiras ligam `orders.user` a `users.id` e `order_items.order` a `orders.id`. Uma chave estrangeira é uma regra de integridade na base de dados; uma relação ORM é uma abstração adicional para navegar entre objetos Python. O projeto define as primeiras, mas ainda não configura as segundas.

Uma coluna precisa de estar mapeada para fazer parte do esquema. O construtor de `User` atribui `is_admin`, mas essa propriedade não aparece nas colunas da tabela. Do mesmo modo, `OrderItem.__init__` tenta atribuir `unit_price` e chamar `get_unit_price`, que não existe; a coluna `unit_price` também não foi declarada. Estes exemplos ajudam a distinguir atributos Python, colunas ORM e colunas físicas.

O erro de registo ilustra outra regra importante: consultas devem usar colunas que existem no modelo. A rota referencia `User.__table__.c.name`, mas o modelo declara `username`. A discrepância causa uma exceção antes de o registo terminar. O nome recebido pela rota (`name`) não cria automaticamente uma coluna `name`.

#### Integridade referencial no SQLite

Uma chave estrangeira declarada no modelo ou na migração descreve uma restrição de esquema; isso não garante que todas as ligações SQLite estejam a verificar a restrição. O SQLite exige que a opção `PRAGMA foreign_keys` esteja ativa para cada ligação. O código atual não configura explicitamente esse `PRAGMA`.

Por isso, ao estudar uma chave estrangeira neste projeto, distinga:

1. **Declaração:** o modelo/migração define a relação entre as colunas.
2. **Esquema persistido:** a base de dados que a aplicação abre contém realmente essa definição.
3. **Ativação:** a ligação SQLite está configurada para rejeitar referências inválidas.

São três verificações diferentes. A ausência de uma exceção numa escrita não prova, por si só, que a integridade referencial está ativa.

**Perguntas de estudo:**

- Que campos são persistidos e quais existem apenas como atributos Python?
- Que invariantes devem ser garantidos pela aplicação e quais devem ser protegidos também por restrições da base de dados?
- Como distinguir uma chave estrangeira de uma relação ORM?

---

### 5. Migrações e reprodutibilidade do esquema

O modelo descreve o esquema esperado pelo código; uma migração descreve uma alteração versionada aplicada a uma base de dados. Alembic mantém o histórico dessas alterações. Em geral, o fluxo é: alterar modelos, gerar uma migração candidata, rever o código gerado, testar num ambiente seguro e só depois aplicá-la. A geração automática não substitui a revisão humana.

Neste repositório, `models.py` abre `sqlite:///database.db`, enquanto `alembic.ini` aponta para `sqlite:///./pizzaria.db`. Logo, uma migração pode ser aplicada com sucesso ao ficheiro errado para a aplicação. A migração atual cria `users`, `orders` e `order_items` no destino do Alembic; isso não cria automaticamente essas tabelas em `database.db`.

**Regra prática:** antes de executar qualquer comando Alembic, confirme o URL de ligação, o diretório de trabalho e a base de dados que será alterada. Faça uma cópia de segurança antes de migrações que possam modificar dados. A reinstalação de `.venv` não precisa de migrações.

---

### 6. Palavras-passe, hash e gestão de segredos

O cálculo de um hash de palavra-passe não é encriptação reversível: o sistema guarda um verificador derivado da palavra-passe. Para verificar uma tentativa posterior, a biblioteca usa o hash guardado e o algoritmo apropriado para validar a palavra-passe candidata. Dois cálculos da mesma palavra-passe podem gerar hashes diferentes porque cada um usa um sal criptográfico aleatório. Um algoritmo apropriado para palavras-passe também aplica um custo computacional; a biblioteca deve gerir estes detalhes corretamente. `CRYPT_CONTEXT` configura Passlib para bcrypt. No estado atual, a aplicação não chega a importar devido ao erro de sintaxe em `auth_routes.py`; mesmo depois de corrigido, a rota de registo tenta resolver a coluna inválida `users.name` antes de calcular o hash.

`SECRET_KEY`, `ALGORITHM` e `ACCESS_TOKEN_EXPIRE_MINUTES` são carregadas de `.env`. A função `create_token()` tenta criar uma data de expiração e assinar um JWT, mas o erro de sintaxe na construção de `dic_info` impede a importação do módulo. Depois de corrigida a sintaxe, a autenticação continua incompleta: `authenticate_user()` devolve um booleano e a rota tenta aceder a `user.id`; além disso, a geração depende de uma chave e de um algoritmo válidos. Uma variável chamada `SECRET_KEY` não cria, por si só, autenticação, autorização ou proteção de sessões. Não inclua segredos em código, URLs, capturas de ecrã, histórico do repositório ou documentação pública.

Este projeto é educativo e não está pronto para processar credenciais reais. Para uma aplicação real, reveja as recomendações atuais de armazenamento de palavras-passe, gestão de segredos, limitação de pedidos, mensagens de erro e proteção contra abuso antes de implementar autenticação.

---

### 7. Erros, códigos de estado e observabilidade

Os códigos HTTP comunicam o resultado geral ao cliente. Neste momento, porém, o erro de sintaxe em `auth_routes.py` impede a aplicação de arrancar e de emitir respostas HTTP. Depois de resolvido, um `404` indicará que o caminho não corresponde a uma operação disponível (a rota `/` não está definida); um `500` indicará uma falha inesperada durante o processamento, como a referência inválida a `users.name` no registo, e não provará que a instalação de dependências esteja errada.

O diagnóstico deve começar pelo pedido que falhou e pelo traceback correspondente no terminal do servidor. Compare a rota, os parâmetros documentados, o modelo e a migração. Não use reinstalação de pacotes como resposta automática a qualquer erro: reinstalar pode corrigir um ambiente incoerente, mas não corrige nomes de colunas, lógica incompleta nem uma URL de base de dados divergente.

Ao registar erros numa aplicação real, evite guardar palavras-passe, tokens, cabeçalhos de autorização e outros dados pessoais. As mensagens apresentadas ao cliente devem ser úteis sem expor detalhes internos; os detalhes técnicos devem ficar em registos de acesso controlado.

---

#### Como interpretar os códigos HTTP neste projeto

| Situação observada ou esperada | Código | Interpretação |
|---|---:|---|
| A aplicação tenta importar `auth_routes.py` | `SyntaxError` no servidor | `dic_info {"sub": ...}` não é uma atribuição Python válida; nenhuma rota HTTP fica disponível. |
| Caminho sem rota, como `GET /`, após corrigir a importação | `404` | Não existe operação registada para esse caminho. |
| Falta um parâmetro obrigatório numa rota, após corrigir a importação | `422` | O FastAPI rejeita o pedido durante a validação, antes de executar a função da rota. |
| A consulta de registo tenta aceder à coluna inexistente `users.name`, após corrigir a importação | `500` | A resolução da coluna ORM lança uma exceção não tratada antes de executar a consulta e de calcular o hash. |
| Um utilizador é criado com sucesso em `/auth/register` | Atualmente `200` HTTP, apenas se os bloqueios anteriores forem resolvidos | A função inclui `status_code: 201` no corpo JSON, mas não define `status_code=201` na resposta. |
| Um utilizador já existente é detetado | `400`, apenas se a consulta for corrigida | A implementação lança `HTTPException(status_code=400)` no ramo duplicado. |
| Credenciais inválidas em `/auth/login` | `400`, apenas se a importação e a consulta funcionarem | A implementação lança `HTTPException(status_code=400, detail="Invalid email or password")`. |
| Credenciais válidas em `/auth/login` | Sem resposta funcional | `authenticate_user()` devolve `True`, mas a rota tenta usar `user.id`, causando `AttributeError`. |
| `POST /orders/register_order` chega à chamada do construtor | Erro Python por argumentos em falta | A rota fornece `user_id` como único argumento, mas `Order` exige também `email` e `status`. |
| Um pedido não pode ser concluído por conflito com o estado existente | Em geral `409` | Convenção comum para conflito, por exemplo identificador já utilizado; a rota atual não usa este código. |

As respostas descritas para as rotas são condicionais: o erro de sintaxe atual impede a aplicação de arrancar. Mesmo depois de corrigido, o `201` do registo continua apenas dentro do corpo JSON, não como código HTTP efetivo. A rota de login também devolve uma tupla `(dict, 200)`; o segundo elemento não configura o estado HTTP, que permanece o predefinido, e a tupla é tratada como conteúdo da resposta.

---

#### Semântica dos métodos HTTP

Os métodos comunicam a intenção da operação, não apenas o tipo de função Python:

- `GET` deve ser seguro: consultar não deve causar alterações pretendidas no estado do servidor. Também é definido como idempotente.
- `POST` é usado frequentemente para submeter dados ou criar recursos, mas não é idempotente por definição: repetir um pedido pode repetir o efeito.
- Idempotência significa que repetir o mesmo pedido produz o mesmo efeito pretendido no estado do servidor; não significa necessariamente que as respostas sejam byte a byte iguais.

As rotas `GET` deste projeto devolvem apenas mensagens demonstrativas. No estado atual, a aplicação não importa devido ao erro de sintaxe em `auth_routes.py`. Depois de corrigido, `POST /auth/register` falha na resolução ORM de `users.name` antes de calcular o hash ou inserir o utilizador; `POST /auth/login` recebe um booleano de `authenticate_user()` e tenta ler `user.id`; `create_order()` chama `Order()` sem os argumentos requeridos. A função de token contém uma tentativa de gerar JWT, mas não funciona até a sintaxe ser corrigida e a autenticação ser alinhada com o objeto de utilizador. Nenhuma destas operações está pronta para uso real. Para operações de criação robustas, a API deve documentar a resposta de sucesso, conflitos, validação e a política para pedidos repetidos.

---

### 8. Testes e níveis de verificação

Esta cópia de trabalho não contém um conjunto de testes automatizados. As verificações têm objetivos diferentes:

| Verificação | O que demonstra | O que não demonstra |
|---|---|---|
| `pip check` | Que as dependências instaladas não declaram conflitos conhecidos. | Que a aplicação ou as rotas funcionam. |
| Importar `main` | Que os módulos carregam no ambiente atual. | A importação falha atualmente por um `SyntaxError` em `auth_routes.py`; mesmo quando funcionar, não prova que as operações de base de dados estejam corretas. |
| Criar e verificar um hash bcrypt | Que a implementação bcrypt funciona com a configuração atual. | Que o registo, início de sessão ou autorização funcionam. |
| Abrir `/docs` | Que o servidor está acessível e expõe o esquema OpenAPI, depois de a aplicação poder ser importada. | A sintaxe atual impede o arranque; mesmo quando `/docs` abrir, isso não prova que cada rota execute sem erros. |
| Testes de rota e persistência | Podem verificar entradas, respostas, erros e efeitos na base de dados. | Exigem um ambiente de teste isolado e dados controlados. |

Um futuro conjunto de testes deve usar uma base de dados temporária/de teste, não a base de dados local do utilizador. Os testes devem cobrir casos válidos, inválidos, duplicados, falhas de persistência e encerramento de sessões sem depender de credenciais reais.

---

#### Matriz inicial de testes para uma futura implementação

| Área | Caso | Resultado que deve ser especificado |
|---|---|---|
| Validação HTTP | Campo obrigatório ausente | Rejeição de validação antes da lógica de negócio, com resposta documentada. |
| Validação HTTP | Formato inválido | Rejeição consistente; nenhum registo persistido. |
| Regra de negócio | Nome de utilizador ou email já existente | Resposta de conflito definida; nenhum segundo registo criado. |
| Persistência | Dados válidos em base de teste isolada | Um registo persistido e uma resposta de criação documentada. |
| Segurança | Palavra-passe enviada num corpo de teste | Nenhuma resposta ou registo expõe a palavra-passe em texto simples. |
| Login futuro | Email válido e palavra-passe correta | Resposta de autenticação definida; nunca devolve o hash armazenado. |
| Login futuro | Email válido e palavra-passe incorreta | Resposta consistente que não confirma se o email existe. |
| Campo opcional com `null` | `active: null` no registo | Deve ser rejeitado ou normalizado para `True`/`False`; não pode transformar o hash numa palavra-passe nula. |
| Falha transacional | Erro durante a escrita ou confirmação | Alterações incompletas revertidas e sessão libertada. |

Esta matriz é uma proposta para uma implementação futura, não uma afirmação de que esses casos passam hoje. A aplicação atual tem primeiro uma falha de sintaxe; depois dela existem falhas de lógica anteriores à persistência.

---

### Análise guiada do erro de registo

Este caso ilustra como decompor uma falha por camadas, em vez de começar por reinstalar dependências:

1. **Importação:** antes de haver uma interface HTTP, `auth_routes.py` tem de ser analisável. A expressão `dic_info {"sub": ...}` em `create_token()` causa `SyntaxError` e impede o arranque atual.
2. **Interface HTTP:** depois de corrigida a sintaxe, o OpenAPI mostra `UserSchema` como corpo JSON, com `name`, `email` e `password` obrigatórios e `active`/`admin` opcionais.
3. **Validação Pydantic:** FastAPI converte o JSON para `UserSchema` e valida tipos/campos antes de executar a rota.
4. **Resolução da dependência:** FastAPI chama `get_session`, que cria e disponibiliza uma sessão SQLAlchemy.
5. **Execução da rota:** a função tenta construir uma consulta que compara `User.__table__.c.name` e `email`.
6. **Resolução do modelo:** a tabela `users` declara `username`, não `name`; a resolução da coluna inexistente falha no código ORM.
7. **Exceção:** nenhuma consulta SQL válida é enviada para a base de dados e o hash bcrypt ainda não é calculado.
8. **Efeito observável:** depois de o erro de sintaxe global ser resolvido, o cliente recebe `500` numa execução não controlada pela rota; a sessão termina pelo `finally` da dependência.
9. **Bifurcação adicional:** a rota detetaria um utilizador existente com `400`, mas esse ramo só pode ser alcançado depois de corrigida a consulta; a resposta de sucesso inclui `201` dentro do JSON sem alterar o código HTTP real, que é `200`.

Esta cadeia causal começa pelo primeiro bloqueio reproduzível: o erro de sintaxe. Depois de resolvido, atualizar `pip`, instalar bcrypt ou criar tabelas não altera o nome da coluna referida pela rota. Uma correção deve alinhar contrato HTTP, modelo e consulta; depois precisa de ser verificada com testes isolados.

**Exercício:** para cada etapa acima, indique o ficheiro que contém a evidência e classifique o problema como contrato, dependência, lógica Python, mapeamento ORM, esquema físico ou ambiente. Mais do que uma camada pode estar envolvida, mas a causa imediata deve ser identificada com precisão.

#### Protocolo de diagnóstico reprodutível

Use este protocolo quando uma rota falhar. O objetivo é obter evidência suficiente sem alterar dados:

1. **Registe a observação:** mensagem de erro e comando de arranque; não copie palavras-passe, tokens nem cadeias de consulta sensíveis.
2. **Confirme a sintaxe e a importação:** neste estado, `auth_routes.py` contém uma expressão inválida em `create_token()`. Enquanto a importação falhar, não há pedido HTTP para diagnosticar.
3. **Depois de a aplicação arrancar, registe o pedido:** método, caminho, código de estado e hora aproximada.
4. **Verifique a interface:** consulte `/docs` ou `/openapi.json` para confirmar campos obrigatórios e localização dos parâmetros.
5. **Localize a primeira exceção:** leia o traceback do servidor desde a última linha até à primeira linha que aponta para código do projeto.
6. **Confirme o contrato interno:** compare os nomes de campos usados pela rota com as colunas em `models.py` e com os argumentos dos construtores.
7. **Só depois investigue a base de dados:** confirme o URL, o diretório de trabalho e o esquema do ficheiro correto; não aplique migrações como tentativa exploratória.
8. **Classifique a correção:** sintaxe, ambiente, contrato HTTP, lógica, modelo, esquema, configuração ou dados. Uma correção deve visar a primeira causa comprovada, não apenas o último sintoma.
9. **Defina uma verificação segura:** reproduza o caso num ambiente e numa base temporária apropriados; confirme também que outros caminhos não foram afetados.

**Regra de evidência:** a aplicação atualmente não importa devido à sintaxe inválida. Depois de corrigida, uma importação bem-sucedida prova apenas que os módulos carregaram; se `/docs` responder, isso prova apenas que o servidor expõe o esquema. Nenhuma destas observações prova que a rota executa corretamente ou que o esquema da base de dados corresponde aos modelos.

---

### Transações e caminhos da base de dados

Uma transação agrupa alterações que devem ser confirmadas como uma unidade. `commit()` confirma as alterações pendentes; se uma operação falhar antes da confirmação, uma aplicação robusta deve garantir a reversão com `rollback()` quando necessário e libertar os recursos. `close()` liberta recursos da sessão, mas não equivale a `commit()` nem garante por si só que uma operação foi persistida.

O código atual chama `commit()` no ramo de criação do utilizador, mas a consulta anterior falha primeiro. Assim, não há inserção nem confirmação nesse pedido. A rota também chama `session.close()` explicitamente, enquanto `get_session` fecha a sessão no `finally`; a limpeza centralizada na dependência evita espalhar essa responsabilidade por cada ramo da rota.

Os URLs SQLite apresentados neste projeto são relativos ao diretório de trabalho do processo. O nome de ficheiro e o URL não bastam para concluir qual ficheiro foi aberto: o diretório onde o servidor ou Alembic foi iniciado também importa. Além disso, os URLs atuais apontam para nomes diferentes (`database.db` e `pizzaria.db`). Ao investigar, registe o diretório de trabalho e o caminho efetivo sem expor dados da base.

**Princípio operacional:** não execute `upgrade`, `downgrade`, eliminação ou reset numa base de dados até ter confirmado o destino e feito cópia de segurança dos dados que pretende conservar.

---

### Glossário técnico

| Termo | Significado neste contexto |
|---|---|
| **API** | Interface pela qual um cliente pede operações a um serviço. |
| **Rota / operação** | Combinação de método HTTP e caminho associada a uma função, por exemplo `GET /orders/`. |
| **Parâmetro de consulta** | Valor transportado na cadeia de consulta da URL (query string); inadequado para segredos. |
| **Corpo do pedido** | Conteúdo enviado no corpo HTTP, normalmente JSON para dados estruturados. |
| **OpenAPI** | Descrição formal da interface HTTP que pode alimentar documentação e ferramentas de cliente. |
| **ORM** | Mapeamento entre classes/objetos Python e tabelas/linhas relacionais. |
| **Sessão** | Unidade de trabalho SQLAlchemy usada para consultar e alterar dados. |
| **Transação** | Conjunto de operações confirmado ou revertido como unidade lógica. |
| **Chave estrangeira** | Restrição relacional que referencia uma chave de outra tabela. |
| **Relação ORM** | Ligação entre objetos Python configurada no ORM; não é sinónimo de chave estrangeira. |
| **Migração** | Alteração versionada do esquema da base de dados, gerida aqui pelo Alembic. |
| **Hash de palavra-passe** | Resumo criptográfico unidirecional usado para verificar credenciais sem guardar a palavra-passe em texto simples. |
| **Autenticação** | Verificação da identidade de quem faz o pedido. |
| **Autorização** | Decisão sobre o que uma identidade autenticada pode fazer. |
| **Ambiente virtual** | Instalação isolada de pacotes Python; não isola bases de dados nem fixa versões automaticamente. |

---

### 9. Ambiente Python e dependências

Um ambiente virtual (`.venv`) isola pacotes Python por projeto; não instala Python nem torna as versões das dependências reprodutíveis por si só. Sem `requirements.txt` com versões fixadas ou outro ficheiro de bloqueio, uma instalação feita mais tarde pode receber versões diferentes das usadas hoje.

Usar `python -m pip` através do executável de `.venv` ajuda a garantir que os pacotes são instalados no mesmo interpretador que inicia a aplicação. Não é obrigatório ativar o ambiente virtual se os comandos chamarem diretamente esse executável.

`pip check` é uma verificação útil após a instalação. Para reproduzir um ambiente com rigor, o projeto precisará de declarar e validar versões de dependências, documentar a versão de Python e manter verificações automatizadas.

---

### 10. Percurso de aprendizagem e exercícios

Avance por etapas e registe o que observou:

1. **Explorar a interface:** depois de corrigir a sintaxe em `auth_routes.py`, abra `/docs` e compare o OpenAPI com as funções dos conjuntos de rotas. Identifique método, caminho, parâmetros, respostas e etiquetas.
2. **Traçar um pedido:** siga uma chamada desde `main.py`, pelo conjunto de rotas e pela dependência até ao modelo. Desenhe o percurso sem alterar código.
3. **Mapear os dados:** desenhe `users`, `orders` e `order_items`, assinale chaves primárias/estrangeiras e liste campos que faltam ou não estão mapeados. Compare também `OrderSchema` com os argumentos de `Order.__init__` e com a chamada em `create_order()`.
4. **Investigar uma falha:** explique por que `users.name` não corresponde a `users.username`; indique em que camada o erro surge e que evidência do traceback o confirma.
5. **Comparar bases de dados:** identifique os URLs usados pela aplicação e pelo Alembic. Explique por que migrar uma não altera a outra.
6. **Propor uma melhoria:** escreva, sem a aplicar, um plano para receber dados de registo num corpo validado, devolver erros apropriados e testar o fluxo numa base temporária.
7. **Rever segurança:** proponha como evitar credenciais em URLs, gerir segredos, limitar informação em registos e validar armazenamento de palavras-passe com referências atuais.
8. **Especificar testes:** defina casos de sucesso e falha para utilizadores, pedidos e sessão; diga qual seria o resultado esperado e como isolar os dados.

Para qualquer alteração futura, altere uma camada de cada vez, confirme os efeitos na base de dados de teste e execute verificações direcionadas antes de alargar o âmbito.

---

### Avaliação de aprendizagem

Responda primeiro sem consultar o glossário. Uma resposta completa deve citar evidência do código ou do OpenAPI e distinguir comportamento atual de recomendação:

1. Que erro impede a aplicação de arrancar neste momento? Depois de o corrigir, por que `GET /` pode devolver `404` enquanto `/auth/register` pode devolver `500`?
2. O que acontece se faltar `email` no pedido de registo? A função da rota já começou?
3. Em que ponto o erro `users.name` ocorre? A palavra-passe já foi transformada em hash?
4. Qual é a diferença entre fechar uma sessão, confirmar uma transação e reverter uma transação?
5. Por que `alembic upgrade head` pode terminar sem erro e ainda assim não preparar a base de dados usada pela aplicação?
6. Que evidência mostra que `is_admin` não é persistido como coluna?
7. Porque é que uma instalação sem conflitos de dependências não prova que a aplicação importe, e uma aplicação importável ou `/docs` acessível não prova que o registo funciona?
8. Quais são os benefícios e limites de enviar uma palavra-passe no corpo JSON? Que outras proteções continuam necessárias?
9. Indique pelo menos quatro casos de teste para um registo redesenhado e explique como manter cada teste isolado dos dados locais.
10. Que informação nunca deve ser colocada em registos de aplicação durante a investigação de uma falha?

**Critérios de autoavaliação (0–2 pontos por pergunta):**

- **0:** resposta ausente ou contradiz o código.
- **1:** identifica o conceito, mas não o liga a evidência concreta ou confunde o estado atual com a recomendação.
- **2:** explica causa e consequência, aponta a camada/fonte relevante e distingue claramente implementação existente de prática proposta.

Resultado indicativo: **16–20** demonstra domínio dos conceitos deste guia; **10–15** sugere rever as camadas em que houve confusão; **0–9** recomenda repetir os exercícios de rastreamento antes de alterar o projeto. Esta escala é formativa, não uma certificação.

---

### Referências de estudo

As referências abaixo são documentação primária ou normas; o guia acima resume os conceitos com palavras próprias e aplica-os ao estado atual deste repositório.

- [FastAPI — Primeiros passos](https://fastapi.tiangolo.com/tutorial/first-steps/)
- [FastAPI — Dependências](https://fastapi.tiangolo.com/tutorial/dependencies/)
- [FastAPI — Corpo do pedido](https://fastapi.tiangolo.com/tutorial/body/)
- [FastAPI — Tratamento de erros](https://fastapi.tiangolo.com/tutorial/handling-errors/)
- [OpenAPI Specification](https://spec.openapis.org/oas/latest.html)
- [SQLAlchemy — ORM Quick Start](https://docs.sqlalchemy.org/en/20/orm/quickstart.html)
- [SQLAlchemy — Sessões](https://docs.sqlalchemy.org/en/20/orm/session_basics.html)
- [Alembic — Tutorial](https://alembic.sqlalchemy.org/en/latest/tutorial.html)
- [Python — Ambientes virtuais](https://docs.python.org/3/library/venv.html)
- [SQLite — Documentação](https://www.sqlite.org/docs.html)
- [SQLite — Ativação de chaves estrangeiras](https://www.sqlite.org/foreignkeys.html)
- [OWASP — Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
- [RFC 9110 — HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html)

---

<a id="windows"></a>

## Windows 🪟

Instale Python 3 com o launcher `py` disponível. Abra o PowerShell na pasta do projeto. Os comandos usam diretamente o Python do ambiente virtual, por isso não é necessário ativá-lo.

---

### Instalar dependências no Windows

Execute uma vez, numa nova instalação:

```powershell
$ErrorActionPreference = 'Stop'
if (-not (Test-Path .\main.py) -or -not (Test-Path .\alembic.ini)) {
    throw "Abra o PowerShell na pasta do projeto antes de continuar."
}
if (Test-Path .\.venv) {
    throw "A pasta .venv já existe. Não crie outro ambiente por cima dela; siga a nota abaixo."
}
py -3 -m venv .venv
if ($LASTEXITCODE -ne 0) { throw "Não foi possível criar o ambiente virtual." }
.\.venv\Scripts\python.exe -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw "Não foi possível atualizar o pip." }
.\.venv\Scripts\python.exe -m pip install fastapi uvicorn sqlalchemy passlib bcrypt python-dotenv python-jose alembic
if ($LASTEXITCODE -ne 0) { throw "A instalação das dependências falhou." }
.\.venv\Scripts\python.exe -m pip check
if ($LASTEXITCODE -ne 0) { throw "A verificação das dependências falhou." }
```

> [!TIP]
> Se já criou `.venv`, não execute este bloco completo nem volte a criá-lo. Use o bloco seguinte para reparar ou atualizar as dependências.

Para reparar ou atualizar as dependências num ambiente `.venv` existente, execute:

```powershell
if (-not (Test-Path .\main.py) -or -not (Test-Path .\alembic.ini)) {
    throw "Abra o PowerShell na pasta do projeto antes de continuar."
}
if (-not (Test-Path .\.venv\Scripts\python.exe)) {
    throw "Não foi encontrado o Python do ambiente .venv."
}
.\.venv\Scripts\python.exe -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw "Não foi possível atualizar o pip." }
.\.venv\Scripts\python.exe -m pip install fastapi uvicorn sqlalchemy passlib bcrypt python-dotenv python-jose alembic
if ($LASTEXITCODE -ne 0) { throw "A instalação das dependências falhou." }
.\.venv\Scripts\python.exe -m pip check
if ($LASTEXITCODE -ne 0) { throw "A verificação das dependências falhou." }
```

Se o Python do ambiente indicar `No module named pip`, inicialize primeiro o `pip` incluído no Python:

```powershell
.\.venv\Scripts\python.exe -m ensurepip --upgrade
```

Depois, execute o bloco de reparação/atualização acima. Não repita o bloco de instalação inicial, pois ele também tenta criar `.venv`.

---

### Ativar o ambiente virtual no Windows (opcional)

Não é necessário ativar `.venv` para usar os comandos deste README. Se preferir ativá-lo e o PowerShell bloquear scripts, permita-os apenas na sessão atual:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

---

### Iniciar a aplicação no Windows

> [!WARNING]
> A instalação das dependências não corrige o erro de sintaxe atual em `auth_routes.py` (`dic_info {"sub": ...}`). Se `ACCESS_TOKEN_EXPIRE_MINUTES` não for um inteiro, a configuração também falha antes da importação das rotas. Enquanto existir qualquer um destes erros, `/docs` não fica disponível.

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Deixe o terminal aberto enquanto a aplicação estiver em execução. Abra a documentação interativa em [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

---

### Comandos Alembic no Windows

O projeto já contém configuração e migração do Alembic. **Não execute `alembic init` novamente.**

> [!WARNING]
> Os comandos seguintes criam ou alteram `pizzaria.db`, não a base de dados `database.db` usada pela aplicação. Não os execute como passo de instalação, para corrigir o registo ou se não pretender alterar a base de dados do Alembic.

Se pretender deliberadamente aplicar as migrações existentes a `pizzaria.db`:

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
```

Quando os modelos forem alterados, gere uma migração, reveja o ficheiro gerado e aplique-a. A configuração atual do Alembic continua a apontar para `pizzaria.db`, não para a base de dados da aplicação:

```powershell
.\.venv\Scripts\python.exe -m alembic revision --autogenerate -m "Describe the change"
.\.venv\Scripts\python.exe -m alembic upgrade head
```

---

### Reinstalar o ambiente no Windows

Use este procedimento para resolução de problemas quando o ambiente virtual estiver corrompido, houver erros de dependências ou for necessário reinstalar os pacotes do projeto do zero.

O procedimento remove e recria **apenas** `.venv`; não apaga nem recria as bases de dados e não executa migrações.

Antes de remover `.venv`:

1. Pare o servidor premindo **Ctrl+C** no terminal onde foi iniciado.
2. Se o ambiente estiver ativado, execute `deactivate`.
3. Feche os terminais que possam estar a executar Python a partir de `.venv` e abra um **novo terminal** na pasta do projeto, onde existem `main.py` e `alembic.ini`.

> [!WARNING]
> Não prossiga se a remoção de `.venv` der erro. Um erro de remoção pode não impedir automaticamente a execução dos comandos seguintes. Se `.venv` permanecer bloqueado, feche aplicações/terminais que estejam a usar esse ambiente e tente novamente num terminal novo. Se continuar bloqueado, reinicie o computador antes de voltar a tentar; não crie outro ambiente sobre uma remoção incompleta.

```powershell
$ErrorActionPreference = 'Stop'
if (-not (Test-Path .\main.py) -or -not (Test-Path .\alembic.ini)) {
    throw "Abra o PowerShell na pasta do projeto antes de continuar."
}
if (Test-Path .\.venv) {
    Remove-Item -LiteralPath .\.venv -Recurse -Force -ErrorAction Stop
}
if (Test-Path .\.venv) {
    throw "A pasta .venv ainda existe. Não tente criar um ambiente por cima dela."
}
py -3 -m venv .venv
if ($LASTEXITCODE -ne 0) { throw "Não foi possível criar o ambiente virtual." }
.\.venv\Scripts\python.exe -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw "Não foi possível atualizar o pip." }
.\.venv\Scripts\python.exe -m pip install fastapi uvicorn sqlalchemy passlib bcrypt python-dotenv python-jose alembic
if ($LASTEXITCODE -ne 0) { throw "A instalação das dependências falhou." }
.\.venv\Scripts\python.exe -m pip check
if ($LASTEXITCODE -ne 0) { throw "A verificação das dependências falhou." }
.\.venv\Scripts\python.exe -c "from passlib.context import CryptContext; context = CryptContext(schemes=['bcrypt'], deprecated='auto'); hashed = context.hash('teste-ambiente'); assert context.verify('teste-ambiente', hashed); print('Verificação bcrypt OK.')"
if ($LASTEXITCODE -ne 0) { throw "A verificação bcrypt falhou." }
```

O último comando verifica apenas que Passlib e bcrypt conseguem criar e verificar um hash de teste; não importa a aplicação nem executa consultas à base de dados. A aplicação continua sem poder arrancar enquanto persistir o erro de sintaxe em `auth_routes.py`.

> [!WARNING]
> **Não execute comandos Alembic como parte da reinstalação do ambiente.** A reinstalação de pacotes não requer alterações à base de dados. O procedimento elimina e recria apenas `.venv`; os ficheiros SQLite (`database.db` e `pizzaria.db`) e o ficheiro `.env`, se existir, não são alterados.

---

### Desinstalar o ambiente no Windows

O procedimento recomendado para remover **todas as dependências instaladas para este projeto** é eliminar o ambiente virtual `.venv`. Não é necessário desinstalar cada pacote individualmente.

#### Parar a aplicação e sair do ambiente

Se o servidor estiver a correr, volte ao respetivo terminal e prima **Ctrl+C**. Se ativou o ambiente virtual, saia dele antes de o remover:

```powershell
deactivate
```

Se não ativou `.venv`, ignore este comando.

---

#### Eliminar o ambiente virtual

Execute na pasta do projeto:

```powershell
if (-not (Test-Path .\main.py) -or -not (Test-Path .\alembic.ini)) {
    throw "Abra o PowerShell na pasta do projeto antes de continuar."
}
if (Test-Path .\.venv) {
    Remove-Item -LiteralPath .\.venv -Recurse -Force -ErrorAction Stop
}
```

---

#### Remover apenas alguns pacotes

Use esta opção apenas se quiser manter `.venv` para outros fins. Execute o comando a partir da pasta do projeto e confirme que os pacotes removidos não são necessários para esses outros fins. Escolha este procedimento **em vez** de remover o ambiente virtual.

```powershell
.\.venv\Scripts\python.exe -m pip uninstall fastapi uvicorn sqlalchemy passlib bcrypt python-jose python-dotenv python-multipart alembic
```

O `pip` pede confirmação. `python-jose` e `python-multipart` são opcionais e podem não estar instalados. A desinstalação seletiva **não remove automaticamente todas as dependências transitivas**; por isso, eliminar `.venv` é a forma mais completa de limpar o ambiente do projeto.

> [!WARNING]
> Estes comandos destinam-se apenas ao ambiente `.venv`. Não os substitua por `pip uninstall` ou `py -m pip uninstall` fora do ambiente virtual: isso pode remover pacotes globais usados por outros projetos.

---

#### Eliminar opcionalmente a base de dados

As bases de dados SQLite podem conter dados e **não** são removidas ao eliminar `.venv`. Só as apague se quiser mesmo perder esses dados e depois de parar a aplicação e criar qualquer cópia de segurança necessária.

Neste projeto, o motor SQLAlchemy da aplicação usa `database.db`, enquanto o Alembic está configurado para `pizzaria.db`. Verifique cada ficheiro antes de o remover. Confirme que está na pasta do projeto. Os comandos seguintes são opcionais e eliminam os dois ficheiros de base de dados, caso existam.

```powershell
if (-not (Test-Path .\main.py) -or -not (Test-Path .\alembic.ini)) {
    throw "Abra o PowerShell na pasta do projeto antes de continuar."
}
if (Test-Path .\database.db -PathType Leaf) { Remove-Item .\database.db -Confirm -ErrorAction Stop }
if (Test-Path .\pizzaria.db -PathType Leaf) { Remove-Item .\pizzaria.db -Confirm -ErrorAction Stop }
```

---

<a id="linux-macos-e-github-codespaces"></a>

## Linux, macOS e GitHub Codespaces 🐧

Instale Python 3 e use um terminal Bash aberto na pasta do projeto. No macOS, instale Python 3 através do método que já utiliza.

---

### Instalar dependências em Linux, macOS e Codespaces

Se `venv` não estiver disponível em Debian/Ubuntu, instale o respetivo pacote antes de criar o ambiente:

```bash
sudo apt update
sudo apt install -y python3-venv
```

Depois, execute uma vez:

```bash
set -e
if [ ! -f main.py ] || [ ! -f alembic.ini ]; then
    echo "Abra o terminal na pasta do projeto antes de continuar." >&2
    exit 1
fi
if [ -e .venv ]; then
    echo "A pasta .venv já existe. Não crie outro ambiente por cima dela; siga a nota abaixo." >&2
    exit 1
fi
python3 -m venv .venv
./.venv/bin/python -m pip install --upgrade pip
./.venv/bin/python -m pip install fastapi uvicorn sqlalchemy passlib bcrypt python-dotenv python-jose alembic
./.venv/bin/python -m pip check
```

> [!TIP]
> Se já criou `.venv`, não execute este bloco completo nem volte a criá-lo. Use o bloco seguinte para reparar ou atualizar as dependências.

Para reparar ou atualizar as dependências num ambiente `.venv` existente, execute:

```bash
set -e
if [ ! -f main.py ] || [ ! -f alembic.ini ]; then
    echo "Abra o terminal na pasta do projeto antes de continuar." >&2
    exit 1
fi
if [ ! -x ./.venv/bin/python ]; then
    echo "Não foi encontrado o Python do ambiente .venv." >&2
    exit 1
fi
./.venv/bin/python -m pip install --upgrade pip
./.venv/bin/python -m pip install fastapi uvicorn sqlalchemy passlib bcrypt python-dotenv python-jose alembic
./.venv/bin/python -m pip check
```

Se o Python do ambiente indicar `No module named pip`, inicialize primeiro o `pip` incluído no Python:

```bash
./.venv/bin/python -m ensurepip --upgrade
```

Depois, execute o bloco de reparação/atualização acima. Não repita o bloco de instalação inicial, pois ele também tenta criar `.venv`. Em Debian/Ubuntu, instale `python3-venv` antes de criar o ambiente se o suporte a `venv` ou `ensurepip` não estiver disponível.

---

### Iniciar a aplicação em Linux, macOS e Codespaces

> [!WARNING]
> A instalação das dependências não corrige o erro de sintaxe atual em `auth_routes.py` (`dic_info {"sub": ...}`). Se `ACCESS_TOKEN_EXPIRE_MINUTES` não for um inteiro, a configuração também falha antes da importação das rotas. Enquanto existir qualquer um destes erros, `/docs` não fica disponível.

**Linux ou macOS:**

```bash
./.venv/bin/python -m uvicorn main:app --reload
```

**GitHub Codespaces:**

```bash
./.venv/bin/python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Deixe o terminal aberto enquanto a aplicação estiver em execução. No Linux ou macOS, abra [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs). No Codespaces, abra a área **Ports** (Portas) no VS Code e use a URL encaminhada para a porta `8000`. `0.0.0.0` é o endereço de escuta do servidor, não um endereço para abrir no navegador.

---

### Comandos Alembic em Linux, macOS e Codespaces

O projeto já contém configuração e migração do Alembic. **Não execute `alembic init` novamente.**

> [!WARNING]
> Os comandos seguintes criam ou alteram `pizzaria.db`, não a base de dados `database.db` usada pela aplicação. Não os execute como passo de instalação, para corrigir o registo ou se não pretender alterar a base de dados do Alembic.

Se pretender deliberadamente aplicar as migrações existentes a `pizzaria.db`:

```bash
./.venv/bin/python -m alembic upgrade head
```

Quando os modelos forem alterados, gere uma migração, reveja o ficheiro gerado e aplique-a. A configuração atual do Alembic continua a apontar para `pizzaria.db`, não para a base de dados da aplicação:

```bash
./.venv/bin/python -m alembic revision --autogenerate -m "Describe the change"
./.venv/bin/python -m alembic upgrade head
```

---

### Reinstalar o ambiente em Linux, macOS e Codespaces

Use este procedimento para resolução de problemas quando o ambiente virtual estiver corrompido, houver erros de dependências ou for necessário reinstalar os pacotes do projeto do zero.

O procedimento remove e recria **apenas** `.venv`; não apaga nem recria as bases de dados e não executa migrações.

Antes de remover `.venv`:

1. Pare o servidor premindo **Ctrl+C** no terminal onde foi iniciado.
2. Se o ambiente estiver ativado, execute `deactivate`.
3. Feche os terminais que possam estar a executar Python a partir de `.venv` e abra um **novo terminal** na pasta do projeto, onde existem `main.py` e `alembic.ini`.

> [!WARNING]
> Não prossiga se a remoção de `.venv` der erro. Se `.venv` permanecer bloqueado, feche aplicações/terminais que estejam a usar esse ambiente e tente novamente num terminal novo. Se continuar bloqueado, reinicie o computador antes de voltar a tentar; não crie outro ambiente sobre uma remoção incompleta.

```bash
set -e
if [ ! -f main.py ] || [ ! -f alembic.ini ]; then
    echo "Abra o terminal na pasta do projeto antes de continuar." >&2
    exit 1
fi
if [ -d .venv ]; then rm -rf -- .venv; fi
if [ -e .venv ]; then
    echo "A pasta .venv ainda existe. Não tente criar um ambiente por cima dela." >&2
    exit 1
fi
python3 -m venv .venv
./.venv/bin/python -m pip install --upgrade pip
./.venv/bin/python -m pip install fastapi uvicorn sqlalchemy passlib bcrypt python-dotenv python-jose alembic
./.venv/bin/python -m pip check
./.venv/bin/python -c "from passlib.context import CryptContext; context = CryptContext(schemes=['bcrypt'], deprecated='auto'); hashed = context.hash('teste-ambiente'); assert context.verify('teste-ambiente', hashed); print('Verificação bcrypt OK.')"
```

O último comando verifica apenas que Passlib e bcrypt conseguem criar e verificar um hash de teste; não importa a aplicação nem executa consultas à base de dados. A aplicação continua sem poder arrancar enquanto persistir o erro de sintaxe em `auth_routes.py`.

> [!WARNING]
> **Não execute comandos Alembic como parte da reinstalação do ambiente.** A reinstalação de pacotes não requer alterações à base de dados. O procedimento elimina e recria apenas `.venv`; os ficheiros SQLite (`database.db` e `pizzaria.db`) e o ficheiro `.env`, se existir, não são alterados.

---

### Desinstalar o ambiente em Linux, macOS e Codespaces

O procedimento recomendado para remover **todas as dependências instaladas para este projeto** é eliminar o ambiente virtual `.venv`. Não é necessário desinstalar cada pacote individualmente.

#### Parar a aplicação e sair do ambiente

Se o servidor estiver a correr, volte ao respetivo terminal e prima **Ctrl+C**. Se ativou o ambiente virtual, saia dele antes de o remover:

```bash
deactivate
```

Se não ativou `.venv`, ignore este comando.

---

#### Eliminar o ambiente virtual

Execute na pasta do projeto:

```bash
if [ ! -f main.py ] || [ ! -f alembic.ini ]; then
    echo "Abra o terminal na pasta do projeto antes de continuar." >&2
    exit 1
fi
if [ -d .venv ]; then rm -rf -- .venv || exit 1; fi
```

---

Isto remove o Python do ambiente virtual e os pacotes aí instalados, incluindo FastAPI, Uvicorn, SQLAlchemy, Passlib, Alembic e dependências transitivas como `bcrypt` (se estiver instalado). **Não** desinstala o Python global do computador nem remove o código, as migrações ou os restantes ficheiros do projeto.

---

#### Remover apenas alguns pacotes

Use esta opção apenas se quiser manter `.venv` para outros fins. Execute o comando a partir da pasta do projeto e confirme que os pacotes removidos não são necessários para esses outros fins. Escolha este procedimento **em vez** de remover o ambiente virtual.

```bash
./.venv/bin/python -m pip uninstall fastapi uvicorn sqlalchemy passlib bcrypt python-jose python-dotenv python-multipart alembic
```

O `pip` pede confirmação. `python-jose` e `python-multipart` são opcionais e podem não estar instalados. A desinstalação seletiva **não remove automaticamente todas as dependências transitivas**; por isso, eliminar `.venv` é a forma mais completa de limpar o ambiente do projeto.

> [!WARNING]
> Estes comandos destinam-se apenas ao ambiente `.venv`. Não os substitua por `pip uninstall` ou `python3 -m pip uninstall` fora do ambiente virtual: isso pode remover pacotes globais usados por outros projetos. Em Linux, não remova com `pip` pacotes Python geridos pelo sistema operativo.

---

#### Eliminar opcionalmente a base de dados

As bases de dados SQLite podem conter dados e **não** são removidas ao eliminar `.venv`. Só as apague se quiser mesmo perder esses dados e depois de parar a aplicação e criar qualquer cópia de segurança necessária.

Neste projeto, o motor SQLAlchemy da aplicação usa `database.db`, enquanto o Alembic está configurado para `pizzaria.db`. Verifique cada ficheiro antes de o remover. Confirme que está na pasta do projeto. Os comandos seguintes são opcionais e eliminam os dois ficheiros de base de dados, caso existam.

```bash
if [ ! -f main.py ] || [ ! -f alembic.ini ]; then
    echo "Abra o terminal na pasta do projeto antes de continuar." >&2
    exit 1
fi
for database in database.db pizzaria.db; do
    if [ -f "$database" ]; then
        rm -i -- "$database"
    fi
done
```

O terminal Bash usa `rm -i` para pedir confirmação antes de apagar cada ficheiro existente; os ficheiros que não existam são ignorados. Confirme que os caminhos correspondem às bases de dados que pretende eliminar.

---

## Rotas disponíveis

| Método | Caminho | Comportamento no código atual |
|---|---|---|
| `GET` | `/auth/` | Deverá devolver uma mensagem introdutória depois de corrigido o erro de sintaxe que atualmente impede a importação da aplicação. |
| `POST` | `/auth/register` | Recebe `UserSchema` com `name`, `email`, `password`, `active` e `admin`. Depois de a aplicação poder arrancar, a referência a `users.name` falha porque o modelo define `users.username`. |
| `POST` | `/auth/login` | Recebe `LoginSchema`. Depois de corrigido o erro de sintaxe, credenciais inválidas levam a `400`; credenciais válidas levam a `AttributeError` porque `authenticate_user()` devolve `True`, mas a rota tenta ler `user.id`. A construção do token tenta assinar um JWT, mas não chega a ser executada no estado atual. |
| `GET` | `/orders/` | Devolve uma mensagem introdutória do conjunto de rotas de encomendas, caso a aplicação consiga arrancar. |
| `POST` | `/orders/register_order` | Recebe `OrderSchema` com `user_id`, mas chama `Order()` sem os argumentos `email` e `status` requeridos pelo construtor. |

O FastAPI fornece a documentação em `/docs` e o esquema OpenAPI em `/openapi.json` quando a aplicação pode ser importada. Atualmente, o erro de sintaxe em `auth_routes.py` impede o arranque, pelo que estes endereços não estão disponíveis. Depois de corrigido, a aplicação não define uma rota para `/`, pelo que `http://127.0.0.1:8000/` deverá responder `404`.

> [!WARNING]
> Não use credenciais reais nestas rotas. Atualmente a aplicação nem sequer arranca devido a um erro de sintaxe. Depois de corrigido, o registo, o login, a criação de encomendas e a geração de tokens continuam com as falhas descritas nesta secção. Uma aplicação real exige HTTPS, proteção dos registos, tratamento seguro de erros e armazenamento adequado da palavra-passe.

---

## Estado atual

- `auth_routes.py` contém uma expressão inválida (`dic_info {"sub": ...}`) em `create_token()`. A aplicação não importa e o servidor não arranca até este erro de sintaxe ser corrigido.
- Depois de corrigida a sintaxe, o registo continua a consultar `users.name` em vez de `users.username`; o login recebe um booleano e tenta aceder a `user.id`; e `create_order()` chama `Order()` sem `email` e `status`.
- `create_token()` contém código para assinar um JWT com a configuração carregada por `main.py`, mas depende da correção da sintaxe e de uma chave/algoritmo válidos. `active=null` no registo pode passar `None` como palavra-passe; `is_admin` não é persistido como coluna; e `OrderItem` chama um método inexistente. Ver [Problemas conhecidos ao executar](#problemas-conhecidos-ao-executar) e [Modelo de dados](#modelo-de-dados).
- As rotas de encomendas são incompletas: existe uma tentativa de criação, mas não há operações funcionais para criar, consultar, alterar ou cancelar encomendas.

Este projeto ainda não está pronto para produção nem para processar credenciais reais.

---
