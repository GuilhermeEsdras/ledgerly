<a id="top"></a>

<p align="center">
  <a href="https://lab.esdras.tech/ledgerly/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://lab.esdras.tech/ledgerly/api/svg/cover?theme=dark&amp;lang=es">
      <source media="(prefers-color-scheme: light)" srcset="https://lab.esdras.tech/ledgerly/api/svg/cover?theme=light&amp;lang=es">
      <img src="https://lab.esdras.tech/ledgerly/api/svg/cover?theme=dark&amp;lang=es" alt="Ledgerly: cada centavo en su lugar, incluso bajo presión. Una API de ledger en partida doble hecha con Nuxt, FastAPI y PostgreSQL." width="100%">
    </picture>
  </a>
</p>

<p align="center">
  <a href="README.md">English</a> · <a href="README.pt-BR.md">Português (Brasil)</a> · <strong>Español</strong>
</p>

<!-- Badges estáticos de tecnologías y herramientas -->
<p align="center">
  <img alt="Nuxt 4" src="https://img.shields.io/badge/Nuxt-4-00DC82?style=flat-square&logo=nuxt&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-Python%203.12-009688?style=flat-square&logo=fastapi&logoColor=white">
  <img alt="PostgreSQL 17" src="https://img.shields.io/badge/PostgreSQL-17-4169E1?style=flat-square&logo=postgresql&logoColor=white">
  <img alt="SQLAlchemy 2.0" src="https://img.shields.io/badge/SQLAlchemy-2.0-D71F00?style=flat-square&logo=sqlalchemy&logoColor=white">
  <img alt="TypeScript" src="https://img.shields.io/badge/TypeScript-strict-3178C6?style=flat-square&logo=typescript&logoColor=white">
  <a href="LICENSE"><img alt="Licencia MIT" src="https://img.shields.io/badge/licencia-MIT-lightgrey?style=flat-square"></a>
</p>

<!-- Badges interactivos y estado en vivo -->
<p align="center">
  <a href="https://lab.esdras.tech/ledgerly/"><img alt="Demo en vivo" src="https://img.shields.io/badge/en%20vivo-lab.esdras.tech%2Fledgerly-8b5cf6?style=flat-square"></a>
  <a href="https://lab.esdras.tech/ledgerly/docs"><img alt="Docs de ingeniería" src="https://img.shields.io/badge/docs-ingenier%C3%ADa-a78bfa?style=flat-square"></a>
  <a href="https://lab.esdras.tech/ledgerly/api/docs"><img alt="Swagger UI de la API" src="https://img.shields.io/badge/API-Swagger%20UI-38bdf8?style=flat-square"></a>
  <a href="https://github.com/GuilhermeEsdras/ledgerly/actions/workflows/ci.yml"><img alt="Estado de CI" src="https://github.com/GuilhermeEsdras/ledgerly/actions/workflows/ci.yml/badge.svg?branch=main"></a>
  <a href="https://lab.esdras.tech/ledgerly/api/health/db">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://lab.esdras.tech/ledgerly/api/svg/badge/status?theme=dark&amp;lang=es">
      <source media="(prefers-color-scheme: light)" srcset="https://lab.esdras.tech/ledgerly/api/svg/badge/status?theme=light&amp;lang=es">
      <img alt="Estado en vivo de API y PostgreSQL" src="https://lab.esdras.tech/ledgerly/api/svg/badge/status?theme=dark&amp;lang=es">
    </picture>
  </a>
  <a href="docs/es/DECISIONS.md">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://lab.esdras.tech/ledgerly/api/svg/badge/invariants?theme=dark&amp;lang=es">
      <source media="(prefers-color-scheme: light)" srcset="https://lab.esdras.tech/ledgerly/api/svg/badge/invariants?theme=light&amp;lang=es">
      <img alt="Invariantes del libro mayor" src="https://lab.esdras.tech/ledgerly/api/svg/badge/invariants?theme=dark&amp;lang=es">
    </picture>
  </a>
  <a href="SECURITY.md"><img alt="Política de seguridad" src="https://img.shields.io/badge/seguridad-reporte%20privado-059669?style=flat-square"></a>
</p>

# Ledgerly

Una **API de ledger** de código abierto para los saldos de tu producto: créditos prepagos, billeteras, pagos a vendedores, puntos de fidelidad. Ledgerly registra quién tiene cuánto, y por qué; el dinero en sí queda en tu banco o proveedor de pagos. Acierta en lo que el código de saldos suele fallar: **centavos enteros**, **partida doble**, **bloqueo de fila (`SELECT ... FOR UPDATE`)** y **escrituras idempotentes (`Idempotency-Key`)**, en una API en **Clean Architecture** cuyas reglas corren sin framework web ni base de datos.

> [!NOTE]
> Etapa inicial. Hoy la API habla de cuentas, depósitos, retiros y transferencias en USD; claves de API, varias monedas, asientos con varias partes, reservas (holds) y webhooks vienen después (ver el [Roadmap](docs/ROADMAP.md)). El playground en línea usa solo dinero de demostración, todavía no tiene inicio de sesión (el enlace de cada cuenta es su llave), borra cuentas demo a las 48 horas y limita las escrituras para proteger los planes gratuitos.

## Índice

- [Qué puedes probar](#-qué-puedes-probar)
- [Por qué importan estas garantías](#-por-qué-importan-estas-garantías)
- [Cómo encajan las piezas](#-cómo-encajan-las-piezas)
- [Stack y calidad](#-stack-y-calidad)
- [Estructura](#-estructura)
- [Correr en local](#-correr-en-local)
- [Documentación conectada](#-documentación-conectada)
- [Licencia y seguridad](#-licencia-y-seguridad)

## ✨ Qué puedes probar

| | |
|---|---|
| 🏦 **Cuentas** | Abre cuentas o crea, con un clic, dos cuentas de ejemplo con historial. Cada una es una tarjeta que se inclina bajo el puntero. |
| 💸 **Movimientos** | Depósito, retiro y transferencia, con validación de dominio y estados de carga y de error. |
| 📒 **Extracto en partida doble** | Cada movimiento registra asientos balanceados (`Σ = 0`) y alimenta el extracto agrupado por día, paginado por cursor. |
| 🔁 **Reenvío** | Reenvía la última operación con la misma `Idempotency-Key`: la API devuelve la primera respuesta (`Idempotent-Replayed: true`) y el saldo no cambia. |
| 🏁 **Carrera** | Lanza dos retiros del saldo completo al mismo instante: `FOR UPDATE` deja pasar uno y devuelve `409 insufficient_funds` para el segundo. |
| 🔎 **Por dentro** | Cada petición de la página, con método HTTP, ruta, status, tiempo y clave de idempotencia. |
| 📐 **Docs de ingeniería** | [`/ledgerly/docs`](https://lab.esdras.tech/ledgerly/docs): los cuatro anillos, un depósito paso a paso, SOLID con archivos reales, el stack y cómo escalaría. |
| 🌐 **Tres idiomas** | Inglés, portugués de Brasil y español en la interfaz, errores, documentación y portadas en vivo. |

## 🛡️ Por qué importan estas garantías

- **Centavos enteros (`Money`)**: La coma flotante no representa `0,10` con exactitud y acumula errores de redondeo. Todo importe viaja y se guarda como entero en centavos desde la base hasta la pantalla.
- **Libro mayor de partida doble**: Toda escritura guarda partidas balanceadas en `journal_entries` y `postings`, verificadas al hacer commit por un trigger en PostgreSQL.
- **Locks sin deadlocks**: Retiros y transferencias bloquean las cuentas con `SELECT ... FOR UPDATE`, ordenando los UUIDs siempre igual en las transferencias.
- **Un solo origen**: El navegador llama directo a `/ledgerly/api/*` en `lab.esdras.tech`, sin CORS ni preflights extra.
- **OpenAPI como fuente única**: La API exporta `openapi.json` y el front end genera tipos TypeScript y límites de validación a partir de él (`pnpm gen:api`).

## 🧱 Cómo encajan las piezas

```mermaid
flowchart LR
  B[Navegador] -->|/ledgerly/*| L[lab.esdras.tech<br/>proxy Next.js]
  L -->|/ledgerly/api/*| A[FastAPI<br/>Vercel Function · gru1]
  L -->|/ledgerly/*| W[Nuxt 4<br/>Vercel · gru1]
  A -->|SQLAlchemy + psycopg| D[(PostgreSQL 17<br/>Neon · São Paulo)]
```

Dentro de la API, las dependencias apuntan solo hacia dentro entre cuatro anillos (`domain -> application <- infrastructure / interfaces/http`):

```mermaid
flowchart LR
  H[interfaces/http<br/>FastAPI · SVG · OpenAPI] --> AP[application<br/>casos de uso · puertos]
  I[infrastructure<br/>SQLAlchemy · sondas] --> AP
  AP --> D[domain<br/>Money · Account · JournalEntry]
```

Más en [Arquitectura](docs/es/ARCHITECTURE.md) y [Decisiones](docs/es/DECISIONS.md).

<details>
<summary>Cómo funcionan la portada y los badges en vivo</summary>

La portada y los badges de estado de arriba se generan al momento desde FastAPI, sin JavaScript:

- Las rutas (`/svg/cover`, `/svg/badge/status`, `/svg/badge/invariants`) viven en `interfaces/http` con `include_in_schema=False`, así que no entran en `openapi.json` ni en los tipos generados del front end.
- Cada petición lanza un `SELECT 1` corto contra PostgreSQL con tope de `1.5s`. Si la base está despertando o caída, el SVG muestra estado de inicio o degradado sin colgar la carga.
- El dibujo es SVG puro animado con CSS `@keyframes` (respetando `prefers-reduced-motion`) y sin etiquetas `<script>`, así que el proxy `camo` de GitHub lo sirve sin recortes.
- Las respuestas llevan `Content-Type: image/svg+xml; charset=utf-8`, `X-Content-Type-Options: nosniff` y caché de 30 segundos (`Cache-Control: public, max-age=30, s-maxage=30, stale-while-revalidate=60`).

</details>

## 🛠️ Stack y calidad

| Capa | Tecnología y controles |
|---|---|
| **Front end** | Nuxt 4, Vue 3, TypeScript, ESLint, `vue-tsc`, Vitest, Unicorn Studio (fondo WebGL) |
| **API** | Python 3.12, FastAPI, Pydantic, SQLAlchemy 2.0, Alembic, Ruff, pytest (unitarios + integración con Postgres real) |
| **Base de datos** | PostgreSQL 17 (Neon en producción, Docker Compose en local) |
| **Contrato** | `scripts.export_openapi` → `openapi.json` → `pnpm gen:api` (`app/types/`) |
| **CI y seguridad** | Gate único `ci-ok` con filtro de rutas, Actions fijadas por SHA, `permissions` mínimas, Dependabot v2 y `SECURITY.md` |
| **Hosting** | Vercel (Web + API Function en `gru1`), servidos en `lab.esdras.tech/ledgerly` |

## 📁 Estructura

```text
ledgerly/
├─ apps/
│  ├─ api/                FastAPI en Clean Architecture de 4 anillos (apps/api/README.md)
│  └─ web/                Nuxt 4 por feature (apps/web/README.md)
├─ docs/
│  ├─ en/ pt-BR/ es/      Arquitectura, Decisiones y Principios de Ingeniería
│  ├─ DEPLOY.md           Vercel, Neon y proxy de lab.esdras.tech
│  └─ ROADMAP.md          Lo que está listo y lo que viene
├─ .github/
│  ├─ workflows/          ci.yml (gate ci-ok) + reutilizables api.yml y web.yml
│  └─ dependabot.yml      Actualizaciones semanales agrupadas por ecosistema
├─ docker-compose.yml     PostgreSQL 17 local (+ contenedor opcional de la API)
├─ Makefile               Tareas comunes (`make help`)
└─ SECURITY.md            Política de reporte privado de vulnerabilidades
```

## 🚀 Correr en local

Requisitos: [uv](https://docs.astral.sh/uv/), Node.js 24 (22+), `pnpm` y Docker.

```bash
make install        # dependencias de API y Web
cp apps/api/.env.example apps/api/.env
make db             # sube PostgreSQL 17 en el puerto 5432
make migrate        # aplica las migraciones de Alembic
make dev-api        # API en http://localhost:8000/ledgerly/api/docs
make dev-web        # front end en http://localhost:3000/ledgerly/
```

`make check` corre todo lo que corre el CI. Después de cambiar una ruta, esquema o límite de la API, corre `make openapi` para actualizar `openapi.json` y `apps/web/app/types/`.

## 📚 Documentación conectada

| Documento | Contenido |
|---|---|
| [README de la API](apps/api/README.md) | Endpoints (incluyendo rutas SVG), comandos, 4 anillos y variables |
| [README del Web](apps/web/README.md) | Estructura por feature, i18n, tipos generados, tipografía y motion |
| [Arquitectura](docs/es/ARCHITECTURE.md) | Los cuatro anillos, un retiro paso a paso, forma del error, pooling serverless |
| [Decisiones](docs/es/DECISIONS.md) | Centavos enteros, bloqueo de fila, idempotencia, partida doble |
| [Principios de ingeniería](docs/es/ENGINEERING-PRINCIPLES.md) | SSOT, DRY, KISS, YAGNI, SOLID con archivos reales y escala |
| [Guía de Deploy](docs/DEPLOY.md) | Producción en Neon, Vercel y proxy `lab.esdras.tech` (en inglés) |
| [Roadmap](docs/ROADMAP.md) | Lo que está listo y lo que viene (en inglés) |

## 📄 Licencia y seguridad

- **Licencia:** [MIT](LICENSE) · Hecho por [Guilherme Esdras](https://developer.esdras.tech)
- **Seguridad:** Reporta vulnerabilidades de forma privada mediante [GitHub Security Advisories](SECURITY.md).

---

<p align="center">
  <a href="apps/api/README.md">Siguiente: README de la API →</a> ·
  <a href="docs/es/ARCHITECTURE.md">Arquitectura</a> ·
  <a href="#top">↑ Volver arriba</a>
</p>
