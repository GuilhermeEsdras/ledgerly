<p align="center">
  <a href="https://lab.esdras.tech/ledgerly/">
    <img src="docs/assets/banner.pt-BR.png" alt="Ledgerly: cada centavo no lugar, mesmo sob pressão. Uma carteira digital feita com Nuxt, FastAPI e PostgreSQL." width="100%">
  </a>
</p>

<p align="center">
  <a href="README.md">English</a> · <strong>Português (Brasil)</strong> · <a href="README.es.md">Español</a>
</p>

<p align="center">
  <a href="https://lab.esdras.tech/ledgerly/"><img alt="Demo no ar" src="https://img.shields.io/badge/no%20ar-lab.esdras.tech%2Fledgerly-8b5cf6?style=flat-square"></a>
  <a href="https://lab.esdras.tech/ledgerly/docs"><img alt="Docs de engenharia" src="https://img.shields.io/badge/docs-engenharia-a78bfa?style=flat-square"></a>
  <a href="https://lab.esdras.tech/ledgerly/api/docs"><img alt="Docs da API" src="https://img.shields.io/badge/API-Swagger%20UI-38bdf8?style=flat-square"></a>
  <img alt="Nuxt 4" src="https://img.shields.io/badge/Nuxt-4-00DC82?style=flat-square&logo=nuxt&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-Python%203.12-009688?style=flat-square&logo=fastapi&logoColor=white">
  <img alt="PostgreSQL" src="https://img.shields.io/badge/PostgreSQL-17-4169E1?style=flat-square&logo=postgresql&logoColor=white">
  <a href="LICENSE"><img alt="Licença MIT" src="https://img.shields.io/badge/licen%C3%A7a-MIT-lightgrey?style=flat-square"></a>
</p>

# Ledgerly

Uma carteira digital pequena: abra contas, deposite, saque, transfira e consulte o extrato.
O domínio é simples de propósito, para o foco ficar no que mantém correto um código que mexe com
dinheiro: **centavos inteiros**, **transações no banco com bloqueio de linha**, **escrita
idempotente** e uma API em **Clean Architecture**, cujas regras rodam sem framework web nem banco.

> [!NOTE]
> Projeto de portfólio, só com dinheiro de demonstração. Ainda não há login: o link de uma conta é a chave dela.
> As contas de demonstração são apagadas depois de 48 horas, e a API limita as escritas para proteger os planos gratuitos.

## ✨ O que dá para testar

| | |
|---|---|
| 🏦 **Contas** | Abra contas ou crie, com um clique, duas contas de exemplo já com histórico. Cada uma é um cartão que inclina sob o ponteiro. |
| 💸 **Movimentações** | Depósito, saque e transferência, com validação e estados de carregando e de erro. |
| 📒 **Extrato** | Agrupado por dia, com o saldo depois de cada movimento, paginado por cursor. |
| 🔁 **Reenvio** | Reenvie a última operação com a mesma `Idempotency-Key`: a API devolve a primeira resposta e o saldo não muda. |
| 🏁 **Corrida** | Dispare dois saques do saldo inteiro no mesmo instante: o bloqueio de linha deixa passar exatamente um, e o outro recebe `409 insufficient_funds`. |
| 🔎 **Por dentro** | Cada requisição da página, com método, caminho, status, tempo e chave. |
| 📐 **Docs de engenharia** | [`/ledgerly/docs`](https://lab.esdras.tech/ledgerly/docs): a arquitetura, um depósito passo a passo, SOLID com arquivos reais, a stack e como escalaria. |
| 🌐 **Três idiomas** | Inglês, português do Brasil e espanhol, escolhidos pelo navegador e trocáveis no topo da página. |

## 🧱 Como as peças se encaixam

```mermaid
flowchart LR
  B[Navegador] -->|/ledgerly/*| L[lab.esdras.tech<br/>proxy Next.js]
  L -->|/ledgerly/api/*| A[FastAPI<br/>Vercel Function · gru1]
  L -->|/ledgerly/*| W[Nuxt 4<br/>Vercel · gru1]
  A -->|SQLAlchemy + psycopg| D[(PostgreSQL<br/>Neon · São Paulo)]
```

Dentro da API, quatro anéis com dependências apontando só para dentro:

```mermaid
flowchart LR
  H[interfaces/http<br/>FastAPI] --> AP[application<br/>casos de uso, portas]
  I[infrastructure<br/>SQLAlchemy] --> AP
  AP --> D[domain<br/>Money, Account]
```

O navegador só chama `/ledgerly/api` na própria origem da página, então não há CORS. Detalhes em
[Arquitetura](docs/pt-BR/ARCHITECTURE.md).

## 🧠 Decisões principais

- **Centavos inteiros.** Valores são `int` do banco até a tela, embrulhados no domínio em `Money`.
  Ponto flutuante não representa 0,10 com exatidão; centavos inteiros sim.
- **Bloqueio de linha.** Saque e transferência leem a conta com `SELECT ... FOR UPDATE` dentro de
  uma transação. Uma segunda requisição espera a primeira terminar e já enxerga o saldo novo.
  Transferências bloqueiam as duas contas sempre na mesma ordem, para não haver deadlock.
- **Escrita idempotente.** Toda escrita aceita `Idempotency-Key`. A primeira resposta fica guardada;
  repetir a chave devolve essa resposta (`Idempotent-Replayed: true`) sem aplicar de novo.
- **Clean Architecture.** Domínio puro, casos de uso com portas (`typing.Protocol`), infraestrutura
  SQLAlchemy e uma camada HTTP fina com um único mapa de código de erro para status.
- **Uma fonte para cada limite.** 60 caracteres no nome, 140 na descrição e o teto por operação
  nascem no domínio e chegam ao front end pelo schema OpenAPI, gerados.

A justificativa completa, com o que foi trocado em cada caso, está em
[Decisões](docs/pt-BR/DECISIONS.md).

## 🛠️ Stack

| Camada | Tecnologia |
|---|---|
| Front end | Nuxt 4, Vue 3, TypeScript, Vitest, ESLint, Unicorn Studio (fundo WebGL) |
| API | Python 3.12, FastAPI, Pydantic, SQLAlchemy 2.0, Alembic, pytest, Ruff |
| Banco | PostgreSQL (Neon em produção, Docker localmente) |
| Contrato | Schema OpenAPI exportado pela API → tipos e limites TypeScript gerados para o front end |
| CI | GitHub Actions, um workflow por app, disparado por caminho |
| Hospedagem | Vercel (front end + API como Python Function), servidos em `lab.esdras.tech` |

Toda versão é fixa (`==` no Python, versões exatas no `package.json`), e os lockfiles são
versionados.

## 📁 Estrutura

```text
ledgerly/
├─ apps/
│  ├─ api/                FastAPI: domain → application → infrastructure → interfaces/http
│  └─ web/                Nuxt, por feature (accounts, demo, docs), servido em /ledgerly/
├─ docs/
│  ├─ en/ pt-BR/ es/      arquitetura, decisões, princípios de engenharia
│  ├─ ROADMAP.md          o que está pronto e o que vem depois
│  └─ DEPLOY.md           Vercel, Neon e o proxy do lab
├─ docker-compose.yml     Postgres local (+ contêiner opcional da API)
├─ Makefile               tarefas comuns: `make help`
└─ .github/workflows/     CI de cada app
```

## 🚀 Rodando localmente

Requisitos: [uv](https://docs.astral.sh/uv/), Node.js 22+, pnpm e Docker (para o Postgres).

```bash
make install        # dependências da API e do web
cp apps/api/.env.example apps/api/.env
make db             # Postgres na porta 5432
make migrate        # aplica as migrations
make dev-api        # API em http://localhost:8000/ledgerly/api/docs
make dev-web        # front end em http://localhost:3000/ledgerly/
```

`make check` roda tudo o que o CI roda. A API tem testes unitários (domínio e casos de uso com
fakes em memória, sem banco) e testes de integração que precisam do Postgres e esvaziam as tabelas
depois de cada teste; use `TEST_DATABASE_URL` para manter um banco só de testes. Eles se recusam a
rodar contra um banco que não esteja em `localhost`. Depois de mudar uma rota, um schema ou um
limite da API, rode `make openapi` para atualizar os tipos e o contrato gerados do front end.

## 📚 Documentação

| Documento | Conteúdo |
|---|---|
| [Arquitetura](docs/pt-BR/ARCHITECTURE.md) | Os quatro anéis, um saque passo a passo, o formato de erro, o web por feature |
| [Decisões](docs/pt-BR/DECISIONS.md) | Centavos inteiros, lock de linha, idempotência, uma origem, Clean Architecture, limites gerados |
| [Princípios de engenharia](docs/pt-BR/ENGINEERING-PRINCIPLES.md) | SSOT, DRY, KISS, YAGNI, SOLID com arquivos reais, por que cada ferramenta, escala a milhões |
| [Roadmap](docs/ROADMAP.md) | O que está pronto e o que vem depois (em inglês) |
| [Deploy](docs/DEPLOY.md) | Vercel, Neon e o proxy de `lab.esdras.tech` (em inglês) |
| [API](apps/api/README.md) · [Web](apps/web/README.md) | Comandos e detalhes de cada app (em inglês) |

## 📄 Licença

[MIT](LICENSE) · Feito por [Guilherme Esdras](https://developer.esdras.tech)
