<a id="top"></a>

<p align="center">
  <a href="https://lab.esdras.tech/ledgerly/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://lab.esdras.tech/ledgerly/api/svg/cover?theme=dark&amp;lang=pt-BR">
      <source media="(prefers-color-scheme: light)" srcset="https://lab.esdras.tech/ledgerly/api/svg/cover?theme=light&amp;lang=pt-BR">
      <img src="https://lab.esdras.tech/ledgerly/api/svg/cover?theme=dark&amp;lang=pt-BR" alt="Ledgerly: cada centavo no lugar, mesmo sob pressão. Uma API de ledger em partida dobrada feita com Nuxt, FastAPI e PostgreSQL." width="100%">
    </picture>
  </a>
</p>

<p align="center">
  <a href="README.md">English</a> · <strong>Português (Brasil)</strong> · <a href="README.es.md">Español</a>
</p>

<!-- Badges estáticos de tecnologias e ferramentas -->
<p align="center">
  <img alt="Nuxt 4" src="https://img.shields.io/badge/Nuxt-4-00DC82?style=flat-square&logo=nuxt&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-Python%203.12-009688?style=flat-square&logo=fastapi&logoColor=white">
  <img alt="PostgreSQL 17" src="https://img.shields.io/badge/PostgreSQL-17-4169E1?style=flat-square&logo=postgresql&logoColor=white">
  <img alt="SQLAlchemy 2.0" src="https://img.shields.io/badge/SQLAlchemy-2.0-D71F00?style=flat-square&logo=sqlalchemy&logoColor=white">
  <img alt="TypeScript" src="https://img.shields.io/badge/TypeScript-strict-3178C6?style=flat-square&logo=typescript&logoColor=white">
  <a href="LICENSE"><img alt="Licença MIT" src="https://img.shields.io/badge/licen%C3%A7a-MIT-lightgrey?style=flat-square"></a>
</p>

<!-- Badges interativos e status ao vivo -->
<p align="center">
  <a href="https://lab.esdras.tech/ledgerly/"><img alt="Demo no ar" src="https://img.shields.io/badge/no%20ar-lab.esdras.tech%2Fledgerly-8b5cf6?style=flat-square"></a>
  <a href="https://lab.esdras.tech/ledgerly/docs"><img alt="Docs de engenharia" src="https://img.shields.io/badge/docs-engenharia-a78bfa?style=flat-square"></a>
  <a href="https://lab.esdras.tech/ledgerly/api/docs"><img alt="Swagger UI da API" src="https://img.shields.io/badge/API-Swagger%20UI-38bdf8?style=flat-square"></a>
  <a href="https://github.com/GuilhermeEsdras/ledgerly/actions/workflows/ci.yml"><img alt="Status do CI" src="https://github.com/GuilhermeEsdras/ledgerly/actions/workflows/ci.yml/badge.svg?branch=main"></a>
  <a href="https://lab.esdras.tech/ledgerly/api/health/db">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://lab.esdras.tech/ledgerly/api/svg/badge/status?theme=dark&amp;lang=pt-BR">
      <source media="(prefers-color-scheme: light)" srcset="https://lab.esdras.tech/ledgerly/api/svg/badge/status?theme=light&amp;lang=pt-BR">
      <img alt="Status ao vivo da API e PostgreSQL" src="https://lab.esdras.tech/ledgerly/api/svg/badge/status?theme=dark&amp;lang=pt-BR">
    </picture>
  </a>
  <a href="docs/pt-BR/DECISIONS.md">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://lab.esdras.tech/ledgerly/api/svg/badge/invariants?theme=dark&amp;lang=pt-BR">
      <source media="(prefers-color-scheme: light)" srcset="https://lab.esdras.tech/ledgerly/api/svg/badge/invariants?theme=light&amp;lang=pt-BR">
      <img alt="Invariantes do ledger" src="https://lab.esdras.tech/ledgerly/api/svg/badge/invariants?theme=dark&amp;lang=pt-BR">
    </picture>
  </a>
  <a href="SECURITY.md"><img alt="Política de segurança" src="https://img.shields.io/badge/seguran%C3%A7a-reporte%20privado-059669?style=flat-square"></a>
</p>

# Ledgerly

Uma **API de ledger** open source para os saldos do seu produto: créditos pré-pagos, carteiras, repasses a vendedores, pontos de fidelidade. O Ledgerly registra quem tem quanto, e por quê; o dinheiro em si fica no seu banco ou PSP. Ele acerta o que código de saldo costuma errar: **centavos inteiros**, **dupla entrada**, **bloqueio de linha no banco (`SELECT ... FOR UPDATE`)** e **escrita idempotente (`Idempotency-Key`)**, numa API em **Clean Architecture** cujas regras rodam sem framework web nem banco.

> [!NOTE]
> Estágio inicial. Hoje a API fala de contas, depósitos, saques e transferências em USD; chaves de API, várias moedas, lançamentos com várias pernas, reservas (holds) e webhooks vêm a seguir (veja o [Roadmap](docs/ROADMAP.md)). O playground no ar usa só dinheiro de demonstração, ainda não tem login (o link da conta é a chave dela), apaga contas demo depois de 48 horas e limita as escritas para proteger os planos gratuitos.

## Índice

- [O que dá para testar](#-o-que-dá-para-testar)
- [Por que essas garantias importam](#-por-que-essas-garantias-importam)
- [Como as peças se encaixam](#-como-as-peças-se-encaixam)
- [Stack e qualidade](#-stack-e-qualidade)
- [Estrutura](#-estrutura)
- [Rodando localmente](#-rodando-localmente)
- [Documentação conectada](#-documentação-conectada)
- [Licença e segurança](#-licença-e-segurança)

## ✨ O que dá para testar

| | |
|---|---|
| 🏦 **Contas** | Abra contas ou crie, com um clique, duas contas de exemplo já com histórico. Cada uma é um cartão que inclina sob o ponteiro. |
| 💸 **Movimentações** | Depósito, saque e transferência, com validação no domínio e estados de carregando e de erro. |
| 📒 **Extrato em dupla entrada** | Cada movimento grava partidas balanceadas (`Σ = 0`) e alimenta o extrato agrupado por dia, paginado por cursor. |
| 🔁 **Reenvio** | Reenvie a última operação com a mesma `Idempotency-Key`: a API devolve a primeira resposta (`Idempotent-Replayed: true`) e o saldo não muda. |
| 🏁 **Corrida** | Dispare dois saques do saldo inteiro no mesmo instante: `FOR UPDATE` deixa passar um e devolve `409 insufficient_funds` para o outro. |
| 🔎 **Por dentro** | Cada requisição da página, com método HTTP, caminho, status, tempo e chave de idempotência. |
| 📐 **Docs de engenharia** | [`/ledgerly/docs`](https://lab.esdras.tech/ledgerly/docs): os quatro anéis, um depósito passo a passo, SOLID com arquivos reais, a stack e como escalaria. |
| 🌐 **Três idiomas** | Inglês, português do Brasil e espanhol na interface, nos erros, na documentação e nas capas ao vivo. |

## 🛡️ Por que essas garantias importam

- **Centavos inteiros (`Money`)**: Ponto flutuante não representa `0,10` com exatidão e acumula erro de arredondamento. Todo valor segue como inteiro em centavos do banco até a tela.
- **Diário de partidas dobradas**: Toda escrita grava partidas balanceadas em `journal_entries` e `postings`, conferidas no commit por uma trigger no PostgreSQL.
- **Locks sem deadlock**: Saques e transferências travam as contas com `SELECT ... FOR UPDATE`, ordenando os UUIDs sempre do mesmo jeito nas transferências.
- **Uma origem só**: O navegador chama `/ledgerly/api/*` direto em `lab.esdras.tech`, sem CORS nem preflight extra.
- **OpenAPI como fonte única**: A API exporta `openapi.json`, e o front end gera tipos TypeScript e limites de formulário a partir dele (`pnpm gen:api`).

## 🧱 Como as peças se encaixam

```mermaid
flowchart LR
  B[Navegador] -->|/ledgerly/*| L[lab.esdras.tech<br/>proxy Next.js]
  L -->|/ledgerly/api/*| A[FastAPI<br/>Vercel Function · gru1]
  L -->|/ledgerly/*| W[Nuxt 4<br/>Vercel · gru1]
  A -->|SQLAlchemy + psycopg| D[(PostgreSQL 17<br/>Neon · São Paulo)]
```

Dentro da API, as dependências apontam só para dentro entre quatro anéis (`domain -> application <- infrastructure / interfaces/http`):

```mermaid
flowchart LR
  H[interfaces/http<br/>FastAPI · SVG · OpenAPI] --> AP[application<br/>casos de uso · portas]
  I[infrastructure<br/>SQLAlchemy · sondas] --> AP
  AP --> D[domain<br/>Money · Account · JournalEntry]
```

Detalhes em [Arquitetura](docs/pt-BR/ARCHITECTURE.md) e [Decisões](docs/pt-BR/DECISIONS.md).

<details>
<summary>Como a capa e os badges ao vivo funcionam</summary>

A capa e os badges de status no topo são gerados na hora pelo FastAPI, sem JavaScript:

- As rotas (`/svg/cover`, `/svg/badge/status`, `/svg/badge/invariants`) ficam em `interfaces/http` com `include_in_schema=False`, então não entram no `openapi.json` nem nos tipos gerados do front end.
- Cada requisição faz um `SELECT 1` rápido no PostgreSQL com limite de `1.5s`. Se o banco estiver acordando ou fora do ar, o SVG mostra estado de aquecimento ou falha sem travar o carregamento.
- O arquivo é SVG puro animado com CSS `@keyframes` (respeitando `prefers-reduced-motion`) e sem `<script>`, então o proxy `camo` do GitHub entrega tudo intacto.
- A resposta sai com `Content-Type: image/svg+xml; charset=utf-8`, `X-Content-Type-Options: nosniff` e cache curto de 30 segundos (`Cache-Control: public, max-age=30, s-maxage=30, stale-while-revalidate=60`).

</details>

## 🛠️ Stack e qualidade

| Camada | Tecnologia e verificações |
|---|---|
| **Front end** | Nuxt 4, Vue 3, TypeScript, ESLint, `vue-tsc`, Vitest, Unicorn Studio (fundo WebGL) |
| **API** | Python 3.12, FastAPI, Pydantic, SQLAlchemy 2.0, Alembic, Ruff, pytest (unitários + integração com Postgres real) |
| **Banco** | PostgreSQL 17 (Neon em produção, Docker Compose localmente) |
| **Contrato** | `scripts.export_openapi` → `openapi.json` → `pnpm gen:api` (`app/types/`) |
| **CI e segurança** | Gate único `ci-ok` com filtro de caminhos, Actions fixadas por SHA, `permissions` mínimas, Dependabot v2 e `SECURITY.md` |
| **Hospedagem** | Vercel (Web + API Function em `gru1`), servidos em `lab.esdras.tech/ledgerly` |

## 📁 Estrutura

```text
ledgerly/
├─ apps/
│  ├─ api/                FastAPI em Clean Architecture de 4 anéis (apps/api/README.md)
│  └─ web/                Nuxt 4 por feature (apps/web/README.md)
├─ docs/
│  ├─ en/ pt-BR/ es/      Arquitetura, Decisões e Princípios de Engenharia
│  ├─ DEPLOY.md           Vercel, Neon e proxy de lab.esdras.tech
│  └─ ROADMAP.md          O que está pronto e o que vem depois
├─ .github/
│  ├─ workflows/          ci.yml (gate ci-ok) + reutilizáveis api.yml e web.yml
│  └─ dependabot.yml      Atualizações semanais agrupadas por ecossistema
├─ docker-compose.yml     PostgreSQL 17 local (+ contêiner opcional da API)
├─ Makefile               Tarefas comuns (`make help`)
└─ SECURITY.md            Política de divulgação privada de vulnerabilidades
```

## 🚀 Rodando localmente

Requisitos: [uv](https://docs.astral.sh/uv/), Node.js 24 (22+), `pnpm` e Docker.

```bash
make install        # dependências da API e do Web
cp apps/api/.env.example apps/api/.env
make db             # sobe PostgreSQL 17 na porta 5432
make migrate        # aplica as migrations do Alembic
make dev-api        # API em http://localhost:8000/ledgerly/api/docs
make dev-web        # front end em http://localhost:3000/ledgerly/
```

`make check` roda tudo o que o CI roda. Depois de mudar uma rota, schema ou limite da API, rode `make openapi` para atualizar `openapi.json` e `apps/web/app/types/`.

## 📚 Documentação conectada

| Documento | Conteúdo |
|---|---|
| [README da API](apps/api/README.md) | Endpoints (incluindo rotas SVG), comandos, 4 anéis e variáveis |
| [README do Web](apps/web/README.md) | Estrutura por feature, i18n, tipos gerados, tipografia e motion |
| [Arquitetura](docs/pt-BR/ARCHITECTURE.md) | Os quatro anéis, um saque passo a passo, formato de erro, pooling serverless |
| [Decisões](docs/pt-BR/DECISIONS.md) | Centavos inteiros, lock de linha, idempotência, partida dobrada |
| [Princípios de engenharia](docs/pt-BR/ENGINEERING-PRINCIPLES.md) | SSOT, DRY, KISS, YAGNI, SOLID com arquivos reais e escala |
| [Guia de Deploy](docs/DEPLOY.md) | Produção no Neon, Vercel e proxy `lab.esdras.tech` (em inglês) |
| [Roadmap](docs/ROADMAP.md) | O que está pronto e o que vem depois (em inglês) |

## 📄 Licença e segurança

- **Licença:** [MIT](LICENSE) · Feito por [Guilherme Esdras](https://developer.esdras.tech)
- **Segurança:** Reporte vulnerabilidades de forma privada via [GitHub Security Advisories](SECURITY.md).

---

<p align="center">
  <a href="apps/api/README.md">Próximo: README da API →</a> ·
  <a href="docs/pt-BR/ARCHITECTURE.md">Arquitetura</a> ·
  <a href="#top">↑ Voltar ao topo</a>
</p>
