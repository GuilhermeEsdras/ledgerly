<a id="top"></a>

# Decisões

[← Arquitetura](ARCHITECTURE.md) · [English](../en/DECISIONS.md) · **Português (Brasil)** · [Español](../es/DECISIONS.md) · [Princípios →](ENGINEERING-PRINCIPLES.md)

Registros curtos das principais escolhas técnicas: o contexto, a decisão e o que se troca por ela.
Comentários no código apontam para cá pelo número (por exemplo `docs/en/DECISIONS.md #2`), então
os números nunca mudam.

## 1. Dinheiro é guardado em centavos inteiros

**Status:** feito

- **Contexto:** números de ponto flutuante não representam a maioria dos valores decimais com
  exatidão (`0.1 + 0.2 != 0.3`), e os erros de arredondamento se acumulam.
- **Decisão:** todo valor é um número inteiro de centavos, no banco, na API e no front end. O
  domínio o embrulha em `Money` (`apps/api/app/domain/money.py`), um valor imutável que recusa
  floats, booleanos e negativos. A formatação para "US$ 123,45" só acontece na exibição; o front
  end lê o que a pessoa digita com aritmética de texto, nunca `parseFloat`. Cada operação tem
  teto de US$ 1.000.000,00 (`MAX_OPERATION_CENTS`).
- **Troca:** uma moeda por conta, com casas decimais fixas. Várias moedas exigiriam uma coluna de
  moeda e precisão por moeda.

## 2. Saldos mudam com lock de linha dentro de uma transação

**Status:** feito

- **Contexto:** dois saques na mesma conta ao mesmo tempo podem ler "saldo = 100" e os dois
  passarem, deixando o saldo negativo.
- **Decisão:** saques e transferências rodam numa transação que primeiro trava a linha da conta
  (`SELECT ... FOR UPDATE`), depois deixa o domínio conferir o saldo, grava a linha do extrato e
  atualiza o saldo. Uma constraint `CHECK (balance_cents >= 0)` é a última linha de defesa.
- **Transferências:** as duas contas são travadas numa ordem fixa (por id), então duas
  transferências opostas não ficam em deadlock esperando uma pela outra.
- **Prova:** `apps/api/tests/integration/test_concurrency.py` dispara requisições simultâneas de
  threads separadas. Sem o lock, dois saques do saldo inteiro passam.
- **Troca:** escritas concorrentes na mesma conta são serializadas. É esse o objetivo; escritas em
  contas diferentes continuam em paralelo.

## 3. Escritas são idempotentes (cabeçalho `Idempotency-Key`)

**Status:** feito

- **Contexto:** clientes repetem requisições. Um timeout depois que o servidor processou um
  depósito, seguido de nova tentativa, não pode depositar duas vezes.
- **Decisão:** os endpoints de escrita aceitam o cabeçalho `Idempotency-Key`. A chave é salva numa
  tabela própria (chave primária) com o endpoint, um hash da requisição e a resposta, na mesma
  transação da operação (`apps/api/app/application/idempotency.py`). Se a chave chegar de novo, a
  API devolve a resposta guardada com `Idempotent-Replayed: true`.
- **Detalhes:**
  - Mesma chave com outro corpo ou endpoint: `422 idempotency_key_reused`.
  - Duas requisições com a mesma chave ao mesmo tempo: o segundo insert bate na chave primária,
    desfaz toda a operação e devolve a resposta da primeira.
  - Erros não são guardados. Um saque recusado por falta de saldo pode ser repetido com a mesma
    chave depois de um depósito. O front end mantém a chave até a operação dar certo ou o
    formulário mudar.
- **Troca:** o cliente precisa gerar uma chave por operação lógica (um UUID basta), e a tabela
  cresce; apagar chaves depois de um dia está no roadmap.

## 4. Uma origem para front end e API

**Status:** feito

- **Contexto:** front end e API são projetos separados na Vercel.
- **Decisão:** o lab encaminha `lab.esdras.tech/ledgerly/*` para o front end e `/ledgerly/api/*`
  para a API. A própria API serve suas rotas sob `/ledgerly/api`, então o caminho é o mesmo local,
  pelo proxy e em produção.
- **Troca:** um salto a mais nas requisições do navegador. Em troca: sem CORS, um domínio para
  vários projetos, e cada projeto continua com deploy próprio.
- **Também:** o front end pode encaminhar `/ledgerly/api/*` sozinho (uma route rule do Nitro,
  ligada por `LEDGERLY_API_ORIGIN` no build), então o endereço próprio na Vercel funciona sem o lab.

## 5. Acesso ao banco pensado para serverless

**Status:** feito

- **Contexto:** instâncias serverless vão e vêm; um pool por instância pode esgotar as conexões
  do banco.
- **Decisão:** `NullPool` no SQLAlchemy e a connection string com pooling do Neon (PgBouncer), com
  prepared statements automáticos desligados.
- **Troca:** uma conexão aberta por requisição. Aceitável nesta escala; um servidor de longa
  duração usaria um pool normal.

## 6. Monorepo sem ferramenta de monorepo

**Status:** feito

- **Contexto:** dois apps, um em Python e outro em TypeScript.
- **Decisão:** um repositório (`apps/api`, `apps/web`), um `Makefile` para as tarefas comuns e um
  workflow de CI por app, filtrado por caminho. Sem Turborepo nem workspaces.
- **Troca:** sem cache compartilhado de tarefas. Com dois apps e pipelines rápidos, uma ferramenta
  de monorepo traria mais configuração do que economia.

## 7. O id da conta é o link de acesso, por enquanto

**Status:** feito (até existir login)

- **Contexto:** uma demo pública precisa funcionar sem criar login antes.
- **Decisão:** ids de conta são UUIDs aleatórios e não há autenticação. Conhecer o id basta para
  usar a conta, como um link não listado. O navegador lembra as contas que abriu (`localStorage`,
  chave `ledgerly_accounts`).
- **Troca:** serve para dinheiro de demonstração, não para dinheiro real. Login está no roadmap;
  os casos de uso já recebem o id da conta, então autenticação vira uma checagem na camada HTTP.

## 8. Três idiomas sem biblioteca de i18n

**Status:** feito (espanhol entrou na 0.2)

- **Contexto:** a interface precisa de inglês, português do Brasil e espanhol, renderizados no
  servidor sem piscar o idioma errado.
- **Decisão:** catálogos tipados (`app/locales/en.ts`, `pt-BR.ts`, `es.ts`) e um composable
  `useI18n()` pequeno. A primeira visita abre em inglês. O servidor restaura a escolha salva
  pelo seletor. Os valores em dólar americano seguem o formato do idioma escolhido.
- **Troca:** sem regras de plural nem carregamento sob demanda. Em troca: nenhuma dependência, e o
  TypeScript quebra o build quando falta uma chave num catálogo. As mensagens de erro precisam
  cobrir todos os códigos da API (`satisfies Record<ApiErrorCode, string>`), e um teste confere os
  placeholders.

## 9. Clean Architecture na API

**Status:** feito (0.2)

- **Contexto:** a versão 0.1 tinha routers → services → repositories, com services importando
  SQLAlchemy e erros sabendo seu status HTTP. Testar uma regra exigia banco, e levar uma regra
  para uma CLI ou um worker arrastaria o FastAPI junto.
- **Decisão:** quatro anéis (`domain`, `application`, `infrastructure`, `interfaces/http`) com
  dependências apontando só para dentro. Portas são `typing.Protocol`; uma unit of work cuida de
  commit e rollback; os status HTTP ficam num único mapa. Detalhes em [Arquitetura](ARCHITECTURE.md).
- **Como foi feito:** em cinco commits, com os 75 testes verdes depois de cada um. O schema do
  banco não mudou (`alembic check` não aponta diferença), então produção não precisou de migração.
- **Troca:** mais arquivos e um passo de mapeamento entre linhas e objetos de domínio. Em troca, as
  regras rodam em microssegundos nos testes unitários com fakes, e cada anel muda sozinho.

## 10. Limites e códigos de erro vêm do schema da API

**Status:** feito (0.2)

- **Contexto:** o front end repetia `60`, `140`, o teto de valor e a lista de códigos de erro à
  mão. Uma mudança na API se desalinharia em silêncio.
- **Decisão:** as constantes do domínio alimentam os schemas Pydantic, os schemas geram o
  `openapi.json`, e `pnpm gen:api` escreve `app/types/api.ts` e `app/types/api-contract.ts`
  (`API_LIMITS`, `API_ERROR_CODES`). O CI falha se os arquivos gerados estiverem desatualizados.
- **Troca:** um arquivo gerado a mais. Em troca, cada limite tem exatamente uma fonte.

## 11. Ler várias contas numa requisição

**Status:** feito (0.2)

- **Contexto:** a home buscava um saldo por cartão de conta salva: N requisições para N cartões.
- **Decisão:** `GET /accounts?ids=a&ids=b` devolve as contas encontradas, na ordem pedida, até 50
  ids, ignorando repetidos. Ids que não existem ficam de fora, então o cartão mostra "não
  encontrada" sem erro para a lista inteira.
- **Troca:** um endpoint a mais. Em troca, uma ida e volta e uma consulta.

## 12. Visual pesado só quando o aparelho aguenta

**Status:** feito (0.2)

- **Contexto:** a página tem fundo WebGL, tilt 3D nos cartões e uma faixa de tecnologias em
  movimento. Isso nunca pode custar caro a quem usa celular lento, economia de dados ou movimento
  reduzido.
- **Decisão:** o runtime WebGL é fixado (v1.4.29) e só baixa com movimento liberado, Save-Data
  desligado e WebGL disponível; desiste após 10 s ou perda de contexto e o céu estático fica. O
  tilt desliga em ponteiros imprecisos (toque). As animações usam só `transform` e `opacity`, com
  as mesmas curvas e durações da identidade Esdras Tech.
- **Troca:** quem prefere movimento reduzido vê uma página mais calma. É esse o objetivo.

## 13. Proteções para uma demo pública sem login

**Status:** feito (0.3)

- **Contexto:** qualquer pessoa consegue gravar na demo no ar. O banco está no plano gratuito do
  Neon (100 horas de computação por mês, 1 GB) e a API no Vercel Hobby (1 milhão de chamadas de
  função por mês, divididas com outros sites). Um abuso não gera cobrança, mas pode tirar do ar a
  demo ou a conta inteira da Vercel.
- **Decisão:** três camadas. Uma regra do Firewall da Vercel limita `/ledgerly/api` a 60
  requisições por minuto por IP antes de qualquer função rodar. A API recusa novas escritas com
  `429 write_limit_reached` depois de `MAX_WRITES_PER_HOUR` (padrão 1000) contas e lançamentos na
  última hora, somando todos os visitantes; o reenvio de uma Idempotency-Key continua respondido.
  Um Vercel Cron chama `/maintenance/purge` uma vez por dia e apaga as contas com mais de
  `DEMO_RETENTION_HOURS` (48), toda conta que trocou dinheiro com uma delas (para nenhum extrato
  ficar com meia transferência) e as chaves de idempotência antigas. A rota exige `CRON_SECRET` e
  não aparece no schema OpenAPI.
- **Troca:** o teto é global, então um abusador pode pausar as escritas de todos por até uma
  hora; a regra por IP dificulta isso. Contar e gravar não é atômico, então o teto pode passar
  por algumas linhas. Os dados vivem no máximo 48 horas, como a página inicial avisa. O login
  (roadmap) é o que trocaria o teto global por um teto por usuário.

## 14. Diário de dupla entrada por trás dos saldos

**Status:** feito (0.4)

- **Contexto:** cada conta guardava o saldo e uma linha de extrato por movimento. Nada ligava
  os dois, e nada provava que o dinheiro só era movido, nunca criado nem perdido.
- **Decisão:** toda escrita registra também um lançamento com duas partidas que somam zero
  (`journal_entries`, `postings`). Dinheiro que entra ou sai do sistema é lançado contra o
  mundo externo, uma partida sem conta. Uma constraint trigger adiada confere a soma de cada
  lançamento no commit, então nem um SQL que pule o domínio grava um lançamento desbalanceado.
  `/maintenance/reconcile` (com `CRON_SECRET`) lista contas cujo saldo difere da soma das
  partidas. A migration reconstrói o diário a partir das linhas de extrato existentes.
- **Concessão:** o saldo gravado continua sendo a fonte das leituras e da trava `CHECK >= 0`;
  é uma projeção do diário mantida na mesma transação, não um cálculo a cada leitura. Cada
  escrita insere duas linhas a mais. O contrato da API não muda.

---

<p align="center">
  <a href="ARCHITECTURE.md">← Anterior: Arquitetura</a> ·
  <a href="ENGINEERING-PRINCIPLES.md">Próximo: Princípios →</a> ·
  <a href="#top">↑ Voltar ao topo</a>
</p>
