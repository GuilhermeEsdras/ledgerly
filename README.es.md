<p align="center">
  <a href="https://lab.esdras.tech/ledgerly/">
    <img src="docs/assets/banner.en.png" alt="Ledgerly: cada centavo en su lugar, incluso bajo presión. Una billetera digital hecha con Nuxt, FastAPI y PostgreSQL." width="100%">
  </a>
</p>

<p align="center">
  <a href="README.md">English</a> · <a href="README.pt-BR.md">Português (Brasil)</a> · <strong>Español</strong>
</p>

<p align="center">
  <a href="https://lab.esdras.tech/ledgerly/"><img alt="Demo en vivo" src="https://img.shields.io/badge/en%20vivo-lab.esdras.tech%2Fledgerly-8b5cf6?style=flat-square"></a>
  <a href="https://lab.esdras.tech/ledgerly/docs"><img alt="Docs de ingeniería" src="https://img.shields.io/badge/docs-ingenier%C3%ADa-a78bfa?style=flat-square"></a>
  <a href="https://lab.esdras.tech/ledgerly/api/docs"><img alt="Docs de la API" src="https://img.shields.io/badge/API-Swagger%20UI-38bdf8?style=flat-square"></a>
  <img alt="Nuxt 4" src="https://img.shields.io/badge/Nuxt-4-00DC82?style=flat-square&logo=nuxt&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-Python%203.12-009688?style=flat-square&logo=fastapi&logoColor=white">
  <img alt="PostgreSQL" src="https://img.shields.io/badge/PostgreSQL-17-4169E1?style=flat-square&logo=postgresql&logoColor=white">
  <a href="LICENSE"><img alt="Licencia MIT" src="https://img.shields.io/badge/licencia-MIT-lightgrey?style=flat-square"></a>
</p>

# Ledgerly

Una billetera digital pequeña: abre cuentas, deposita, retira, transfiere y consulta el extracto.
El dominio es simple a propósito, para que el foco esté en lo que mantiene correcto un código que
maneja dinero: **centavos enteros**, **transacciones en la base con bloqueo de fila**, **escrituras
idempotentes** y una API en **Clean Architecture**, cuyas reglas corren sin framework web ni base
de datos.

> [!NOTE]
> Proyecto de portafolio, solo con dinero de demostración. Todavía no hay inicio de sesión: el
> enlace de una cuenta es su llave. Las cuentas de demostración se borran a las 48 horas, y la API
> limita las escrituras para proteger los planes gratuitos.

## ✨ Qué puedes probar

| | |
|---|---|
| 🏦 **Cuentas** | Abre cuentas o crea, con un clic, dos cuentas de ejemplo con historial. Cada una es una tarjeta que se inclina bajo el puntero. |
| 💸 **Movimientos** | Depósito, retiro y transferencia, con validación y estados de carga y de error. |
| 📒 **Extracto** | Agrupado por día, con el saldo después de cada movimiento, paginado por cursor. |
| 🔁 **Reenvío** | Reenvía la última operación con la misma `Idempotency-Key`: la API devuelve la primera respuesta y el saldo no cambia. |
| 🏁 **Carrera** | Lanza dos retiros del saldo completo en el mismo instante: el bloqueo de fila deja pasar exactamente uno y el otro recibe `409 insufficient_funds`. |
| 🔎 **Por dentro** | Cada petición de la página, con método, ruta, status, tiempo y clave. |
| 📐 **Docs de ingeniería** | [`/ledgerly/docs`](https://lab.esdras.tech/ledgerly/docs): la arquitectura, un depósito paso a paso, SOLID con archivos reales, el stack y cómo escalaría. |
| 🌐 **Tres idiomas** | Inglés, portugués de Brasil y español, elegidos por el navegador y cambiables en la cabecera. |

## 🧱 Cómo encajan las piezas

```mermaid
flowchart LR
  B[Navegador] -->|/ledgerly/*| L[lab.esdras.tech<br/>proxy Next.js]
  L -->|/ledgerly/api/*| A[FastAPI<br/>Vercel Function · gru1]
  L -->|/ledgerly/*| W[Nuxt 4<br/>Vercel · gru1]
  A -->|SQLAlchemy + psycopg| D[(PostgreSQL<br/>Neon · São Paulo)]
```

Dentro de la API, cuatro anillos con dependencias que solo apuntan hacia dentro:

```mermaid
flowchart LR
  H[interfaces/http<br/>FastAPI] --> AP[application<br/>casos de uso, puertos]
  I[infrastructure<br/>SQLAlchemy] --> AP
  AP --> D[domain<br/>Money, Account]
```

El navegador solo llama a `/ledgerly/api` en el propio origen de la página, así que no hay CORS.
Más en [Arquitectura](docs/es/ARCHITECTURE.md).

## 🧠 Decisiones principales

- **Centavos enteros.** Los montos son `int` desde la base hasta la pantalla, envueltos en el
  dominio como `Money`. La coma flotante no representa 0,10 con exactitud; los centavos enteros sí.
- **Bloqueo de fila.** Retiro y transferencia leen la cuenta con `SELECT ... FOR UPDATE` dentro de
  una transacción. Una segunda petición espera a que termine la primera y ya ve el saldo nuevo.
  Las transferencias bloquean las dos cuentas siempre en el mismo orden, para evitar deadlocks.
- **Escritura idempotente.** Toda escritura acepta `Idempotency-Key`. La primera respuesta queda
  guardada; repetir la clave devuelve esa respuesta (`Idempotent-Replayed: true`) sin aplicarla
  otra vez.
- **Clean Architecture.** Dominio puro, casos de uso con puertos (`typing.Protocol`),
  infraestructura SQLAlchemy y una capa HTTP delgada con un único mapa de código de error a status.
- **Una fuente para cada límite.** 60 caracteres en el nombre, 140 en la descripción y el tope por
  operación nacen en el dominio y llegan al front end por el esquema OpenAPI, generados.

La justificación completa, con lo que se cedió en cada caso, está en
[Decisiones](docs/es/DECISIONS.md).

## 🛠️ Stack

| Capa | Tecnología |
|---|---|
| Front end | Nuxt 4, Vue 3, TypeScript, Vitest, ESLint, Unicorn Studio (fondo WebGL) |
| API | Python 3.12, FastAPI, Pydantic, SQLAlchemy 2.0, Alembic, pytest, Ruff |
| Base de datos | PostgreSQL (Neon en producción, Docker en local) |
| Contrato | Esquema OpenAPI exportado por la API → tipos y límites TypeScript generados para el front end |
| CI | GitHub Actions, un workflow por app, disparado por ruta |
| Hosting | Vercel (front end + API como Python Function), servidos en `lab.esdras.tech` |

Toda versión está fijada (`==` en Python, versiones exactas en `package.json`), y los lockfiles
están versionados.

## 📁 Estructura

```text
ledgerly/
├─ apps/
│  ├─ api/                FastAPI: domain → application → infrastructure → interfaces/http
│  └─ web/                Nuxt, por feature (accounts, demo, docs), servido en /ledgerly/
├─ docs/
│  ├─ en/ pt-BR/ es/      arquitectura, decisiones, principios de ingeniería
│  ├─ ROADMAP.md          lo que está listo y lo que viene
│  └─ DEPLOY.md           Vercel, Neon y el proxy del lab
├─ docker-compose.yml     Postgres local (+ contenedor opcional de la API)
├─ Makefile               tareas comunes: `make help`
└─ .github/workflows/     CI de cada app
```

## 🚀 Correr en local

Requisitos: [uv](https://docs.astral.sh/uv/), Node.js 22+, pnpm y Docker (para Postgres).

```bash
make install        # dependencias de la API y del web
cp apps/api/.env.example apps/api/.env
make db             # Postgres en el puerto 5432
make migrate        # aplica las migraciones
make dev-api        # API en http://localhost:8000/ledgerly/api/docs
make dev-web        # front end en http://localhost:3000/ledgerly/
```

`make check` corre todo lo que corre el CI. La API tiene tests unitarios (dominio y casos de uso
con fakes en memoria, sin base) y tests de integración que necesitan Postgres y vacían las tablas
después de cada test; usa `TEST_DATABASE_URL` para mantener una base solo de pruebas. Se niegan a
correr contra una base que no esté en `localhost`. Después de cambiar una ruta, un esquema o un
límite de la API, corre `make openapi` para actualizar los tipos y el contrato generados del front
end.

## 📚 Documentación

| Documento | Contenido |
|---|---|
| [Arquitectura](docs/es/ARCHITECTURE.md) | Los cuatro anillos, un retiro paso a paso, la forma del error, el web por feature |
| [Decisiones](docs/es/DECISIONS.md) | Centavos enteros, bloqueo de fila, idempotencia, un origen, Clean Architecture, límites generados |
| [Principios de ingeniería](docs/es/ENGINEERING-PRINCIPLES.md) | SSOT, DRY, KISS, YAGNI, SOLID con archivos reales, por qué cada herramienta, escala a millones |
| [Roadmap](docs/ROADMAP.md) | Lo que está listo y lo que viene (en inglés) |
| [Deploy](docs/DEPLOY.md) | Vercel, Neon y el proxy de `lab.esdras.tech` (en inglés) |
| [API](apps/api/README.md) · [Web](apps/web/README.md) | Comandos y detalles de cada app (en inglés) |

## 📄 Licencia

[MIT](LICENSE) · Hecho por [Guilherme Esdras](https://developer.esdras.tech)
