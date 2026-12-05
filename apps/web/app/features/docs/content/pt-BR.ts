import type { DocsContent } from './types'

export const docsPtBR: DocsContent = {
  title: 'Como o Ledgerly é construído',
  lead: 'Uma carteira pequena com os hábitos de uma base de código grande: regras de negócio que não sabem nada de web nem de banco, uma única fonte de verdade para cada número e código de erro, e testes que provam que dinheiro nunca aparece nem some.',
  tocLabel: 'Nesta página',
  repoLabel: 'Versão completa com código e diagramas no GitHub',
  toc: {
    architecture: 'Arquitetura',
    flow: 'Um depósito, passo a passo',
    principles: 'Princípios',
    solid: 'SOLID',
    stack: 'Stack',
    scale: 'Escalando para milhões',
  },

  architecture: {
    title: 'Clean Architecture, em quatro anéis',
    lead: 'A API é dividida pela chance de cada parte mudar. Regras de negócio mudam menos, então ficam no centro e não dependem de nada; frameworks e bancos mudam mais, então ficam por fora e se encaixam.',
    layers: [
      {
        name: 'Domínio',
        path: 'apps/api/app/domain/',
        role: 'Money em centavos inteiros, Account com depósito e saque, transferências, erros de negócio. Python puro: sem FastAPI, sem SQLAlchemy.',
      },
      {
        name: 'Aplicação',
        path: 'apps/api/app/application/',
        role: 'Casos de uso (OpenAccount, Deposit, Withdraw, Transfer, ListStatement), as portas de que precisam (interfaces de repositório e unidade de trabalho) e a idempotência.',
      },
      {
        name: 'Infraestrutura',
        path: 'apps/api/app/infrastructure/',
        role: 'PostgreSQL via SQLAlchemy: tabelas, bloqueio de linha, mappers entre linhas e objetos de domínio, unidade de trabalho com commit e rollback explícitos.',
      },
      {
        name: 'Interfaces',
        path: 'apps/api/app/interfaces/http/',
        role: 'Rotas FastAPI, schemas Pydantic, o único mapa de código de erro para status HTTP. Finas: interpretam, chamam um caso de uso, respondem.',
      },
    ],
    rule: 'A regra de dependência: as setas só apontam para dentro. O domínio não importa nada dos anéis externos, então é testado em microssegundos e pode ser reusado por uma CLI ou um worker de fila sem mudanças.',
  },

  flow: {
    title: 'Um depósito, passo a passo',
    lead: 'O que acontece entre o clique e o novo saldo na tela.',
    steps: [
      {
        title: 'O formulário guarda uma chave por operação',
        text: 'Cada formulário de depósito tem uma Idempotency-Key. Uma tentativa que falha mantém a chave, então repetir depois de um timeout nunca executa duas vezes.',
        path: 'apps/web/app/features/accounts/components/ActionPanel.vue',
      },
      {
        title: 'Um cliente tipado envia',
        text: 'O cliente sobre fetch monta a requisição com tipos gerados do schema da API e a registra no log de requisições.',
        path: 'apps/web/app/shared/api/client.ts',
      },
      {
        title: 'A rota só traduz',
        text: 'O FastAPI valida o corpo contra os limites do domínio e entrega um comando ao caso de uso Deposit.',
        path: 'apps/api/app/interfaces/http/routers/accounts.py',
      },
      {
        title: 'A linha é bloqueada',
        text: 'SELECT … FOR UPDATE segura a linha da conta até o commit; uma requisição simultânea espera e depois vê o saldo novo.',
        path: 'apps/api/app/infrastructure/repositories.py',
      },
      {
        title: 'O domínio aplica a regra',
        text: 'Account.deposit soma Money e devolve a linha do extrato com o saldo depois dela.',
        path: 'apps/api/app/domain/account.py',
      },
      {
        title: 'Uma transação salva tudo',
        text: 'A movimentação, a linha do extrato e o registro de idempotência entram juntos no commit, ou nada entra.',
        path: 'apps/api/app/application/idempotency.py',
      },
    ],
  },

  principles: {
    title: 'Princípios, em palavras simples',
    lead: 'Nomes que soam acadêmicos para hábitos que economizam tempo de verdade. Cada um aponta o arquivo onde você pode vê-lo.',
    items: [
      {
        name: 'SSOT · Fonte única de verdade',
        plain: 'Cada fato mora em exatamente um lugar; todo o resto lê de lá. Quando o limite por operação muda, uma constante muda e o banco, o schema da API e o navegador acompanham.',
        where: [
          { path: 'apps/api/app/domain/money.py', note: 'MAX_OPERATION_CENTS, o limite' },
          { path: 'apps/web/app/types/api-contract.ts', note: 'o mesmo limite, gerado para o navegador' },
          { path: 'apps/web/app/types/api.ts', note: 'todos os tipos da API, gerados do OpenAPI' },
        ],
      },
      {
        name: 'DRY · Não se repita',
        plain: 'Não é “nenhuma linha parecida”, e sim “nenhum segundo lugar para atualizar numa mudança”. Códigos de erro viram status HTTP uma vez; a idempotência envolve toda escrita uma vez.',
        where: [
          { path: 'apps/api/app/interfaces/http/errors.py', note: 'o único mapa erro → status' },
          { path: 'apps/api/app/interfaces/http/deps.py', note: 'IdempotentWrite, compartilhado por todas as escritas' },
        ],
      },
      {
        name: 'KISS · Mantenha simples',
        plain: 'A coisa mais simples que ainda é correta. Um Postgres, bloqueio de linha em vez de serviço de lock distribuído, paginação por chave em vez de motor de busca.',
        where: [
          { path: 'apps/api/app/application/use_cases/statement.py', note: 'paginação com uma linha a mais' },
        ],
      },
      {
        name: 'YAGNI · Você não vai precisar disso (ainda)',
        plain: 'Construa para o requisito de hoje e deixe uma porta clara para o de amanhã. Sem fila, cache ou barramento de eventos até um número pedir; a seção de escala mostra a porta de cada um.',
        where: [{ path: 'docs/ROADMAP.md', note: 'o que fica para depois, de propósito' }],
      },
      {
        name: 'Clean Code',
        plain: 'Nomes dizem o quê, comentários dizem por quê. Funções pequenas, nada de números mágicos, erros com códigos estáveis em vez de textos para interpretar.',
        where: [
          { path: 'apps/api/app/domain/errors.py', note: 'ErrorCode, um enum em que o cliente pode confiar' },
          { path: 'apps/web/app/composables/useTilt.ts', note: 'um comentário que explica uma decisão' },
        ],
      },
      {
        name: 'Clean Architecture',
        plain: 'Regras de negócio no centro, detalhes nas bordas, dependências apontando para dentro. Trocar FastAPI ou SQLAlchemy mexeria num anel, nunca no domínio.',
        where: [
          { path: 'apps/api/app/application/ports.py', note: 'as interfaces que o núcleo define' },
          { path: 'apps/api/tests/unit/fakes.py', note: 'a prova: casos de uso rodam sobre dicionários' },
        ],
      },
    ],
  },

  solid: {
    title: 'SOLID, letra por letra',
    lead: 'Cinco regras para código fácil de mudar. Veja onde cada uma aparece neste repositório.',
    items: [
      {
        letter: 'S',
        name: 'Responsabilidade única',
        plain: 'Um motivo para mudar por módulo. O cliente HTTP só fala com a API; o log de requisições só lembra requisições.',
        where: { path: 'apps/web/app/shared/api/client.ts', note: 'sem Vue, sem estado, só requisições' },
      },
      {
        letter: 'O',
        name: 'Aberto/fechado',
        plain: 'Acrescente comportamento sem editar o que funciona. Um código de erro novo é uma linha no enum e no mapa; nenhum handler muda.',
        where: { path: 'apps/api/app/interfaces/http/errors.py', note: 'HTTP_STATUS' },
      },
      {
        letter: 'L',
        name: 'Substituição de Liskov',
        plain: 'Qualquer implementação de uma porta substitui outra. Os fakes em memória e os repositórios SQLAlchemy passam nos mesmos testes de caso de uso.',
        where: { path: 'apps/api/tests/unit/fakes.py', note: 'FakeUnitOfWork' },
      },
      {
        letter: 'I',
        name: 'Segregação de interfaces',
        plain: 'Interfaces pequenas. Contas, transações e idempotência são três portas, não um objeto “banco de dados” gigante.',
        where: { path: 'apps/api/app/application/ports.py', note: 'AccountRepository, TransactionRepository, IdempotencyStore' },
      },
      {
        letter: 'D',
        name: 'Inversão de dependência',
        plain: 'Regras de alto nível dependem de abstrações que elas mesmas definem; o adaptador de banco as implementa.',
        where: { path: 'apps/api/app/infrastructure/unit_of_work.py', note: 'SqlAlchemyUnitOfWork implementa UnitOfWork' },
      },
    ],
  },

  stack: {
    title: 'A stack, e por que cada peça está aqui',
    lead: 'Nenhuma ferramenta foi escolhida para enfeitar uma parede de logos. Cada uma resolve um problema que o código tem de fato.',
    labels: {
      why: 'Por quê',
      where: 'Onde',
      solves: 'Problema real que resolve',
      usedBy: 'A mesma técnica no mercado',
      scale: 'Com milhões de usuários',
    },
    items: [
      {
        name: 'PostgreSQL',
        why: 'Transações, bloqueio de linha e constraints CHECK são o que mantém o dinheiro certo.',
        where: 'apps/api/app/infrastructure/orm.py',
        snippet: 'CheckConstraint("balance_cents >= 0", name="balance_not_negative")',
        solves: 'Dois saques no mesmo instante não passam os dois pela checagem de saldo.',
        usedBy: 'Notion e Instagram escreveram publicamente sobre rodar PostgreSQL em escala.',
        scale: 'Réplicas de leitura para extratos, particionar a tabela de transações por mês, sharding por id da conta.',
      },
      {
        name: 'Chaves de idempotência',
        why: 'Redes dão timeout; clientes repetem. Sem chave, uma repetição pode cobrar duas vezes.',
        where: 'apps/api/app/application/idempotency.py',
        snippet: 'if key is not None and (stored := uow.idempotency.get(key)) is not None:\n    return _replay(stored, fingerprint)',
        solves: 'Um depósito repetido devolve a primeira resposta em vez de depositar de novo.',
        usedBy: 'Stripe e Adyen documentam o cabeçalho Idempotency-Key nas suas APIs de pagamento.',
        scale: 'Expirar chaves antigas com um job agendado; manter a tabela de chaves no mesmo shard da conta.',
      },
      {
        name: 'FastAPI + Pydantic',
        why: 'Validação tipada das requisições e um schema OpenAPI gerado a partir do próprio código.',
        where: 'apps/api/app/interfaces/http/schemas.py',
        snippet: 'AmountCents = Annotated[StrictInt, Field(gt=0, le=MAX_OPERATION_CENTS)]',
        solves: '10.5 ou "10" nunca chegam às regras de negócio; o navegador ganha tipos de graça.',
        usedBy: 'A documentação do FastAPI cita uso em produção na Microsoft, na Uber e na Netflix.',
        scale: 'Processos sem estado escalam horizontalmente atrás de um balanceador; a Vercel já roda um por requisição.',
      },
      {
        name: 'SQLAlchemy 2 + Alembic',
        why: 'Controle explícito do SQL (FOR UPDATE, RETURNING) com migrações revisadas e versionadas.',
        where: 'apps/api/app/infrastructure/repositories.py',
        snippet: 'select(AccountRow).where(AccountRow.id == account_id).with_for_update()',
        solves: 'O schema evolui com histórico revisável; os testes o constroem a partir das migrações reais.',
        usedBy: 'O site do SQLAlchemy lista organizações como Yelp, Reddit e Dropbox.',
        scale: 'Migrações sem downtime em etapas expand/contract; um engine por shard ou réplica.',
      },
      {
        name: 'Neon + PgBouncer',
        why: 'Funções serverless abrem muitas conexões curtas; um pooler absorve isso.',
        where: 'apps/api/app/infrastructure/db/engine.py',
        snippet: 'create_engine(url, poolclass=NullPool, connect_args={"prepare_threshold": None})',
        solves: 'Funções frias não esgotam as conexões do Postgres.',
        usedBy: 'A connection string pooled da Neon usa PgBouncer em modo transaction.',
        scale: 'Mais compute, autoscaling e réplicas de leitura, cada uma atrás do seu endpoint pooled.',
      },
      {
        name: 'Nuxt 4 + Vue + TypeScript',
        why: 'Primeira pintura renderizada no servidor no idioma certo, depois um app reativo.',
        where: 'apps/web/app/features/',
        snippet: 'export type Account = components["schemas"]["AccountOut"]',
        solves: 'Mudanças na API quebram o build, não o usuário: os tipos vêm do schema OpenAPI.',
        usedBy: 'O GitLab constrói o front-end com Vue; a Stripe publica um spec OpenAPI para os SDKs.',
        scale: 'Assets estáticos em CDN, dados buscados por usuário; dividir features em rotas lazy conforme crescem.',
      },
      {
        name: 'Paginação por chave (keyset)',
        why: 'OFFSET fica mais lento a cada página e desloca linhas quando chegam novas.',
        where: 'apps/api/app/application/use_cases/statement.py',
        snippet: 'rows = list_page(account_id, limit=limit + 1, before=before)',
        solves: 'A página 1000 custa o mesmo que a página 1, e nenhuma transação aparece duas vezes.',
        usedBy: 'Stripe (starting_after) e Slack (cursor) paginam suas APIs com cursores.',
        scale: 'O índice (account_id, id) mantém a consulta como varredura de faixa do índice em qualquer tamanho.',
      },
      {
        name: 'Vercel + GitHub Actions + Docker',
        why: 'Todo push passa por lint, checagem de tipos e testes contra um Postgres real; deploys são explícitos.',
        where: '.github/workflows/',
        snippet: 'uv run pytest   # contra postgres:17 como serviço do CI',
        solves: 'Uma migração quebrada ou um openapi.json desatualizado falha no CI antes da produção.',
        usedBy: 'Testar contra o mesmo motor de banco da produção é prática comum em CI de fintechs.',
        scale: 'Ambientes de preview por pull request com um branch da Neon por preview.',
      },
    ],
  },

  scale: {
    title: 'De uma demo a milhões de contas',
    lead: 'O que mudaria, na ordem em que os números pediriam. Nada disso está construído ainda, de propósito (YAGNI), mas cada passo tem onde se encaixar.',
    items: [
      {
        name: 'Outbox transacional',
        text: 'Gravar uma linha de “evento” na mesma transação da movimentação; um worker a publica numa fila. Notificações e analytics nunca perdem nem duplicam uma movimentação.',
      },
      {
        name: 'Filas para trabalho lento',
        text: 'E-mails, webhooks e relatórios saem do caminho da requisição. O caso de uso continua igual; só muda quem o chama.',
      },
      {
        name: 'Réplicas de leitura',
        text: 'Extratos e saldos para exibição leem de réplicas; escritas e bloqueios ficam no primário.',
      },
      {
        name: 'Particionamento e sharding',
        text: 'Particionar transações por mês; sharding por id da conta quando um primário não bastar. Transferências entre shards passam a pedir uma saga ou um serviço de ledger.',
      },
      {
        name: 'Ledger de partidas dobradas',
        text: 'Cada movimentação vira lançamentos de débito e crédito balanceados, o modelo dos bancos. As linhas do extrato já são só de inserção, o primeiro passo.',
      },
    ],
    note: 'O Ledgerly é um projeto de portfólio com dinheiro de demonstração. As técnicas são reais; os números de escala não são medidos aqui.',
  },
}
