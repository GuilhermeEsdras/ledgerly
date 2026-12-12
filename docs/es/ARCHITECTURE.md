<a id="top"></a>

# Arquitectura

[← README](../../README.es.md) · [English](../en/ARCHITECTURE.md) · [Português (Brasil)](../pt-BR/ARCHITECTURE.md) · **Español** · [Decisiones →](DECISIONS.md)

El mismo contenido, más corto e ilustrado, está en la app en
[lab.esdras.tech/ledgerly/docs](https://lab.esdras.tech/ledgerly/docs).

## Visión general

```mermaid
flowchart LR
  B[Navegador] -->|/ledgerly/*| L[lab.esdras.tech<br/>proxy Next.js]
  L -->|/ledgerly/api/*| A[FastAPI<br/>Vercel Function · gru1]
  L -->|/ledgerly/*| W[Nuxt 4<br/>Vercel · gru1]
  A -->|SQLAlchemy + psycopg| D[(PostgreSQL<br/>Neon · São Paulo)]
```

- El navegador solo habla con `lab.esdras.tech`. Front end y API comparten el mismo origen, así que
  no hay configuración de CORS en producción.
- La API sirve sus rutas bajo `/ledgerly/api` en todas partes (en local, por el proxy y en
  producción): ninguna URL necesita reescribirse y Swagger UI siempre encuentra su esquema.
- Los datos de la billetera se piden solo en el navegador. El renderizado en el servidor entrega el
  armazón de la página, así que el proyecto web no necesita una dirección propia para la API.

## API: Clean Architecture en cuatro anillos

```mermaid
flowchart TB
  subgraph I[interfaces/http · FastAPI]
    subgraph F[infrastructure · SQLAlchemy, PostgreSQL]
      subgraph A[application · casos de uso, puertos, idempotencia]
        D[domain · Money, Account, Transaction, errores]
      end
    end
  end
```

Las flechas solo apuntan hacia dentro: cada anillo importa de los anillos internos, nunca de los
externos.

```text
apps/api/app/
├─ domain/                 Python puro, sin framework
│  ├─ money.py             Money (centavos enteros, inmutable), MAX_OPERATION_CENTS
│  ├─ account.py           Account.open / deposit / withdraw, transfer(), OWNER_NAME_MAX_LENGTH
│  ├─ transaction.py       Transaction, TransactionType, DESCRIPTION_MAX_LENGTH
│  └─ errors.py            ErrorCode (la lista completa) y subclases de DomainError
├─ application/
│  ├─ ports.py             Protocols: AccountRepository, TransactionRepository,
│  │                       IdempotencyStore, UnitOfWork
│  ├─ idempotency.py       run_idempotent(): el límite transaccional de toda escritura
│  └─ use_cases/           OpenAccount, GetAccount(s), Deposit, Withdraw, Transfer, ListStatement
├─ infrastructure/
│  ├─ db/                  engine (NullPool), fábrica de sesiones, base declarativa
│  ├─ orm.py               tablas; los largos de columna vienen de las constantes del dominio
│  ├─ mappers.py           fila ⇄ objeto de dominio
│  ├─ repositories.py      SQL, bloqueos de fila, paginación por cursor
│  └─ unit_of_work.py      una sesión, commit y rollback explícitos
├─ interfaces/http/
│  ├─ app.py               build_api(settings, session_factory), create_app(settings)
│  ├─ deps.py              sesión, unit of work, dependencia IdempotentWrite
│  ├─ errors.py            HTTP_STATUS: el único mapa de ErrorCode a status
│  ├─ schemas.py           cuerpos Pydantic, límites tomados del dominio
│  └─ routers/             accounts, transfers, health, maintenance
├─ settings.py             Settings (pydantic-settings), leído una vez
└─ main.py                 el único módulo que lee el entorno
```

| Anillo | Conoce | Probado por |
|---|---|---|
| Domain | nada | `tests/unit/test_domain.py`, en microsegundos |
| Application | el dominio y sus propios puertos | `tests/unit/test_use_cases.py` con fakes en memoria |
| Infrastructure | puertos de la aplicación, SQLAlchemy | `tests/integration/` contra un PostgreSQL real |
| Interfaces | todo, mediante dependencias | `tests/integration/` vía HTTP |

### Por qué cada pieza está donde está

- **Los errores de dominio llevan un código, no un status HTTP.** `InsufficientFunds` no sabe que
  se convierte en `409`; `interfaces/http/errors.py` lo decide en una tabla. Un worker de colas
  podría reutilizar los mismos casos de uso y mapear los mismos códigos a reintentos o dead letters.
- **Los puertos son `typing.Protocol`.** Los casos de uso dependen de la forma de un repositorio, no
  de una clase. Los fakes de `tests/unit/fakes.py` cumplen los mismos protocolos sin heredar nada.
- **La unit of work es dueña de la transacción.** Los repositorios nunca hacen commit.
  `run_idempotent` decide cuándo una escritura es definitiva: la operación, la línea del extracto y
  el registro de idempotencia se guardan juntos o no se guarda nada.
- **La configuración se inyecta.** `create_app(settings)` la recibe; solo `main.py` lee el entorno.
  Los tests montan la app con la URL de la base de pruebas sin tocar estado global.

## Un retiro, paso a paso

```mermaid
sequenceDiagram
  participant W as Web (ActionPanel)
  participant R as Ruta + IdempotentWrite
  participant I as run_idempotent
  participant U as Caso de uso Withdraw
  participant DB as PostgreSQL
  W->>R: POST /accounts/{id}/withdrawals<br/>Idempotency-Key: k1, amount_cents 4250
  R->>I: payload, operación
  I->>DB: SELECT respuesta guardada de k1
  alt clave ya guardada
    DB-->>I: cuerpo guardado
    I-->>W: misma respuesta, Idempotent-Replayed: true
  else clave nueva
    I->>U: ejecuta
    U->>DB: SELECT ... FOR UPDATE (fila de la cuenta)
    U->>U: Account.withdraw(Money) revisa el saldo
    U->>DB: UPDATE saldo, INSERT transacción
    I->>DB: INSERT clave + respuesta
    I->>DB: COMMIT
    I-->>W: 201 transacción
  end
```

1. El formulario convierte "42.50" en `4250` centavos y lo envía con la `Idempotency-Key` del
   formulario.
2. Pydantic rechaza floats, booleanos y montos fuera de rango antes de cualquier caso de uso.
3. Una clave ya guardada devuelve la respuesta guardada y no se ejecuta nada más.
4. Si no, el caso de uso bloquea la fila de la cuenta, el dominio revisa el saldo y el repositorio
   escribe el nuevo saldo y la línea del extracto con `balance_after_cents`.
5. La clave y la respuesta entran en la misma transacción, que luego hace commit. Un rechazo
   (`409 insufficient_funds`) deshace todo y no guarda nada, así que la misma clave puede
   reintentarse después de un depósito.

## Una sola forma de error

Todo error, incluida la validación, tiene el mismo cuerpo:

```json
{ "error": { "code": "insufficient_funds", "message": "Insufficient funds for this operation." } }
```

Los errores de validación agregan `fields: [{ "field": "body.amount_cents", "message": "..." }]`.
Los códigos son un `StrEnum` expuesto en el esquema OpenAPI, así que el front end los recibe como
una unión de TypeScript y las traducciones se verifican contra ella
(`satisfies Record<ApiErrorCode, string>`).

## Front end: por feature

```text
apps/web/app/
├─ shared/api/          client.ts (fetch puro, sin framework), errors.ts, types.ts
├─ features/
│  ├─ accounts/         cuentas guardadas, saldos en una petición, abrir cuenta, detalle,
│  │                    AccountCard (tilt 3D), ActionPanel, BalanceCard, StatementList
│  ├─ demo/             cuentas de ejemplo, demos de replay y carrera, panel "Por dentro"
│  └─ docs/             contenido de la página /docs en los tres idiomas
├─ composables/         useLedgerlyApi (conexión), useRequestLog, useI18n, useTilt, toasts
├─ components/          piezas de toda la app: cabecera, marquee, fondo de agujero negro, marca
├─ locales/             en.ts, pt-BR.ts, es.ts (mismas claves, verificadas por TypeScript)
├─ utils/               dinero, i18n, agrupación del extracto, sparkline (puros, con tests)
└─ types/               api.ts y api-contract.ts, generados desde openapi.json
```

- Las páginas componen features; las features cuidan su propio estado; `shared/api` no conoce Vue,
  así que el cliente se prueba con un `fetch` falso.
- La página de inicio lee todos los saldos guardados con un solo `GET /accounts?ids=…` (hasta 50),
  en lugar de una petición por tarjeta.
- Las cuentas guardadas viven en `localStorage` bajo `ledgerly_accounts`; la clave antigua
  `wallet_accounts` se migra una vez.

## Contrato de la API

```mermaid
flowchart LR
  P[Esquemas Pydantic<br/>+ constantes del dominio] -->|make openapi| O[openapi.json]
  O -->|openapi-typescript| T[app/types/api.ts]
  O -->|gen-api-contract.mjs| C[app/types/api-contract.ts<br/>límites, códigos de error]
  T --> W[código web]
  C --> W
```

El CI regenera ambos archivos y falla si difieren de los versionados: cambiar un límite o un código
de error en el dominio aparece en el front end en el mismo pull request.

## Movimiento y el fondo

- Los tokens de movimiento en `assets/main.css` siguen la identidad de Esdras Tech: `--ease-out`
  `cubic-bezier(0.23, 1, 0.32, 1)` y 150/250/400/700 ms. Solo se animan `transform` y `opacity`.
- El agujero negro es una escena WebGL de Unicorn Studio con runtime fijado (v1.4.29). Solo carga
  con movimiento permitido, Save-Data apagado y WebGL disponible; un plazo de 10 s o la pérdida del
  contexto WebGL vuelven al cielo estático en CSS.
- Con `prefers-reduced-motion`, el marquee queda quieto, las tarjetas no se inclinan, las
  transiciones de página son instantáneas y la escena WebGL nunca se descarga.

## Conexiones a la base en serverless

Las Vercel Functions pueden pausarse o reciclarse entre peticiones, así que la API no mantiene un
pool propio (`NullPool`). Se conecta por el endpoint con pooling de Neon (PgBouncer), que hace el
pooling del lado de la base. Los prepared statements automáticos de psycopg están apagados porque
no se llevan bien con el modo de transacción de PgBouncer.

---

<p align="center">
  <a href="../../README.es.md">← Volver al README</a> ·
  <a href="DECISIONS.md">Siguiente: Decisiones →</a> ·
  <a href="#top">↑ Volver arriba</a>
</p>
