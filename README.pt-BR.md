<a id="top"></a>

<p align="center">
  <a href="https://lab.esdras.tech/ledgerly/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://lab.esdras.tech/ledgerly/api/svg/cover?theme=dark&amp;lang=pt-BR">
      <source media="(prefers-color-scheme: light)" srcset="https://lab.esdras.tech/ledgerly/api/svg/cover?theme=light&amp;lang=pt-BR">
      <img src="https://lab.esdras.tech/ledgerly/api/svg/cover?theme=dark&amp;lang=pt-BR" alt="Ledgerly: cada centavo no lugar, mesmo sob pressão. Uma carteira digital em partida dobrada feita com Nuxt, FastAPI e PostgreSQL." width="100%">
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

Uma **API de ledger** open source para os saldos do seu produto: créditos pré-pagos, carteiras, repasses a vendedores, pontos de fidelidade. O Ledgerly registra quem tem quanto, e por quê; o dinheiro em si fica no seu banco ou PSP. Ele acerta o que código de saldo costuma errar: **contabilidade em centavos inteiros**, **diário de partidas dobradas**, **bloqueio de linha no banco (`SELECT ... FOR UPDATE`)** e **escrita idempotente (`Idempotency-Key`)**, numa API em **Clean Architecture em 4 anéis** cujas regras de negócio rodam sem framework web nem banco de dados.

> [!NOTE]
> Estágio inicial. Hoje a API fala de contas, depósitos, saques e transferências em USD; chaves de API, várias moedas, lançamentos com várias pernas, reservas (holds) e webhooks vêm a seguir (veja o [Roadmap](docs/ROADMAP.md)). O playground no ar usa só dinheiro de demonstração, ainda não tem login (o link da conta é a chave dela), apaga contas demo após 48 horas e limita escritas para proteger os planos gratuitos.

## Índice

- [O que você pode testar ao vivo](#-o-que-você-pode-testar-ao-vivo)
- [Por que essas garantias importam](#-por-que-essas-garantias-importam)
- [Como as peças se encaixam](#-como-as-peças-se-encaixam)
- [Como o SVG ao vivo funciona](#-como-o-svg-ao-vivo-funciona)
- [Stack e qualidade](#-stack-e-qualidade)
- [Estrutura do repositório](#-estrutura-do-repositório)
- [Rodando localmente](#-rodando-localmente)
- [Documentação conectada](#-documentação-conectada)
- [Licença e segurança](#-licença-e-segurança)

## ✨ O que você pode testar ao vivo

| Funcionalidade | O que acontece na prática |
|---|---|
| 🏦 **Contas** | Abra contas ou crie, em um clique, duas contas de exemplo com histórico, exibidas em cartões com inclinação 3D. |
| 💸 **Movimentações** | Depósito, saque e transferência com validação no domínio, feedback visual e erros padronizados. |
| 📒 **Partidas dobradas** | Cada movimento grava partidas balanceadas (`Σ = 0`) e alimenta o extrato agrupado por dia com paginação por cursor. |
| 🔁 **Reenvio idempotente** | Reenvie a última operação com a mesma `Idempotency-Key`: a API devolve a resposta original (`Idempotent-Replayed: true`) sem alterar saldos. |
| 🏁 **Corrida de concorrência** | Dispare dois saques do saldo total ao mesmo tempo: `FOR UPDATE` serializa o acesso, um conclui e o outro recebe `409 insufficient_funds`. |
| 🔎 **Por dentro** | Inspetor de requisições em tempo real com método HTTP, rota, status, tempo de resposta e chave de idempotência. |
| 📐 **Docs de engenharia** | [`/ledgerly/docs`](https://lab.esdras.tech/ledgerly/docs): guia interativo dos 4 anéis, fluxo passo a passo de um depósito, SOLID em arquivos reais e plano de escala. |
| 🌐 **Três idiomas** | Inglês, português do Brasil e espanhol na interface, nas mensagens de erro, na documentação e nas capas SVG dinâmicas. |

## 🛡️ Por que essas garantias importam

- **Centavos inteiros (`Money`)**: Ponto flutuante acumula erro de arredondamento (`0.1 + 0.2 != 0.3`). Todo valor trafega e é armazenado como inteiro em centavos.
- **Partidas dobradas + trigger deferida**: Cada escrita gera lançamentos em `journal_entries` e `postings` cuja soma zero é validada no commit por trigger no PostgreSQL.
- **Locks sem deadlock**: Saques e transferências bloqueiam as contas com `SELECT ... FOR UPDATE`, ordenando os UUIDs de forma determinística em transferências.
- **Origem única**: O navegador chama `/ledgerly/api/*` diretamente em `lab.esdras.tech`, eliminando CORS e preflights desnecessários.
- **OpenAPI como SSOT**: A API exporta `openapi.json` e o front end gera tipos TypeScript e limites de formulário diretamente dele (`pnpm gen:api`).

## 🧱 Como as peças se encaixam

```mermaid
flowchart LR
  B[Navegador] -->|/ledgerly/*| L[lab.esdras.tech<br/>proxy Next.js]
  L -->|/ledgerly/api/*| A[FastAPI<br/>Vercel Function · gru1]
  L -->|/ledgerly/*| W[Nuxt 4<br/>Vercel · gru1]
  A -->|SQLAlchemy + psycopg| D[(PostgreSQL 17<br/>Neon · São Paulo)]
```

Na API, as dependências apontam exclusivamente para dentro entre os quatro anéis (`domain -> application <- infrastructure / interfaces/http`):

```mermaid
flowchart LR
  H[interfaces/http<br/>FastAPI · SVG · OpenAPI] --> AP[application<br/>casos de uso · portas]
  I[infrastructure<br/>SQLAlchemy · sondas] --> AP
  AP --> D[domain<br/>Money · Account · JournalEntry]
```

Veja os detalhes em [Arquitetura](docs/pt-BR/ARCHITECTURE.md) e [Decisões](docs/pt-BR/DECISIONS.md).

## 🎨 Como o SVG ao vivo funciona

A capa animada e os badges de status no topo deste README são gerados dinamicamente pelo FastAPI com **zero JavaScript**:

1. **Isolamento na borda HTTP**: As rotas (`/svg/cover`, `/svg/badge/status`, `/svg/badge/invariants`) vivem apenas na camada `interfaces/http` com `include_in_schema=False`, sem poluir o `openapi.json` nem os tipos gerados no front end.
2. **Sonda leve em tempo real**: Um verificador rápido na infraestrutura consulta a disponibilidade da API e executa `SELECT 1` no PostgreSQL com timeout curto (`1.5s`), aplicando fallback gracioso (`aquecendo` / `degradada`) durante cold starts ou falhas.
3. **SVG puro + CSS `@keyframes`**: As animações usam apenas CSS `@keyframes` com suporte a `prefers-reduced-motion` e zero tags `<script>`, mantendo compatibilidade total com o proxy `camo` do GitHub.
4. **Cache curto e tema automático**: As respostas entregam `Content-Type: image/svg+xml; charset=utf-8`, `X-Content-Type-Options: nosniff` e `Cache-Control: public, max-age=30, s-maxage=30, stale-while-revalidate=60`, enquanto `<picture>` + `prefers-color-scheme` alterna automaticamente entre `dark` e `light`.

## 🛠️ Stack e qualidade

| Camada | Tecnologias e Verificações |
|---|---|
| **Front end** | Nuxt 4, Vue 3, TypeScript, ESLint, `vue-tsc`, Vitest, Unicorn Studio (fundo WebGL) |
| **API** | Python 3.12, FastAPI, Pydantic, SQLAlchemy 2.0, Alembic, Ruff, pytest (unitários + integração com Postgres real) |
| **Banco** | PostgreSQL 17 (Neon em produção, Docker Compose localmente) |
| **Contrato** | `scripts.export_openapi` → `openapi.json` → `pnpm gen:api` (`app/types/`) |
| **CI e Segurança** | Gate único `ci-ok` com filtro de caminhos, Actions fixadas por SHA, `permissions` mínimas, Dependabot v2 e `SECURITY.md` |
| **Hospedagem** | Vercel (Web + API Function em `gru1`), servidos sob `lab.esdras.tech/ledgerly` |

## 📁 Estrutura do repositório

```text
ledgerly/
├─ apps/
│  ├─ api/                FastAPI em Clean Architecture de 4 anéis (apps/api/README.md)
│  └─ web/                Nuxt 4 organizado por feature (apps/web/README.md)
├─ docs/
│  ├─ en/ pt-BR/ es/      Arquitetura, Decisões e Princípios de Engenharia
│  ├─ DEPLOY.md           Configuração de Vercel, Neon e proxy do lab
│  └─ ROADMAP.md          Entregas concluídas e próximos passos
├─ .github/
│  ├─ workflows/          ci.yml (gate ci-ok) + reutilizáveis api.yml e web.yml
│  └─ dependabot.yml      Atualizações semanais agrupadas por ecossistema
├─ docker-compose.yml     PostgreSQL 17 local (+ contêiner opcional da API)
├─ Makefile               Atalhos de desenvolvimento (`make help`)
└─ SECURITY.md            Política de divulgação privada de vulnerabilidades
```

## 🚀 Rodando localmente

Requisitos: [uv](https://docs.astral.sh/uv/), Node.js 24 (22+), `pnpm` e Docker.

```bash
make install        # instala dependências da API e do Web
cp apps/api/.env.example apps/api/.env
make db             # sobe PostgreSQL 17 na porta 5432
make migrate        # aplica as migrations do Alembic
make dev-api        # API em http://localhost:8000/ledgerly/api/docs
make dev-web        # front end em http://localhost:3000/ledgerly/
```

Execute todas as verificações com `make check`. Sempre que alterar rotas, schemas ou limites da API, rode `make openapi` para atualizar `openapi.json` e `apps/web/app/types/`.

## 📚 Documentação conectada

| Documento | Conteúdo |
|---|---|
| [README da API](apps/api/README.md) | Endpoints (incluindo rotas SVG), comandos, 4 anéis e variáveis |
| [README do Web](apps/web/README.md) | Estrutura por feature, i18n, tipos gerados, tipografia e motion |
| [Arquitetura](docs/pt-BR/ARCHITECTURE.md) | Diagrama do sistema, fluxo de saque, formato de erro e pooling serverless |
| [Decisões](docs/pt-BR/DECISIONS.md) | ADRs sobre centavos inteiros, lock de linha, idempotência e partida dobrada |
| [Princípios de engenharia](docs/pt-BR/ENGINEERING-PRINCIPLES.md) | SSOT, DRY, KISS, YAGNI, SOLID em arquivos reais e plano de escala |
| [Guia de Deploy](docs/DEPLOY.md) | Produção no Neon, Vercel e proxy `lab.esdras.tech` (em inglês) |
| [Roadmap](docs/ROADMAP.md) | Marcos concluídos e próximas evoluções (em inglês) |

## 📄 Licença e segurança

- **Licença:** [MIT](LICENSE) · Desenvolvido por [Guilherme Esdras](https://developer.esdras.tech)
- **Segurança:** Reporte vulnerabilidades exclusivamente de forma privada via [GitHub Security Advisories](SECURITY.md).

---

<p align="center">
  <a href="apps/api/README.md">Próximo: README da API →</a> ·
  <a href="docs/pt-BR/ARCHITECTURE.md">Arquitetura</a> ·
  <a href="#top">↑ Voltar ao topo</a>
</p>
