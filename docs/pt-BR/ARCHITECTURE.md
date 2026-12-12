<a id="top"></a>

# Arquitetura

[← README](../../README.pt-BR.md) · [English](../en/ARCHITECTURE.md) · **Português (Brasil)** · [Español](../es/ARCHITECTURE.md) · [Decisões →](DECISIONS.md)

O mesmo conteúdo, mais curto e ilustrado, está no app em
[lab.esdras.tech/ledgerly/docs](https://lab.esdras.tech/ledgerly/docs).

## Visão geral

```mermaid
flowchart LR
  B[Navegador] -->|/ledgerly/*| L[lab.esdras.tech<br/>proxy Next.js]
  L -->|/ledgerly/api/*| A[FastAPI<br/>Vercel Function · gru1]
  L -->|/ledgerly/*| W[Nuxt 4<br/>Vercel · gru1]
  A -->|SQLAlchemy + psycopg| D[(PostgreSQL<br/>Neon · São Paulo)]
```

- O navegador só conversa com `lab.esdras.tech`. Front end e API dividem a mesma origem, então
  não há configuração de CORS em produção.
- A API serve suas rotas sob `/ledgerly/api` em todo lugar (local, pelo proxy e em produção):
  nenhuma URL precisa ser reescrita e o Swagger UI sempre encontra o schema.
- Os dados da carteira são buscados só no navegador. A renderização no servidor entrega a casca
  da página, então o projeto web não precisa de endereço próprio para a API.

## API: Clean Architecture em quatro anéis

```mermaid
flowchart TB
  subgraph I[interfaces/http · FastAPI]
    subgraph F[infrastructure · SQLAlchemy, PostgreSQL]
      subgraph A[application · casos de uso, portas, idempotência]
        D[domain · Money, Account, Transaction, erros]
      end
    end
  end
```

As setas só apontam para dentro: cada anel importa dos anéis internos, nunca dos externos.

```text
apps/api/app/
├─ domain/                 Python puro, sem framework
│  ├─ money.py             Money (centavos inteiros, imutável), MAX_OPERATION_CENTS
│  ├─ account.py           Account.open / deposit / withdraw, transfer(), OWNER_NAME_MAX_LENGTH
│  ├─ transaction.py       Transaction, TransactionType, DESCRIPTION_MAX_LENGTH
│  └─ errors.py            ErrorCode (a lista completa) e subclasses de DomainError
├─ application/
│  ├─ ports.py             Protocols: AccountRepository, TransactionRepository,
│  │                       IdempotencyStore, UnitOfWork
│  ├─ idempotency.py       run_idempotent(): a fronteira de transação de toda escrita
│  └─ use_cases/           OpenAccount, GetAccount(s), Deposit, Withdraw, Transfer, ListStatement
├─ infrastructure/
│  ├─ db/                  engine (NullPool), fábrica de sessões, base declarativa
│  ├─ orm.py               tabelas; tamanhos de coluna vêm das constantes do domínio
│  ├─ mappers.py           linha ⇄ objeto de domínio
│  ├─ repositories.py      SQL, locks de linha, paginação por cursor
│  └─ unit_of_work.py      uma sessão, commit e rollback explícitos
├─ interfaces/http/
│  ├─ app.py               build_api(settings, session_factory), create_app(settings)
│  ├─ deps.py              sessão, unit of work, dependência IdempotentWrite
│  ├─ errors.py            HTTP_STATUS: o único mapa de ErrorCode para status
│  ├─ schemas.py           corpos Pydantic, limites vindos do domínio
│  └─ routers/             accounts, transfers, health, maintenance
├─ settings.py             Settings (pydantic-settings), lido uma vez
└─ main.py                 o único módulo que lê o ambiente
```

| Anel | Conhece | Testado por |
|---|---|---|
| Domain | nada | `tests/unit/test_domain.py`, em microssegundos |
| Application | domínio e suas próprias portas | `tests/unit/test_use_cases.py` com fakes em memória |
| Infrastructure | portas da aplicação, SQLAlchemy | `tests/integration/` contra um PostgreSQL real |
| Interfaces | tudo, por dependências | `tests/integration/` via HTTP |

### Por que cada peça está onde está

- **Erros de domínio carregam um código, não um status HTTP.** `InsufficientFunds` não sabe que
  vira `409`; `interfaces/http/errors.py` decide isso numa tabela. Um worker de fila poderia
  reaproveitar os mesmos casos de uso e mapear os mesmos códigos para retry ou dead letter.
- **Portas são `typing.Protocol`.** Os casos de uso dependem do formato de um repositório, não de
  uma classe. Os fakes de `tests/unit/fakes.py` satisfazem os mesmos protocolos sem herdar nada.
- **A unit of work é dona da transação.** Repositórios nunca fazem commit. `run_idempotent` decide
  quando uma escrita é definitiva: a operação, a linha do extrato e o registro de idempotência são
  salvos juntos ou nada é salvo.
- **As configurações são injetadas.** `create_app(settings)` as recebe; só `main.py` lê o ambiente.
  Os testes montam o app com a URL do banco de teste sem mexer em estado global.

## Um saque, passo a passo

```mermaid
sequenceDiagram
  participant W as Web (ActionPanel)
  participant R as Rota + IdempotentWrite
  participant I as run_idempotent
  participant U as Caso de uso Withdraw
  participant DB as PostgreSQL
  W->>R: POST /accounts/{id}/withdrawals<br/>Idempotency-Key: k1, amount_cents 4250
  R->>I: payload, operação
  I->>DB: SELECT resposta guardada de k1
  alt chave já guardada
    DB-->>I: corpo guardado
    I-->>W: mesma resposta, Idempotent-Replayed: true
  else chave nova
    I->>U: executa
    U->>DB: SELECT ... FOR UPDATE (linha da conta)
    U->>U: Account.withdraw(Money) confere o saldo
    U->>DB: UPDATE saldo, INSERT transação
    I->>DB: INSERT chave + resposta
    I->>DB: COMMIT
    I-->>W: 201 transação
  end
```

1. O formulário transforma "42,50" em `4250` centavos e envia com a `Idempotency-Key` do formulário.
2. O Pydantic recusa floats, booleanos e valores fora do limite antes de qualquer caso de uso.
3. Uma chave já guardada devolve a resposta guardada e nada mais roda.
4. Senão, o caso de uso trava a linha da conta, o domínio confere o saldo e o repositório grava o
   novo saldo e a linha do extrato com `balance_after_cents`.
5. A chave e a resposta entram na mesma transação, que então faz commit. Uma recusa
   (`409 insufficient_funds`) desfaz tudo e não guarda nada, então a mesma chave pode ser
   reenviada depois de um depósito.

## Um só formato de erro

Todo erro, inclusive de validação, tem o mesmo corpo:

```json
{ "error": { "code": "insufficient_funds", "message": "Insufficient funds for this operation." } }
```

Erros de validação acrescentam `fields: [{ "field": "body.amount_cents", "message": "..." }]`. Os
códigos são um `StrEnum` exposto no schema OpenAPI, então o front end os recebe como uma união
TypeScript e as traduções são conferidas contra ela (`satisfies Record<ApiErrorCode, string>`).

## Front end: por feature

```text
apps/web/app/
├─ shared/api/          client.ts (fetch puro, sem framework), errors.ts, types.ts
├─ features/
│  ├─ accounts/         contas salvas, saldos numa requisição, abrir conta, detalhe da conta,
│  │                    AccountCard (tilt 3D), ActionPanel, BalanceCard, StatementList
│  ├─ demo/             contas de exemplo, demos de replay e corrida, painel "Por dentro"
│  └─ docs/             conteúdo da página /docs nos três idiomas
├─ composables/         useLedgerlyApi (ligação), useRequestLog, useI18n, useTilt, toasts
├─ components/          peças do app todo: cabeçalho, marquee, fundo de buraco negro, marca
├─ locales/             en.ts, pt-BR.ts, es.ts (mesmas chaves, conferidas pelo TypeScript)
├─ utils/               dinheiro, i18n, agrupamento do extrato, sparkline (puros, testados)
└─ types/               api.ts e api-contract.ts, gerados do openapi.json
```

- Páginas compõem features; features cuidam do próprio estado; `shared/api` não conhece Vue, então
  o cliente é testado com um `fetch` falso.
- A home lê todos os saldos salvos com um único `GET /accounts?ids=…` (até 50), em vez de uma
  requisição por cartão.
- As contas salvas ficam no `localStorage` em `ledgerly_accounts`; a chave antiga `wallet_accounts`
  é migrada uma vez.

## Contrato da API

```mermaid
flowchart LR
  P[Schemas Pydantic<br/>+ constantes do domínio] -->|make openapi| O[openapi.json]
  O -->|openapi-typescript| T[app/types/api.ts]
  O -->|gen-api-contract.mjs| C[app/types/api-contract.ts<br/>limites, códigos de erro]
  T --> W[código web]
  C --> W
```

O CI regenera os dois arquivos e falha se forem diferentes dos versionados: mudar um limite ou um
código de erro no domínio aparece no front end no mesmo pull request.

## Movimento e o fundo

- Os tokens de movimento em `assets/main.css` seguem a identidade Esdras Tech: `--ease-out`
  `cubic-bezier(0.23, 1, 0.32, 1)` e 150/250/400/700 ms. Só `transform` e `opacity` animam.
- O buraco negro é uma cena WebGL do Unicorn Studio com runtime fixado (v1.4.29). Ela só carrega
  com movimento liberado, Save-Data desligado e WebGL funcionando; prazo de 10 s e perda do
  contexto WebGL voltam ao céu estático em CSS.
- Com `prefers-reduced-motion`, o marquee fica parado, os cartões não inclinam, as transições de
  página são instantâneas e a cena WebGL nunca é baixada.

## Conexões com o banco em serverless

Vercel Functions podem ser pausadas ou recicladas entre requisições, então a API não mantém pool
próprio (`NullPool`). Ela conecta pelo endpoint com pooling do Neon (PgBouncer), que faz o pooling
do lado do banco. Os prepared statements automáticos do psycopg ficam desligados porque não
combinam com o modo de transação do PgBouncer.

---

<p align="center">
  <a href="../../README.pt-BR.md">← Voltar ao README</a> ·
  <a href="DECISIONS.md">Próximo: Decisões →</a> ·
  <a href="#top">↑ Voltar ao topo</a>
</p>
