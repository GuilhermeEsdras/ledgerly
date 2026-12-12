<a id="top"></a>

# Princípios de engenharia

[← Decisões](DECISIONS.md) · [English](../en/ENGINEERING-PRINCIPLES.md) · **Português (Brasil)** · [Español](../es/ENGINEERING-PRINCIPLES.md) · [Deploy →](../DEPLOY.md)

Nomes que soam acadêmicos para hábitos que economizam tempo de verdade. Cada princípio abaixo
aponta para o arquivo onde dá para vê-lo funcionando. Uma versão mais curta e ilustrada está no
app em [lab.esdras.tech/ledgerly/docs](https://lab.esdras.tech/ledgerly/docs).

## Princípios

### SSOT · Fonte única da verdade

Cada fato mora num lugar só; todo o resto lê dali.

```mermaid
flowchart LR
  M["domain/money.py<br/>MAX_OPERATION_CENTS"] --> S["schemas.py<br/>Field(le=MAX_OPERATION_CENTS)"]
  S --> O[openapi.json]
  O --> C["web: API_LIMITS.amountMaxCents"]
  M --> DB["orm.py<br/>tamanhos de coluna"]
```

- `apps/api/app/domain/money.py`, `account.py`, `transaction.py`: os limites
  (`MAX_OPERATION_CENTS`, `OWNER_NAME_MAX_LENGTH`, `DESCRIPTION_MAX_LENGTH`).
- `apps/web/app/types/api-contract.ts`: os mesmos limites e os códigos de erro, gerados.
- **Problema real:** na 0.1 o navegador tinha `maxlength="60"` e a API `max_length=60` em arquivos
  diferentes. Mudar um deixaria o formulário aceitar nomes que a API recusa.

### DRY · Não se repita

Não é "nenhuma linha parecida", e sim "nenhum par de lugares para atualizar numa mudança".

- `apps/api/app/interfaces/http/errors.py`: o único mapa de código de erro para status HTTP, usado
  pelo handler de exceções e pelas `responses` do OpenAPI de cada rota.
- `apps/api/app/interfaces/http/deps.py`: `IdempotentWrite`, uma dependência compartilhada por toda
  rota de escrita, que tira o endpoint e o status da própria rota.

```python
# routers/accounts.py: a rota só traduz; IdempotentWrite cuida do resto.
def deposit(account_id: uuid.UUID, body: MovementCreate, write: IdempotentDep) -> JSONResponse:
    command = MovementCommand(account_id, body.amount_cents, body.description)
    return write(body, lambda: TransactionOut.from_domain(Deposit(write.uow)(command)))
```

### KISS · Mantenha simples

O mais simples que ainda está correto: um PostgreSQL, locks de linha em vez de um serviço de lock
distribuído, paginação por cursor em vez de motor de busca, um cliente fetch pequeno em vez de uma
biblioteca de dados. Veja `apps/api/app/application/use_cases/statement.py` (uma linha a mais diz
se existe próxima página).

### YAGNI · Você não vai precisar disso

Construa para o requisito de hoje e deixe uma porta clara para o de amanhã. Não há fila, cache nem
barramento de eventos, porque nenhum número pede isso ainda. A [seção de escala](#da-demo-a-milhões)
lista a porta de cada um, e o [ROADMAP.md](../ROADMAP.md) lista o que ficou de fora de propósito.

### Clean Code

Nomes dizem o quê, comentários dizem por quê. Funções pequenas, sem números mágicos, códigos de
erro estáveis em vez de textos para interpretar.

- `apps/api/app/domain/errors.py`: `ErrorCode`, um enum em que o cliente pode confiar.
- `apps/web/app/composables/useTilt.ts`: os comentários explicam decisões (por que rAF, por que
  desligar em toque), não o que a próxima linha faz.

### Clean Architecture

Regras de negócio no meio, detalhes nas bordas, dependências apontando para dentro. Trocar FastAPI
ou SQLAlchemy mexeria num anel, nunca no domínio. Veja [Arquitetura](ARCHITECTURE.md).

```mermaid
flowchart LR
  H[interfaces/http] --> A[application]
  F[infrastructure] --> A
  A --> D[domain]
  F -. implementa as portas de .-> A
```

## SOLID, letra por letra

| Letra | Regra | Onde |
|---|---|---|
| **S** · Responsabilidade única | Um motivo para mudar por módulo. O cliente HTTP só fala com a API; o log de requisições só lembra requisições. | `apps/web/app/shared/api/client.ts`, `apps/web/app/composables/useRequestLog.ts` |
| **O** · Aberto/fechado | Acrescentar comportamento sem editar o que funciona. Um erro novo é um membro do enum e uma linha no mapa de status; nenhum handler muda. | `apps/api/app/interfaces/http/errors.py` |
| **L** · Substituição de Liskov | Qualquer implementação de uma porta substitui outra. Fakes em memória e repositórios SQLAlchemy passam nos mesmos testes de caso de uso. | `apps/api/tests/unit/fakes.py` |
| **I** · Segregação de interfaces | Interfaces pequenas: contas, transações e idempotência são três portas, não um objeto "banco de dados". | `apps/api/app/application/ports.py` |
| **D** · Inversão de dependência | Regras de alto nível dependem de abstrações que elas mesmas definem; o adaptador do banco as implementa. | `apps/api/app/infrastructure/unit_of_work.py` |

```python
# application/ports.py: o núcleo define a interface...
class UnitOfWork(Protocol):
    accounts: AccountRepository
    transactions: TransactionRepository
    idempotency: IdempotencyStore
    def commit(self) -> None: ...
    def rollback(self) -> None: ...

# infrastructure/unit_of_work.py: ...o anel externo a implementa.
class SqlAlchemyUnitOfWork:
    def __init__(self, session: Session) -> None:
        self.accounts = SqlAlchemyAccountRepository(session)
        ...
```

## A stack, e por que cada peça está aqui

Nenhuma ferramenta foi escolhida para encher uma parede de logos. Cada uma resolve um problema que
o código tem de fato.

### PostgreSQL

- **Por quê:** transações, locks de linha e constraints `CHECK` são o que mantém o dinheiro certo.
- **Onde:** `apps/api/app/infrastructure/orm.py`, `repositories.py`.
- **Trecho:** `CheckConstraint("balance_cents >= 0", name="balance_not_negative")`
- **Problema real:** dois saques no mesmo instante não passam os dois pela checagem de saldo.
- **A mesma técnica por aí:** Notion e Instagram já escreveram publicamente sobre rodar PostgreSQL
  em escala.
- **Com milhões de usuários:** réplicas de leitura para extratos, tabela de transações particionada
  por mês, sharding por id de conta.

### Chaves de idempotência

- **Por quê:** a rede dá timeout; o cliente tenta de novo. Sem chave, a nova tentativa pode cobrar
  duas vezes.
- **Onde:** `apps/api/app/application/idempotency.py`.
- **Trecho:**

  ```python
  if key is not None and (stored := uow.idempotency.get(key)) is not None:
      return _replay(stored, fingerprint)
  ```

- **Problema real:** um depósito repetido devolve a primeira resposta em vez de depositar de novo.
- **A mesma técnica por aí:** Stripe e Adyen documentam o cabeçalho `Idempotency-Key` nas APIs de
  pagamento.
- **Com milhões de usuários:** expirar chaves antigas com um job agendado; manter a tabela de chaves
  no mesmo shard da conta.

### FastAPI + Pydantic

- **Por quê:** validação tipada das requisições e um schema OpenAPI gerado do próprio código.
- **Onde:** `apps/api/app/interfaces/http/schemas.py`.
- **Trecho:** `AmountCents = Annotated[StrictInt, Field(gt=0, le=MAX_OPERATION_CENTS)]`
- **Problema real:** `10.5` ou `"10"` nunca chegam às regras de negócio; o navegador ganha os tipos
  de graça.
- **A mesma técnica por aí:** a documentação do FastAPI cita uso em produção na Microsoft, Uber e
  Netflix.
- **Com milhões de usuários:** processos sem estado escalam na horizontal atrás de um load
  balancer; a Vercel já roda um por requisição.

### SQLAlchemy 2 + Alembic

- **Por quê:** controle explícito do SQL (`FOR UPDATE`, `RETURNING`) com migrações versionadas e
  revisadas.
- **Onde:** `apps/api/app/infrastructure/repositories.py`, `apps/api/alembic/`.
- **Trecho:** `select(AccountRow).where(AccountRow.id == account_id).with_for_update()`
- **Problema real:** o schema evolui com um histórico revisável; os testes o constroem a partir das
  migrações reais, e `alembic check` prova que modelos e migrações concordam.
- **A mesma técnica por aí:** o site do SQLAlchemy lista organizações como Yelp, Reddit e Dropbox.
- **Com milhões de usuários:** migrações sem downtime em passos expand/contract; um engine por
  shard ou réplica.

### Neon + PgBouncer

- **Por quê:** funções serverless abrem muitas conexões curtas; um pooler as absorve.
- **Onde:** `apps/api/app/infrastructure/db/engine.py`.
- **Trecho:** `create_engine(url, poolclass=NullPool, connect_args={"prepare_threshold": None})`
- **Problema real:** funções frias não esgotam os slots de conexão do PostgreSQL.
- **A mesma técnica por aí:** a connection string com pooling do Neon roda PgBouncer em modo de
  transação.
- **Com milhões de usuários:** compute maior, autoscaling e réplicas de leitura, cada uma atrás do
  próprio endpoint com pooling.

### Nuxt 4 + Vue + TypeScript

- **Por quê:** primeira pintura renderizada no servidor no idioma certo, depois um app reativo.
- **Onde:** `apps/web/app/features/`, `apps/web/app/shared/api/`.
- **Trecho:** `export type Account = components['schemas']['AccountOut']`
- **Problema real:** mudanças na API quebram o build, não o usuário, porque os tipos vêm do schema
  OpenAPI.
- **A mesma técnica por aí:** o GitLab faz o front end com Vue; a Stripe publica uma spec OpenAPI
  para seus SDKs.
- **Com milhões de usuários:** assets estáticos numa CDN, dados buscados por usuário; features
  separadas em rotas lazy conforme crescem.

### Paginação por cursor (keyset)

- **Por quê:** `OFFSET` fica mais lento a cada página e desloca linhas quando chegam novas.
- **Onde:** `apps/api/app/application/use_cases/statement.py`.
- **Trecho:** `rows = list_page(account_id, limit=limit + 1, before=before)`
- **Problema real:** a página 1000 custa o mesmo que a página 1, e nenhuma transação aparece duas
  vezes.
- **A mesma técnica por aí:** Stripe (`starting_after`) e Slack (`cursor`) paginam suas APIs com
  cursores.
- **Com milhões de usuários:** o índice `(account_id, id)` mantém tudo num index range scan em
  qualquer tamanho.

### Vercel + GitHub Actions + Docker

- **Por quê:** todo push passa por lint, checagem de tipos e testes contra um PostgreSQL real.
- **Onde:** `.github/workflows/`, `docker-compose.yml`.
- **Trecho:** `uv run pytest   # contra postgres:17 como serviço do CI`
- **Problema real:** uma migração quebrada ou um OpenAPI desatualizado falham no CI antes de
  produção.
- **A mesma técnica por aí:** testar contra o banco de verdade é prática comum em times de
  pagamento.
- **Com milhões de usuários:** um ambiente de preview por pull request, cada um com uma branch do
  Neon.

## Da demo a milhões

O que mudaria, na ordem em que os números pediriam. Nada disso foi construído ainda, de propósito
(YAGNI), mas cada passo tem onde encaixar.

```mermaid
flowchart LR
  API[FastAPI] -->|uma transação| PG[(Primário)]
  PG -->|linhas do outbox| WK[Worker do outbox]
  WK --> Q[[Fila]]
  Q --> N[Notificações]
  Q --> AN[Analytics]
  PG -.replicação.-> R1[(Réplica de leitura)]
  API -->|extratos| R1
```

1. **Outbox transacional.** Gravar uma linha de "evento" na mesma transação do movimento; um worker
   a publica numa fila. Notificações e analytics nunca perdem nem duplicam um movimento. A unit of
   work já oferece a transação única de que o outbox precisa.
2. **Filas para trabalho lento.** E-mails, webhooks e relatórios saem do caminho da requisição. O
   caso de uso continua igual; só muda quem o chama.
3. **Réplicas de leitura.** Extratos e saldos para exibição leem de réplicas; escritas e locks
   ficam no primário. As portas de repositório tornam isso um segundo adaptador, não uma reescrita.
4. **Particionamento e sharding.** Particionar transações por mês; fazer sharding por id de conta
   quando um primário não bastar. Transferências entre shards passam a exigir uma saga ou um
   serviço de ledger.
5. **Ledger de partidas dobradas.** Cada movimento vira lançamentos de débito e crédito
   balanceados, o modelo que os bancos usam. As linhas de extrato de hoje já são só de inserção, o
   primeiro passo.

> O Ledgerly é um projeto de portfólio com dinheiro de demonstração. As técnicas são reais; os
> números de escala não foram medidos aqui.

---

<p align="center">
  <a href="DECISIONS.md">← Anterior: Decisões</a> ·
  <a href="../DEPLOY.md">Próximo: Deploy →</a> ·
  <a href="#top">↑ Voltar ao topo</a>
</p>
