import type { DocsContent } from './types'

export const docsEs: DocsContent = {
  title: 'Cómo está construido Ledgerly',
  lead: 'Una billetera pequeña con los hábitos de una base de código grande: reglas de negocio que no saben nada de la web ni de la base de datos, una única fuente de verdad para cada número y código de error, y pruebas que demuestran que el dinero nunca aparece ni desaparece.',
  tocLabel: 'En esta página',
  repoLabel: 'Versión completa con código y diagramas en GitHub',
  toc: {
    architecture: 'Arquitectura',
    flow: 'Un depósito, paso a paso',
    principles: 'Principios',
    solid: 'SOLID',
    stack: 'Stack',
    scale: 'Escalar a millones',
  },

  architecture: {
    title: 'Clean Architecture, en cuatro anillos',
    lead: 'La API se divide según la probabilidad de que cada parte cambie. Las reglas de negocio cambian menos, así que van en el centro y no dependen de nada; frameworks y bases de datos cambian más, así que van afuera y se conectan.',
    layers: [
      {
        name: 'Dominio',
        path: 'apps/api/app/domain/',
        role: 'Money en centavos enteros, Account con depósito y retiro, transferencias, errores de negocio. Python puro: sin FastAPI, sin SQLAlchemy.',
      },
      {
        name: 'Aplicación',
        path: 'apps/api/app/application/',
        role: 'Casos de uso (OpenAccount, Deposit, Withdraw, Transfer, ListStatement), los puertos que necesitan (interfaces de repositorio y unidad de trabajo) y la idempotencia.',
      },
      {
        name: 'Infraestructura',
        path: 'apps/api/app/infrastructure/',
        role: 'PostgreSQL vía SQLAlchemy: tablas, bloqueo de filas, mappers entre filas y objetos de dominio, unidad de trabajo con commit y rollback explícitos.',
      },
      {
        name: 'Interfaces',
        path: 'apps/api/app/interfaces/http/',
        role: 'Rutas FastAPI, schemas Pydantic, el único mapa de código de error a estado HTTP. Delgadas: interpretan, llaman a un caso de uso, responden.',
      },
    ],
    rule: 'La regla de dependencia: las flechas solo apuntan hacia adentro. El dominio no importa nada de los anillos externos, así que se prueba en microsegundos y puede reutilizarlo una CLI o un worker de cola sin cambios.',
  },

  flow: {
    title: 'Un depósito, paso a paso',
    lead: 'Lo que pasa entre el clic y el nuevo saldo en pantalla.',
    steps: [
      {
        title: 'El formulario guarda una clave por operación',
        text: 'Cada formulario de depósito tiene una Idempotency-Key. Un intento fallido la conserva, así que reintentar tras un timeout nunca ejecuta dos veces.',
        path: 'apps/web/app/features/accounts/components/ActionPanel.vue',
      },
      {
        title: 'Un cliente tipado la envía',
        text: 'El cliente sobre fetch arma la solicitud con tipos generados del schema de la API y la registra en el log de solicitudes.',
        path: 'apps/web/app/shared/api/client.ts',
      },
      {
        title: 'La ruta solo traduce',
        text: 'FastAPI valida el cuerpo con los límites del dominio y entrega un comando al caso de uso Deposit.',
        path: 'apps/api/app/interfaces/http/routers/accounts.py',
      },
      {
        title: 'La fila se bloquea',
        text: 'SELECT … FOR UPDATE retiene la fila de la cuenta hasta el commit; una solicitud simultánea espera y luego ve el saldo nuevo.',
        path: 'apps/api/app/infrastructure/repositories.py',
      },
      {
        title: 'El dominio aplica la regla',
        text: 'Account.deposit suma Money y devuelve la línea del extracto con el saldo posterior.',
        path: 'apps/api/app/domain/account.py',
      },
      {
        title: 'Una transacción guarda todo',
        text: 'El movimiento, la línea del extracto y el registro de idempotencia se confirman juntos, o no se guarda nada.',
        path: 'apps/api/app/application/idempotency.py',
      },
    ],
  },

  principles: {
    title: 'Principios, en palabras simples',
    lead: 'Nombres que suenan académicos para hábitos que ahorran tiempo de verdad. Cada uno apunta al archivo donde se ve.',
    items: [
      {
        name: 'SSOT · Fuente única de verdad',
        plain: 'Cada dato vive en un solo lugar; todo lo demás lo lee de ahí. Cuando cambia el límite por operación, cambia una constante y la base de datos, el schema de la API y el navegador la siguen.',
        where: [
          { path: 'apps/api/app/domain/money.py', note: 'MAX_OPERATION_CENTS, el límite' },
          { path: 'apps/web/app/types/api-contract.ts', note: 'el mismo límite, generado para el navegador' },
          { path: 'apps/web/app/types/api.ts', note: 'todos los tipos de la API, generados de OpenAPI' },
        ],
      },
      {
        name: 'DRY · No te repitas',
        plain: 'No es “ninguna línea parecida”, sino “ningún segundo lugar que actualizar por un cambio”. Los códigos de error se convierten en estados HTTP una vez; la idempotencia envuelve cada escritura una vez.',
        where: [
          { path: 'apps/api/app/interfaces/http/errors.py', note: 'el único mapa error → estado' },
          { path: 'apps/api/app/interfaces/http/deps.py', note: 'IdempotentWrite, compartido por todas las escrituras' },
        ],
      },
      {
        name: 'KISS · Mantenlo simple',
        plain: 'Lo más simple que siga siendo correcto. Un Postgres, bloqueo de filas en vez de un servicio de locks distribuido, paginación por clave en vez de un motor de búsqueda.',
        where: [
          { path: 'apps/api/app/application/use_cases/statement.py', note: 'paginación con una fila extra' },
        ],
      },
      {
        name: 'YAGNI · No lo vas a necesitar (todavía)',
        plain: 'Construye para el requisito de hoy y deja una puerta clara para el de mañana. Sin cola, caché ni bus de eventos hasta que un número lo pida; la sección de escala muestra la puerta de cada uno.',
        where: [{ path: 'docs/ROADMAP.md', note: 'lo que queda para después, a propósito' }],
      },
      {
        name: 'Clean Code',
        plain: 'Los nombres dicen qué, los comentarios dicen por qué. Funciones pequeñas, sin números mágicos, errores con códigos estables en vez de textos que interpretar.',
        where: [
          { path: 'apps/api/app/domain/errors.py', note: 'ErrorCode, un enum en el que el cliente puede confiar' },
          { path: 'apps/web/app/composables/useTilt.ts', note: 'un comentario que explica una decisión' },
        ],
      },
      {
        name: 'Clean Architecture',
        plain: 'Reglas de negocio en el centro, detalles en los bordes, dependencias hacia adentro. Cambiar FastAPI o SQLAlchemy tocaría un anillo, nunca el dominio.',
        where: [
          { path: 'apps/api/app/application/ports.py', note: 'las interfaces que define el núcleo' },
          { path: 'apps/api/tests/unit/fakes.py', note: 'la prueba: los casos de uso corren sobre diccionarios' },
        ],
      },
    ],
  },

  solid: {
    title: 'SOLID, letra por letra',
    lead: 'Cinco reglas para código fácil de cambiar. Aquí está dónde aparece cada una en este repositorio.',
    items: [
      {
        letter: 'S',
        name: 'Responsabilidad única',
        plain: 'Un motivo para cambiar por módulo. El cliente HTTP solo habla con la API; el log de solicitudes solo recuerda solicitudes.',
        where: { path: 'apps/web/app/shared/api/client.ts', note: 'sin Vue, sin estado, solo solicitudes' },
      },
      {
        letter: 'O',
        name: 'Abierto/cerrado',
        plain: 'Agrega comportamiento sin editar lo que funciona. Un código de error nuevo es una línea en el enum y en el mapa; ningún handler cambia.',
        where: { path: 'apps/api/app/interfaces/http/errors.py', note: 'HTTP_STATUS' },
      },
      {
        letter: 'L',
        name: 'Sustitución de Liskov',
        plain: 'Cualquier implementación de un puerto reemplaza a otra. Los fakes en memoria y los repositorios SQLAlchemy pasan las mismas pruebas de caso de uso.',
        where: { path: 'apps/api/tests/unit/fakes.py', note: 'FakeUnitOfWork' },
      },
      {
        letter: 'I',
        name: 'Segregación de interfaces',
        plain: 'Interfaces pequeñas. Cuentas, transacciones e idempotencia son tres puertos, no un objeto “base de datos” gigante.',
        where: { path: 'apps/api/app/application/ports.py', note: 'AccountRepository, TransactionRepository, IdempotencyStore' },
      },
      {
        letter: 'D',
        name: 'Inversión de dependencias',
        plain: 'Las reglas de alto nivel dependen de abstracciones que ellas mismas definen; el adaptador de base de datos las implementa.',
        where: { path: 'apps/api/app/infrastructure/unit_of_work.py', note: 'SqlAlchemyUnitOfWork implementa UnitOfWork' },
      },
    ],
  },

  stack: {
    title: 'El stack, y por qué está cada pieza',
    lead: 'Ninguna herramienta se eligió para llenar una pared de logos. Cada una resuelve un problema que el código tiene de verdad.',
    labels: {
      why: 'Por qué',
      where: 'Dónde',
      solves: 'Problema real que resuelve',
      usedBy: 'La misma técnica en la industria',
      scale: 'Con millones de usuarios',
    },
    items: [
      {
        name: 'PostgreSQL',
        why: 'Transacciones, bloqueo de filas y restricciones CHECK son lo que mantiene el dinero correcto.',
        where: 'apps/api/app/infrastructure/orm.py',
        snippet: 'CheckConstraint("balance_cents >= 0", name="balance_not_negative")',
        solves: 'Dos retiros en el mismo instante no pueden pasar ambos el control de saldo.',
        usedBy: 'Notion e Instagram han escrito públicamente sobre usar PostgreSQL a escala.',
        scale: 'Réplicas de lectura para extractos, particionar la tabla de transacciones por mes, sharding por id de cuenta.',
      },
      {
        name: 'Claves de idempotencia',
        why: 'Las redes hacen timeout; los clientes reintentan. Sin clave, un reintento puede cobrar dos veces.',
        where: 'apps/api/app/application/idempotency.py',
        snippet: 'if key is not None and (stored := uow.idempotency.get(key)) is not None:\n    return _replay(stored, fingerprint)',
        solves: 'Un depósito reintentado devuelve la primera respuesta en vez de depositar otra vez.',
        usedBy: 'Stripe y Adyen documentan el encabezado Idempotency-Key en sus APIs de pago.',
        scale: 'Expirar claves viejas con un job programado; mantener la tabla de claves en el mismo shard que la cuenta.',
      },
      {
        name: 'FastAPI + Pydantic',
        why: 'Validación tipada de solicitudes y un schema OpenAPI generado desde el propio código.',
        where: 'apps/api/app/interfaces/http/schemas.py',
        snippet: 'AmountCents = Annotated[StrictInt, Field(gt=0, le=MAX_OPERATION_CENTS)]',
        solves: '10.5 o "10" nunca llegan a las reglas de negocio; el navegador obtiene tipos gratis.',
        usedBy: 'La documentación de FastAPI cita uso en producción en Microsoft, Uber y Netflix.',
        scale: 'Procesos sin estado escalan horizontalmente detrás de un balanceador; Vercel ya ejecuta uno por solicitud.',
      },
      {
        name: 'SQLAlchemy 2 + Alembic',
        why: 'Control explícito del SQL (FOR UPDATE, RETURNING) con migraciones revisadas y versionadas.',
        where: 'apps/api/app/infrastructure/repositories.py',
        snippet: 'select(AccountRow).where(AccountRow.id == account_id).with_for_update()',
        solves: 'El schema evoluciona con historial revisable; las pruebas lo construyen con las migraciones reales.',
        usedBy: 'El sitio de SQLAlchemy lista organizaciones como Yelp, Reddit y Dropbox.',
        scale: 'Migraciones sin downtime en pasos expand/contract; un engine por shard o réplica.',
      },
      {
        name: 'Neon + PgBouncer',
        why: 'Las funciones serverless abren muchas conexiones cortas; un pooler las absorbe.',
        where: 'apps/api/app/infrastructure/db/engine.py',
        snippet: 'create_engine(url, poolclass=NullPool, connect_args={"prepare_threshold": None})',
        solves: 'Las funciones frías no agotan las conexiones de Postgres.',
        usedBy: 'La connection string pooled de Neon usa PgBouncer en modo transaction.',
        scale: 'Más cómputo, autoescalado y réplicas de lectura, cada una detrás de su endpoint pooled.',
      },
      {
        name: 'Nuxt 4 + Vue + TypeScript',
        why: 'Primer pintado renderizado en el servidor en el idioma correcto, luego una app reactiva.',
        where: 'apps/web/app/features/',
        snippet: 'export type Account = components["schemas"]["AccountOut"]',
        solves: 'Los cambios en la API rompen el build, no al usuario: los tipos vienen del schema OpenAPI.',
        usedBy: 'GitLab construye su front-end con Vue; Stripe publica una especificación OpenAPI para sus SDKs.',
        scale: 'Assets estáticos en CDN, datos por usuario; dividir features en rutas lazy a medida que crecen.',
      },
      {
        name: 'Paginación por clave (keyset)',
        why: 'OFFSET se vuelve más lento en cada página y desplaza filas cuando llegan nuevas.',
        where: 'apps/api/app/application/use_cases/statement.py',
        snippet: 'rows = list_page(account_id, limit=limit + 1, before=before)',
        solves: 'La página 1000 cuesta lo mismo que la 1, y ninguna transacción aparece dos veces.',
        usedBy: 'Stripe (starting_after) y Slack (cursor) paginan sus APIs con cursores.',
        scale: 'El índice (account_id, id) mantiene la consulta como un rango de índice a cualquier tamaño.',
      },
      {
        name: 'Vercel + GitHub Actions + Docker',
        why: 'Cada push pasa por lint, chequeo de tipos y pruebas contra un Postgres real; los deploys son explícitos.',
        where: '.github/workflows/',
        snippet: 'uv run pytest   # contra postgres:17 como servicio de CI',
        solves: 'Una migración rota o un openapi.json desactualizado falla en CI antes de producción.',
        usedBy: 'Probar contra el mismo motor de base de datos que producción es práctica común en el CI de fintechs.',
        scale: 'Entornos de preview por pull request con un branch de Neon por preview.',
      },
    ],
  },

  scale: {
    title: 'De una demo a millones de cuentas',
    lead: 'Qué cambiaría, en el orden en que lo pedirían los números. Nada de esto está construido todavía, a propósito (YAGNI), pero cada paso tiene dónde conectarse.',
    items: [
      {
        name: 'Outbox transaccional',
        text: 'Escribir una fila de “evento” en la misma transacción que el movimiento; un worker la publica en una cola. Notificaciones y analítica nunca pierden ni duplican un movimiento.',
      },
      {
        name: 'Colas para el trabajo lento',
        text: 'Correos, webhooks e informes salen del camino de la solicitud. El caso de uso sigue igual; solo cambia quién lo llama.',
      },
      {
        name: 'Réplicas de lectura',
        text: 'Los extractos y saldos para mostrar se leen de réplicas; escrituras y bloqueos se quedan en el primario.',
      },
      {
        name: 'Particionado y sharding',
        text: 'Particionar transacciones por mes; sharding por id de cuenta cuando un primario no alcance. Las transferencias entre shards pasan a necesitar una saga o un servicio de ledger.',
      },
      {
        name: 'Ledger de partida doble',
        text: 'Cada movimiento se convierte en asientos de débito y crédito balanceados, el modelo de los bancos. Las líneas del extracto ya son solo de inserción, el primer paso.',
      },
    ],
    note: 'Ledgerly es un proyecto de portafolio con dinero de demostración. Las técnicas son reales; los números de escala no se miden aquí.',
  },
}
