<a id="top"></a>

# Principios de ingeniería

[← Decisiones](DECISIONS.md) · [English](../en/ENGINEERING-PRINCIPLES.md) · [Português (Brasil)](../pt-BR/ENGINEERING-PRINCIPLES.md) · **Español** · [Deploy →](../DEPLOY.md)

Nombres que suenan académicos para hábitos que ahorran tiempo de verdad. Cada principio apunta al
archivo donde se lo ve funcionando. Una versión más corta e ilustrada está en la app en
[lab.esdras.tech/ledgerly/docs](https://lab.esdras.tech/ledgerly/docs).

## Principios

### SSOT · Fuente única de verdad

Cada dato vive en un solo lugar; todo lo demás lo lee de ahí.

```mermaid
flowchart LR
  M["domain/money.py<br/>MAX_OPERATION_CENTS"] --> S["schemas.py<br/>Field(le=MAX_OPERATION_CENTS)"]
  S --> O[openapi.json]
  O --> C["web: API_LIMITS.amountMaxCents"]
  M --> DB["orm.py<br/>largos de columna"]
```

- `apps/api/app/domain/money.py`, `account.py`, `transaction.py`: los límites
  (`MAX_OPERATION_CENTS`, `OWNER_NAME_MAX_LENGTH`, `DESCRIPTION_MAX_LENGTH`).
- `apps/web/app/types/api-contract.ts`: los mismos límites y los códigos de error, generados.
- **Problema real:** en la 0.1 el navegador tenía `maxlength="60"` y la API `max_length=60` en
  archivos distintos. Cambiar uno dejaría que el formulario aceptara nombres que la API rechaza.

### DRY · No te repitas

No es "ninguna línea parecida", sino "ningún par de lugares que actualizar por un cambio".

- `apps/api/app/interfaces/http/errors.py`: el único mapa de código de error a status HTTP, usado
  por el manejador de excepciones y por las `responses` de OpenAPI de cada ruta.
- `apps/api/app/interfaces/http/deps.py`: `IdempotentWrite`, una dependencia compartida por todas
  las rutas de escritura, que toma el endpoint y el status de la propia ruta.

```python
# routers/accounts.py: la ruta solo traduce; IdempotentWrite hace el resto.
def deposit(account_id: uuid.UUID, body: MovementCreate, write: IdempotentDep) -> JSONResponse:
    command = MovementCommand(account_id, body.amount_cents, body.description)
    return write(body, lambda: TransactionOut.from_domain(Deposit(write.uow)(command)))
```

### KISS · Mantenlo simple

Lo más simple que sigue siendo correcto: un PostgreSQL, bloqueos de fila en lugar de un servicio de
bloqueo distribuido, paginación por cursor en lugar de un motor de búsqueda, un cliente fetch
pequeño en lugar de una librería de datos. Ver `apps/api/app/application/use_cases/statement.py`
(una fila extra dice si hay página siguiente).

### YAGNI · No lo vas a necesitar

Construye para el requisito de hoy y deja una puerta clara para el de mañana. No hay cola, caché ni
bus de eventos, porque ningún número los pide todavía. La [sección de escala](#de-la-demo-a-millones)
indica la puerta de cada uno, y [ROADMAP.md](../ROADMAP.md) lista lo que quedó fuera a propósito.

### Clean Code

Los nombres dicen qué, los comentarios dicen por qué. Funciones pequeñas, sin números mágicos,
códigos de error estables en lugar de textos que interpretar.

- `apps/api/app/domain/errors.py`: `ErrorCode`, un enum en el que el cliente puede confiar.
- `apps/web/app/composables/useTilt.ts`: los comentarios explican decisiones (por qué rAF, por qué
  apagarlo en pantallas táctiles), no lo que hace la línea siguiente.

### Clean Architecture

Reglas de negocio en el centro, detalles en los bordes, dependencias apuntando hacia dentro.
Cambiar FastAPI o SQLAlchemy tocaría un anillo, nunca el dominio. Ver [Arquitectura](ARCHITECTURE.md).

```mermaid
flowchart LR
  H[interfaces/http] --> A[application]
  F[infrastructure] --> A
  A --> D[domain]
  F -. implementa los puertos de .-> A
```

## SOLID, letra por letra

| Letra | Regla | Dónde |
|---|---|---|
| **S** · Responsabilidad única | Un motivo de cambio por módulo. El cliente HTTP solo habla con la API; el registro de peticiones solo recuerda peticiones. | `apps/web/app/shared/api/client.ts`, `apps/web/app/composables/useRequestLog.ts` |
| **O** · Abierto/cerrado | Agregar comportamiento sin editar lo que funciona. Un error nuevo es un miembro del enum y una línea en el mapa de status; ningún manejador cambia. | `apps/api/app/interfaces/http/errors.py` |
| **L** · Sustitución de Liskov | Cualquier implementación de un puerto reemplaza a otra. Los fakes en memoria y los repositorios SQLAlchemy pasan los mismos tests de casos de uso. | `apps/api/tests/unit/fakes.py` |
| **I** · Segregación de interfaces | Interfaces pequeñas: cuentas, transacciones e idempotencia son tres puertos, no un objeto "base de datos". | `apps/api/app/application/ports.py` |
| **D** · Inversión de dependencias | Las reglas de alto nivel dependen de abstracciones que ellas mismas definen; el adaptador de la base las implementa. | `apps/api/app/infrastructure/unit_of_work.py` |

```python
# application/ports.py: el núcleo define la interfaz...
class UnitOfWork(Protocol):
    accounts: AccountRepository
    transactions: TransactionRepository
    idempotency: IdempotencyStore
    def commit(self) -> None: ...
    def rollback(self) -> None: ...

# infrastructure/unit_of_work.py: ...el anillo externo la implementa.
class SqlAlchemyUnitOfWork:
    def __init__(self, session: Session) -> None:
        self.accounts = SqlAlchemyAccountRepository(session)
        ...
```

## El stack, y por qué cada pieza está aquí

Ninguna herramienta se eligió para llenar un muro de logos. Cada una resuelve un problema que el
código tiene de verdad.

### PostgreSQL

- **Por qué:** transacciones, bloqueos de fila y restricciones `CHECK` son lo que mantiene el
  dinero correcto.
- **Dónde:** `apps/api/app/infrastructure/orm.py`, `repositories.py`.
- **Fragmento:** `CheckConstraint("balance_cents >= 0", name="balance_not_negative")`
- **Problema real:** dos retiros en el mismo instante no pueden pasar ambos la revisión de saldo.
- **La misma técnica en el mundo:** Notion e Instagram escribieron públicamente sobre operar
  PostgreSQL a escala.
- **Con millones de usuarios:** réplicas de lectura para extractos, tabla de transacciones
  particionada por mes, sharding por id de cuenta.

### Claves de idempotencia

- **Por qué:** la red da timeout; el cliente reintenta. Sin clave, el reintento puede cobrar dos
  veces.
- **Dónde:** `apps/api/app/application/idempotency.py`.
- **Fragmento:**

  ```python
  if key is not None and (stored := uow.idempotency.get(key)) is not None:
      return _replay(stored, fingerprint)
  ```

- **Problema real:** un depósito reintentado devuelve la primera respuesta en lugar de depositar
  otra vez.
- **La misma técnica en el mundo:** Stripe y Adyen documentan la cabecera `Idempotency-Key` en sus
  APIs de pago.
- **Con millones de usuarios:** expirar claves viejas con un job programado; mantener la tabla de
  claves en el mismo shard que la cuenta.

### FastAPI + Pydantic

- **Por qué:** validación tipada de peticiones y un esquema OpenAPI generado desde el propio código.
- **Dónde:** `apps/api/app/interfaces/http/schemas.py`.
- **Fragmento:** `AmountCents = Annotated[StrictInt, Field(gt=0, le=MAX_OPERATION_CENTS)]`
- **Problema real:** `10.5` o `"10"` nunca llegan a las reglas de negocio; el navegador recibe los
  tipos gratis.
- **La misma técnica en el mundo:** la documentación de FastAPI cita uso en producción en
  Microsoft, Uber y Netflix.
- **Con millones de usuarios:** procesos sin estado escalan horizontalmente detrás de un balanceador;
  Vercel ya ejecuta uno por petición.

### SQLAlchemy 2 + Alembic

- **Por qué:** control explícito del SQL (`FOR UPDATE`, `RETURNING`) con migraciones versionadas y
  revisadas.
- **Dónde:** `apps/api/app/infrastructure/repositories.py`, `apps/api/alembic/`.
- **Fragmento:** `select(AccountRow).where(AccountRow.id == account_id).with_for_update()`
- **Problema real:** el esquema evoluciona con un historial revisable; los tests lo construyen desde
  las migraciones reales, y `alembic check` prueba que modelos y migraciones coinciden.
- **La misma técnica en el mundo:** el sitio de SQLAlchemy lista organizaciones como Yelp, Reddit y
  Dropbox.
- **Con millones de usuarios:** migraciones sin downtime en pasos expand/contract; un engine por
  shard o réplica.

### Neon + PgBouncer

- **Por qué:** las funciones serverless abren muchas conexiones cortas; un pooler las absorbe.
- **Dónde:** `apps/api/app/infrastructure/db/engine.py`.
- **Fragmento:** `create_engine(url, poolclass=NullPool, connect_args={"prepare_threshold": None})`
- **Problema real:** las funciones en frío no agotan los slots de conexión de PostgreSQL.
- **La misma técnica en el mundo:** la cadena de conexión con pooling de Neon ejecuta PgBouncer en
  modo transacción.
- **Con millones de usuarios:** más cómputo, autoscaling y réplicas de lectura, cada una detrás de
  su propio endpoint con pooling.

### Nuxt 4 + Vue + TypeScript

- **Por qué:** primer pintado renderizado en el servidor en el idioma correcto, y luego una app
  reactiva.
- **Dónde:** `apps/web/app/features/`, `apps/web/app/shared/api/`.
- **Fragmento:** `export type Account = components['schemas']['AccountOut']`
- **Problema real:** los cambios en la API rompen el build, no al usuario, porque los tipos salen
  del esquema OpenAPI.
- **La misma técnica en el mundo:** GitLab construye su front end con Vue; Stripe publica una spec
  OpenAPI para sus SDKs.
- **Con millones de usuarios:** assets estáticos en una CDN, datos pedidos por usuario; features
  separadas en rutas lazy a medida que crecen.

### Paginación por cursor (keyset)

- **Por qué:** `OFFSET` se vuelve más lento con cada página y desplaza filas cuando llegan nuevas.
- **Dónde:** `apps/api/app/application/use_cases/statement.py`.
- **Fragmento:** `rows = list_page(account_id, limit=limit + 1, before=before)`
- **Problema real:** la página 1000 cuesta lo mismo que la página 1, y ninguna transacción aparece
  dos veces.
- **La misma técnica en el mundo:** Stripe (`starting_after`) y Slack (`cursor`) paginan sus APIs
  con cursores.
- **Con millones de usuarios:** el índice `(account_id, id)` lo mantiene como un index range scan
  a cualquier tamaño.

### Vercel + GitHub Actions + Docker

- **Por qué:** cada push pasa por lint, verificación de tipos y tests contra un PostgreSQL real.
- **Dónde:** `.github/workflows/`, `docker-compose.yml`.
- **Fragmento:** `uv run pytest   # contra postgres:17 como servicio del CI`
- **Problema real:** una migración rota o un OpenAPI desactualizado fallan en el CI antes de
  producción.
- **La misma técnica en el mundo:** probar contra el motor de base de datos real es práctica común
  en equipos de pagos.
- **Con millones de usuarios:** un entorno de preview por pull request, cada uno con una rama de
  Neon.

## De la demo a millones

Lo que cambiaría, en el orden en que los números lo pedirían. Nada de esto está construido todavía,
a propósito (YAGNI), pero cada paso tiene dónde encajar.

```mermaid
flowchart LR
  API[FastAPI] -->|una transacción| PG[(Primario)]
  PG -->|filas del outbox| WK[Worker del outbox]
  WK --> Q[[Cola]]
  Q --> N[Notificaciones]
  Q --> AN[Analítica]
  PG -.replicación.-> R1[(Réplica de lectura)]
  API -->|extractos| R1
```

1. **Outbox transaccional.** Escribir una fila de "evento" en la misma transacción que el
   movimiento; un worker la publica en una cola. Notificaciones y analítica nunca pierden ni
   duplican un movimiento. La unit of work ya ofrece la transacción única que el outbox necesita.
2. **Colas para el trabajo lento.** Correos, webhooks e informes salen del camino de la petición. El
   caso de uso sigue igual; solo cambia quién lo llama.
3. **Réplicas de lectura.** Extractos y saldos para mostrar se leen de réplicas; escrituras y
   bloqueos quedan en el primario. Los puertos de repositorio hacen de eso un segundo adaptador, no
   una reescritura.
4. **Particionado y sharding.** Particionar transacciones por mes; hacer sharding por id de cuenta
   cuando un primario no alcance. Las transferencias entre shards pasan a necesitar una saga o un
   servicio de ledger.
5. **Ledger de partida doble.** Cada movimiento se vuelve asientos de débito y crédito balanceados,
   el modelo que usan los bancos. Las líneas de extracto de hoy ya son solo de inserción, el primer
   paso.

> Ledgerly es un proyecto de portafolio con dinero de demostración. Las técnicas son reales; los
> números de escala no se midieron aquí.

---

<p align="center">
  <a href="DECISIONS.md">← Anterior: Decisiones</a> ·
  <a href="../DEPLOY.md">Siguiente: Deploy →</a> ·
  <a href="#top">↑ Volver arriba</a>
</p>
