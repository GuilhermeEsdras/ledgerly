<a id="top"></a>

# Decisiones

[← Arquitectura](ARCHITECTURE.md) · [English](../en/DECISIONS.md) · [Português (Brasil)](../pt-BR/DECISIONS.md) · **Español** · [Principios →](ENGINEERING-PRINCIPLES.md)

Registros breves de las principales decisiones técnicas: el contexto, la decisión y lo que se
cede a cambio. Los comentarios del código apuntan aquí por número (por ejemplo
`docs/en/DECISIONS.md #2`), así que los números nunca cambian.

## 1. El dinero se guarda en centavos enteros

**Estado:** hecho

- **Contexto:** los números de coma flotante no representan con exactitud la mayoría de los
  montos decimales (`0.1 + 0.2 != 0.3`), y los errores de redondeo se acumulan.
- **Decisión:** todo monto es un número entero de centavos, en la base, en la API y en el front
  end. El dominio lo envuelve en `Money` (`apps/api/app/domain/money.py`), un valor inmutable que
  rechaza floats, booleanos y negativos. El formato "US$ 123.45" solo aparece al mostrarlo; el
  front end interpreta lo que se escribe con aritmética de texto, nunca `parseFloat`. Cada
  operación tiene un tope de US$ 1.000.000,00 (`MAX_OPERATION_CENTS`).
- **A cambio:** una moneda por cuenta, con decimales fijos. Varias monedas exigirían una columna de
  moneda y precisión por moneda.

## 2. Los saldos cambian con bloqueo de fila dentro de una transacción

**Estado:** hecho

- **Contexto:** dos retiros sobre la misma cuenta al mismo tiempo pueden leer "saldo = 100" y
  pasar ambos, dejando el saldo en negativo.
- **Decisión:** retiros y transferencias corren en una transacción que primero bloquea la fila de
  la cuenta (`SELECT ... FOR UPDATE`), luego deja que el dominio revise el saldo, escribe la línea
  del extracto y actualiza el saldo. Una restricción `CHECK (balance_cents >= 0)` es la última
  línea de defensa.
- **Transferencias:** las dos cuentas se bloquean en un orden fijo (por id), así que dos
  transferencias opuestas no quedan en deadlock esperándose.
- **Prueba:** `apps/api/tests/integration/test_concurrency.py` lanza peticiones simultáneas desde
  hilos separados. Sin el bloqueo, dos retiros del saldo completo pasan.
- **A cambio:** las escrituras concurrentes sobre la misma cuenta se serializan. Ese es el
  objetivo; las escrituras sobre cuentas distintas siguen en paralelo.

## 3. Las escrituras son idempotentes (cabecera `Idempotency-Key`)

**Estado:** hecho

- **Contexto:** los clientes reintentan. Un timeout después de que el servidor procesó un depósito,
  seguido de un reintento, no puede depositar dos veces.
- **Decisión:** los endpoints de escritura aceptan la cabecera `Idempotency-Key`. La clave se
  guarda en su propia tabla (clave primaria) con el endpoint, un hash de la petición y la
  respuesta, en la misma transacción que la operación (`apps/api/app/application/idempotency.py`).
  Si la clave llega otra vez, la API devuelve la respuesta guardada con `Idempotent-Replayed: true`.
- **Detalles:**
  - Misma clave con otro cuerpo u otro endpoint: `422 idempotency_key_reused`.
  - Dos peticiones con la misma clave a la vez: el segundo insert choca con la clave primaria,
    deshace toda su operación y devuelve la respuesta de la primera.
  - Los errores no se guardan. Un retiro rechazado por falta de saldo puede reintentarse con la
    misma clave después de un depósito. El front end conserva la clave hasta que la operación
    sale bien o el formulario cambia.
- **A cambio:** el cliente debe generar una clave por operación lógica (basta un UUID) y la tabla
  crece; borrar claves después de un día está en el roadmap.

## 4. Un solo origen para front end y API

**Estado:** hecho

- **Contexto:** front end y API son proyectos separados en Vercel.
- **Decisión:** el lab reenvía `lab.esdras.tech/ledgerly/*` al front end y `/ledgerly/api/*` a la
  API. La propia API sirve sus rutas bajo `/ledgerly/api`, así que la ruta es la misma en local,
  por el proxy y en producción.
- **A cambio:** un salto más en las peticiones del navegador. A cambio: sin CORS, un dominio para
  varios proyectos, y cada proyecto sigue desplegándose por su cuenta.
- **Además:** el front end puede reenviar `/ledgerly/api/*` por sí mismo (una route rule de Nitro,
  activada por `LEDGERLY_API_ORIGIN` en el build), así que su dirección propia en Vercel funciona
  sin el lab.

## 5. Acceso a la base pensado para serverless

**Estado:** hecho

- **Contexto:** las instancias serverless van y vienen; un pool por instancia puede agotar las
  conexiones de la base.
- **Decisión:** `NullPool` en SQLAlchemy y la cadena de conexión con pooling de Neon (PgBouncer),
  con los prepared statements automáticos apagados.
- **A cambio:** se abre una conexión por petición. Aceptable a esta escala; un servidor de larga
  duración usaría un pool normal.

## 6. Monorepo sin herramienta de monorepo

**Estado:** hecho

- **Contexto:** dos apps, una en Python y otra en TypeScript.
- **Decisión:** un repositorio (`apps/api`, `apps/web`), un `Makefile` para las tareas comunes y un
  workflow de CI por app, filtrado por ruta. Sin Turborepo ni workspaces.
- **A cambio:** sin caché compartida de tareas. Con dos apps y pipelines rápidos, una herramienta
  de monorepo agregaría más configuración de la que ahorra.

## 7. El id de la cuenta es el enlace de acceso, por ahora

**Estado:** hecho (hasta que exista inicio de sesión)

- **Contexto:** una demo pública tiene que poder usarse sin crear un login antes.
- **Decisión:** los ids de cuenta son UUID aleatorios y no hay autenticación. Conocer el id basta
  para usar la cuenta, como un enlace no listado. El navegador recuerda las cuentas que abrió
  (`localStorage`, clave `ledgerly_accounts`).
- **A cambio:** sirve para dinero de demostración, no para dinero real. El inicio de sesión está en
  el roadmap; los casos de uso ya reciben el id de la cuenta, así que la autenticación será una
  comprobación en la capa HTTP.

## 8. Tres idiomas sin librería de i18n

**Estado:** hecho (el español llegó en la 0.2)

- **Contexto:** la interfaz necesita inglés, portugués de Brasil y español, renderizados en el
  servidor sin mostrar por un instante el idioma equivocado.
- **Decisión:** catálogos tipados (`app/locales/en.ts`, `pt-BR.ts`, `es.ts`) y un composable
  `useI18n()` pequeño. La primera visita se muestra en inglés. El servidor recupera la
  elección guardada con el selector. Los montos en dólares estadounidenses se muestran con
  el formato numérico del idioma elegido.
- **A cambio:** sin reglas de plural ni carga diferida. A cambio: ninguna dependencia, y TypeScript
  rompe el build cuando a un catálogo le falta una clave. Los mensajes de error deben cubrir todos
  los códigos de la API (`satisfies Record<ApiErrorCode, string>`), y un test revisa los
  marcadores.

## 9. Clean Architecture en la API

**Estado:** hecho (0.2)

- **Contexto:** la versión 0.1 tenía routers → services → repositories, con services que importaban
  SQLAlchemy y errores que conocían su status HTTP. Probar una regla exigía base de datos, y llevar
  una regla a una CLI o a un worker arrastraba FastAPI.
- **Decisión:** cuatro anillos (`domain`, `application`, `infrastructure`, `interfaces/http`) con
  dependencias que solo apuntan hacia dentro. Los puertos son `typing.Protocol`; una unit of work
  se encarga de commit y rollback; los status HTTP viven en un solo mapa. Detalles en
  [Arquitectura](ARCHITECTURE.md).
- **Cómo se hizo:** en cinco commits, con los 75 tests en verde después de cada uno. El esquema de
  la base no cambió (`alembic check` no reporta diferencias), así que producción no necesitó
  migración.
- **A cambio:** más archivos y un paso de mapeo entre filas y objetos de dominio. A cambio, las
  reglas corren en microsegundos en tests unitarios con fakes, y cada anillo cambia por su cuenta.

## 10. Límites y códigos de error salen del esquema de la API

**Estado:** hecho (0.2)

- **Contexto:** el front end repetía `60`, `140`, el tope de monto y la lista de códigos de error a
  mano. Un cambio en la API se desalinearía en silencio.
- **Decisión:** las constantes del dominio alimentan los esquemas Pydantic, los esquemas generan
  `openapi.json`, y `pnpm gen:api` escribe `app/types/api.ts` y `app/types/api-contract.ts`
  (`API_LIMITS`, `API_ERROR_CODES`). El CI falla si los archivos generados están desactualizados.
- **A cambio:** un archivo generado más. A cambio, cada límite tiene exactamente una fuente.

## 11. Leer varias cuentas en una petición

**Estado:** hecho (0.2)

- **Contexto:** la página de inicio pedía un saldo por tarjeta de cuenta guardada: N peticiones
  para N tarjetas.
- **Decisión:** `GET /accounts?ids=a&ids=b` devuelve las cuentas que encuentra, en el orden pedido,
  hasta 50 ids, ignorando repetidos. Los ids inexistentes quedan fuera, así que la tarjeta muestra
  "no encontrada" sin error para toda la lista.
- **A cambio:** un endpoint más. A cambio, un viaje de ida y vuelta y una consulta.

## 12. Lo visual pesado solo cuando el dispositivo lo aguanta

**Estado:** hecho (0.2)

- **Contexto:** la página tiene un fondo WebGL, tilt 3D en las tarjetas y una franja de tecnologías
  en movimiento. Nada de eso puede costarle a quien usa un teléfono lento, ahorro de datos o
  movimiento reducido.
- **Decisión:** el runtime WebGL está fijado (v1.4.29) y solo se descarga con movimiento permitido,
  Save-Data apagado y WebGL disponible; se rinde tras 10 s o una pérdida de contexto y el cielo
  estático se queda. El tilt se apaga con punteros imprecisos (táctiles). Las animaciones usan solo
  `transform` y `opacity`, con las mismas curvas y duraciones de la identidad de Esdras Tech.
- **A cambio:** quien prefiere movimiento reducido ve una página más tranquila. Ese es el objetivo.

## 13. Protecciones para una demo pública sin inicio de sesión

**Estado:** hecho (0.3)

- **Contexto:** cualquiera puede escribir en la demo publicada. La base está en el plan gratuito
  de Neon (100 horas de cómputo al mes, 1 GB) y la API en Vercel Hobby (1 millón de llamadas a
  funciones al mes, compartidas con otros sitios). Un abuso no genera cobros, pero puede dejar
  fuera de línea la demo o toda la cuenta de Vercel.
- **Decisión:** tres capas. Una regla del Firewall de Vercel limita `/ledgerly/api` a 60
  peticiones por minuto por IP antes de que corra ninguna función. La API rechaza escrituras
  nuevas con `429 write_limit_reached` después de `MAX_WRITES_PER_HOUR` (1000 por defecto) cuentas
  y movimientos en la última hora, sumando a todos los visitantes; el reenvío de una
  Idempotency-Key sigue respondiéndose. Un Vercel Cron llama a `/maintenance/purge` una vez al día
  y borra las cuentas con más de `DEMO_RETENTION_HOURS` (48), toda cuenta que movió dinero con una
  de ellas (para que ningún extracto quede con media transferencia) y las claves de idempotencia
  antiguas. La ruta exige `CRON_SECRET` y no aparece en el esquema OpenAPI.
- **A cambio:** el tope es global, así que un abusador puede pausar las escrituras de todos por
  hasta una hora; la regla por IP lo dificulta. Contar y escribir no es atómico, así que el tope
  puede pasarse por unas filas. Los datos viven como máximo 48 horas, como avisa la página de
  inicio. El inicio de sesión (roadmap) es lo que cambiaría el tope global por uno por usuario.

## 14. Libro diario de partida doble detrás de los saldos

**Estado:** hecho (0.4)

- **Contexto:** cada cuenta guardaba su saldo y una línea de extracto por movimiento. Nada los
  vinculaba, y nada probaba que el dinero solo se movía, sin crearse ni perderse.
- **Decisión:** cada escritura registra también un asiento con dos partidas que suman cero
  (`journal_entries`, `postings`). El dinero que entra o sale del sistema se asienta contra el
  mundo exterior, una partida sin cuenta. Un constraint trigger diferido verifica la suma de
  cada asiento en el commit, así que ni un SQL que salte el dominio guarda un asiento
  desbalanceado. `/maintenance/reconcile` (con `CRON_SECRET`) lista las cuentas cuyo saldo
  difiere de la suma de sus partidas. La migración reconstruye el diario desde las líneas
  existentes.
- **Concesión:** el saldo guardado sigue siendo la fuente de las lecturas y de la regla
  `CHECK >= 0`; es una proyección del diario mantenida en la misma transacción, no un cálculo
  en cada lectura. Cada escritura inserta dos filas más. El contrato de la API no cambia.

---

<p align="center">
  <a href="ARCHITECTURE.md">← Anterior: Arquitectura</a> ·
  <a href="ENGINEERING-PRINCIPLES.md">Siguiente: Principios →</a> ·
  <a href="#top">↑ Volver arriba</a>
</p>
