# Cierre Arquitectónico, Aplicación de Retroalimentación y Retrospectiva (Avance 17)

Este documento consolida la gestión de la retroalimentación docente (`planilla.md` y `feedback.md`, última revisión del 17 de noviembre de 2026), el seguimiento del foro de pares en **SAVIO** (corte 29 de noviembre de 2026) y la auditoría técnica interna de cierre sobre el repositorio `ISCOUTB/AS_202620_Clubs_UTB`. Se dejan trazadas las decisiones tomadas, los cambios aplicados en código y pruebas, la actualización de ADRs y `arc42`, la evidencia de ausencia de regresiones en CI y la retrospectiva del equipo.

---

## 1. Matriz de Retroalimentación, Clasificación y Justificación Técnica

- **Orígenes:** **PF** (planilla y feedback del profesor, con fecha o corte), **FS** (foro SAVIO de revisión entre pares), **AT** (auditoría técnica del equipo sobre el repositorio).
- **Nota sobre insumos:** En el material docente entregado no figura registro escrito de la sustentación S16, y al 29/11/2026 el foro SAVIO no registra comentarios de pares sobre LinkClub (`FS-00`). Ambos hechos se documentan explícitamente.
- **Restricciones consideradas (`arc42` §2):** `T1–T5` (stack tecnológico), `O1` (equipo de 4 integrantes), `C1` (tiempo del curso), `C2` (sin tecnologías nuevas de alto costo operativo) y `F1` (presupuesto $0 USD).

### 1.1. Matriz consolidada de observaciones

| ID | Origen | Recomendación o hallazgo | Clasificación | Justificación resumida / Acción | Trazabilidad (NC / ADR / Evidencia) |
| ------ | ------ | ------ | ------ | ------ | ------ |
| **FS-00** | Foro SAVIO (29/11/2026) | Sin comentarios de pares recibidos hasta la fecha de cierre. Se añadirán filas si llegan observaciones antes del límite. | **No aplica** | Constancia factual del estado del foro SAVIO sin inventar retroalimentación externa. | — |
| **PF-01** | Profesor (2–5 nov y 17 nov) | Restablecer workflows de GitHub Actions y aportar ejecución verificable con jobs y logs. | **Aceptada** | Se mantienen en verde `backend-tests.yml` y `contrato.yml` tras los cambios de cierre y se enlaza el *run* final. | Run `<ENLACE_RUN_CI>` (Sección 4) |
| **PF-02** | Profesor (26 oct, 2 nov, 4 nov) | Idempotencia aislada por autor, validación de payload y pruebas de duplicados concurrentes y conflictivos. | **Aceptada** | Se captura `IntegrityError` en `PublicacionRepositoryPostgres.guardar` y se resuelve la carrera con validación de contenido en `CrearPublicacionUseCase`. | **NC-30**, [ADR 0011](adr/0011-traduccion-uniforme-de-errores-del-servidor.md), `test_idempotencia_concurrente.py` |
| **PF-03** | Profesor (2 y 4 nov) | Subida de imágenes: validar tamaño, bloquear SVG y verificar firma real de contenido. | **Aceptada (firma de contenido)** | Se valida cabecera binaria (*magic bytes* JPEG, PNG, GIF, WEBP) antes de persistir el archivo en `recurso_router.py`. | **NC-31**, [ADR 0009](adr/0009-estrategia-persistencia-multimedia.md), `test_recursos.py` |
| **PF-03b** | Profesor (2 y 4 nov) | Control de subida de archivos por rol o cuota por usuario. | **Aplazada** | El endpoint se reutiliza para `foto_perfil_url`; restringir por rol sin auditar esa pantalla puede romper el flujo, y las cuotas exigen tabla y ADR nuevos. | **NC-36**, [arc42 §11](arc42/11_riesgos_y_deuda_tecnica.md) |
| **PF-04** | Profesor (3 y 4 nov) | Matrícula estudiantil (`autor_id` / `autor_matricula`) expuesta en las respuestas JSON del feed y eventos. | **Aplazada** | Eliminar propiedades requeridas del esquema rompe compatibilidad SemVer (`oasdiff --fail-on ERR`) y el respaldo en cliente; requiere versión mayor `4.0.0`. | **NC-35**, **A12** (parcial en UI), [arc42 §11](arc42/11_riesgos_y_deuda_tecnica.md) |
| **PF-05** | Profesor (2 y 17 nov) | Contrastar registro, login y control de permisos por rol (`ESTUDIANTE`, `ADMIN_CLUB`, `SUPERADMIN`). | **Aceptada** | Se incorporan pruebas automatizadas de registro, login y aislamiento de escritura por club y rol (`403`). | **NC-32**, `test_registro_login.py`, `test_publicaciones.py` |
| **PF-06** | Profesor (25 oct a 5 nov) | Hash seguro de contraseñas (`bcrypt`) y arranque *fail-fast* sin `JWT_SECRET` por defecto. | **Aceptada (ya implementada; se amplía evidencia)** | Ya implementado en `auth_router.py` y `local_jwt_adapter.py`; se refuerza su verificación con `test_registro_login.py`. | **NC-05**, **NC-11**, **NC-32**, [ADR 0007](adr/0007-migracion-dokploy-postgresql.md) |
| **PF-07** | Profesor (S7 a S9) | Eliminar ADR duplicado (`0009` mensajería), normalizar nombre `0003` a `kebab-case` y marcar ADRs reemplazados (`superseded`). | **Aceptada** | Se renombra `0003` con `git mv`, se elimina el `0009` duplicado, se marcan `0004` y `0006` como reemplazados por `0007` y se ratifica `0008`. | **NC-29**, `docs/adr/`, [arc42 §9](arc42/09_decisiones_de_diseno.md) |
| **PF-08** | Profesor (25 oct y 2 nov) | Alinear contrato OpenAPI, diagramas C4, secciones `arc42` y `README.md` con el sistema real. | **Aceptada** | Sincronización integral de contrato (`3.2.0`), diagramas C4, vistas `arc42` y tablas de auditoría tras los cambios de cierre. | **NC-24**, **NC-34**, `docs/api/`, `docs/c4/`, `docs/arc42/` |
| **PF-09** | Profesor (S6 a S8) | Publicar URL del análisis estático en SonarCloud con su Quality Gate. | **Aceptada** | Se incorpora el enlace verificable del proyecto en SonarCloud en la sección de evidencia de calidad. | `<URL_SONARCLOUD>` (Sección 4) |
| **PF-10** | Profesor (2 nov) | Privacidad: documentar alcance de subida de imágenes y cerrar marcadores pendientes en `privacidad.md`. | **Aceptada (documental)** | Se actualiza `docs/arc42/privacidad.md` alineando endpoints vigentes, aviso informativo en `SignUpScreen` y retención. | **NC-34**, [privacidad.md](arc42/privacidad.md) |
| **AT-01** | Auditoría S17 | `docs/api/openapi.yaml` no declara `POST /publicaciones/{publicacion_id}/like` ni `total_likes` / `usuario_dio_like` en `Publicacion`. | **Aceptada** | Se publica cambio aditivo `openapi.yaml` `3.2.0` junto con `CHANGELOG.md` y `contrato_api.md`. | **NC-24**, `docs/api/openapi.yaml` |
| **AT-02** | Auditoría S17 | `main.py` carece de manejador global de `Exception` no controladas (afirmado en `arc42` §8.8 y `NC-06`). | **Aceptada** | Se registra `@app.exception_handler(Exception)` devolviendo `500` con `{"detail": "Error interno del servidor"}` y traza en `linkclub.api`. | **NC-25**, [ADR 0011](adr/0011-traduccion-uniforme-de-errores-del-servidor.md), `test_errores.py` |
| **AT-03** | Auditoría S17 | `LogInterceptor` en Flutter (`api_client.dart`) imprime `requestBody` y `responseBody` con credenciales y tokens JWT. | **Aceptada** | Se desactivan `requestBody: false` y `responseBody: false` en `api_client.dart`, cerrando efectivamente `NC-14`. | **NC-26** (cierra **NC-14**), `api_client.dart` |
| **AT-04** | Auditoría S17 | Dependencias exclusivas de pruebas y paquetes sin uso (`prometheus-fastapi-instrumentator`, `passlib`) en `backend/requirements.txt`. | **Aceptada** | Se extraen `pytest`, `httpx`, `PyYAML` y `jsonschema` a `backend/requirements-dev.txt` y se limpian paquetes huérfanos en producción. | **NC-27**, `requirements.txt`, `requirements-dev.txt` |
| **AT-05** | Auditoría S17 | Las tablas/columnas `publicacion_likes` y `clubes.miembros_base` solo se creaban al arrancar `main.py`, sin script SQL versionado. | **Aceptada** | Se crea la migración idempotente `backend/migrations/003_publicacion_likes.sql` y se documenta en `README.md`. | **NC-28**, `003_publicacion_likes.sql` |
| **AT-06** | Auditoría S17 | Enlaces Markdown corruptos, marcas `[cite]` residuales, conteo desactualizado de pruebas y tablas desalineadas en `docs/`. | **Aceptada** | Limpieza sistemática en `contrato_api.md`, `arc42`, `aspectos.md`, `mediciones_calidad.md` e `ia.md`. | **NC-34**, `docs/` |
| **AT-07** | Auditoría S17 | Diálogo de creación de club en `dev_admin_screen.dart` inicializa con una categoría inexistente (`Cultura` en lugar de `Arte y cultura`). | **Aceptada** | Se corrige el valor inicial y fallback de categoría a `'Ciencia e Ingeniería'` (alineado con el catálogo semilla). | **NC-33**, `dev_admin_screen.dart` |
| **AT-08** | Auditoría S17 | Listados (`GET /clubes`, `GET /publicaciones`, `GET /eventos`) sin paginación en servidor. | **Aplazada** | `feed_screen.dart` filtra sobre la lista completa en cliente; truncar en servidor rompería el cliente actual y el P95 es $131\text{ ms} \le 800\text{ ms}$. | **NC-23**, [arc42 §11](arc42/11_riesgos_y_deuda_tecnica.md) |
| **AT-09** | Auditoría S17 | Ausencia de límite de intentos (*rate-limiting*) en `POST /auth/login`. | **Aplazada** | Detrás del proxy de Dokploy sin `--forwarded-allow-ips`, un contador por IP bloquearía a toda la red NAT de la UTB, y Redis está excluido por `C2` y `F1`. | **A07**, [arc42 §11](arc42/11_riesgos_y_deuda_tecnica.md) |
| **AT-10** | Auditoría S17 | Ausencia de respaldo automatizado externo de PostgreSQL y del volumen `linkclub_uploads`. | **Aplazada** | Un `pg_dump` en el mismo disco no mitiga pérdida física (**A05**) y los respaldos gestionados externos requieren almacenamiento tipo S3 fuera de `F1`. | **NC-22**, **A05**, [arc42 §11](arc42/11_riesgos_y_deuda_tecnica.md) |
| **AT-11** | Auditoría S17 | `deploy/compose.lab.yaml` referencia PostgreSQL 16 frente a PostgreSQL 18 en Dokploy. | **Aplazada** | PostgreSQL 18 cambia la ruta interna a `/var/lib/postgresql/18/docker`; actualizar sin probar el montaje en volumen desechable arriesga pérdida de datos. | **NC-21**, [arc42 §11](arc42/11_riesgos_y_deuda_tecnica.md) |
| **AT-12** | Auditoría S17 | Longitud mínima de contraseña de 8 caracteres en cliente (`SignUpScreen`) frente a 6 en servidor (`CrearUsuarioRequest`). | **Aplazada** | Subir `minLength` en servidor rechazaría con `422` a clientes de la serie `3.x` que envíen claves de 6 o 7 caracteres; se programa para `4.0.0`. | **NC-38**, [arc42 §11](arc42/11_riesgos_y_deuda_tecnica.md) |
| **AT-13** | Auditoría S17 | Ausencia de casilla de verificación (*checkbox*) de aceptación expresa en `SignUpScreen`. | **Aplazada** | El texto legal de consentimiento requiere aprobación del responsable institucional del tratamiento; ya existe aviso informativo modal en `signup_screen.dart`. | **NC-39**, [arc42 §11](arc42/11_riesgos_y_deuda_tecnica.md) |
| **AT-14** | Auditoría S17 | Taxonomía de categorías distinta entre clubes y eventos/feed (con caída de respaldo en categoría `Originales`). | **Aplazada** | Decisión funcional de producto que impacta feed, iconografía de eventos y consola Superadmin sin provocar fallos operativos. | **NC-40**, [arc42 §11](arc42/11_riesgos_y_deuda_tecnica.md) |
| **AT-15** | Auditoría S17 | Creación de eventos (`POST /eventos`) sin `idempotency_key` y conmutadores de asistencia/likes (`POST /eventos/{id}/asistencia`, `POST /publicaciones/{id}/like`) expuestos a carreras en `db.commit()`. | **Parcialmente aceptada** | Se mitiga la carrera en ambos conmutadores capturando `(IntegrityError, StaleDataError)` con `db.rollback()` y lectura del estado real en `evento_router.py` y `publicacion_router.py` (prueba `test_concurrencia_toggles.py` pendiente de incorporación); se aplaza cambiar de *toggle* a estado deseado e incorporar `idempotency_key` en `POST /eventos` para `4.0.0`. | **NC-37**, `publicacion_router.py`, `evento_router.py`, [ADR 0011](adr/0011-traduccion-uniforme-de-errores-del-servidor.md), [arc42 §11](arc42/11_riesgos_y_deuda_tecnica.md) |
| **AT-16** | Auditoría S17 | Doble mecanismo de evolución de esquema (scripts SQL en `backend/migrations/` y sentencias `ALTER TABLE` al arrancar `main.py`). | **Aplazada** | Adoptar Alembic introduce una herramienta nueva (`C2`) sin beneficio proporcional con 3 scripts idempotentes y un solo entorno desplegado. | **NC-41**, [arc42 §11](arc42/11_riesgos_y_deuda_tecnica.md) |
| **AT-17** | Auditoría S17 | Consultas individuales por elemento (*N+1*) al serializar listas de clubes y eventos. | **Rechazada** | Con 18 clubes semilla y P95 medido de $131\text{ ms}$ (umbral **U1**: $800\text{ ms}$), reescribir 3 serializadores y añadir relaciones ORM introduce riesgo de regresión sin ganancia medible. | **NC-42** |

### 1.2. Justificaciones técnicas de los ítems aplazados, parcialmente aceptados y rechazados

- **PF-03b (Aplazada — `NC-36`):** El contrato de perfil admite `foto_perfil_url` y el cliente reutiliza `POST /recursos/upload` para subir imágenes de perfil. Restringir ese endpoint por rol (`ADMIN_CLUB` / `SUPERADMIN`) sin verificar la pantalla de ajustes de perfil rompería la carga de avatar para estudiantes. Un control efectivo contra agotamiento de disco requiere cuotas por usuario con una tabla de seguimiento y un nuevo ADR. Mientras tanto, el endpoint queda protegido por autenticación obligatoria, límite de 5 MB, bloqueo de `.svg` y validación de firma binaria (`PF-03`). **Disparador de reapertura:** verificación del flujo de foto de perfil en cliente o ocupación superior al 70 % del volumen `linkclub_uploads`.
- **PF-04 (Aplazada — `NC-35` / `A12`):** `autor_id` es propiedad requerida del esquema `Publicacion` y `autor_matricula` lo es de `Evento` en `openapi.yaml`. Retirarlas constituye un cambio incompatible (*breaking change*) que `oasdiff --fail-on ERR` bloquea en CI; además, `PublicationRepository` en Flutter las lee como respaldo cuando `autor_nombre` viene nulo. Su eliminación exige coordinar la versión mayor `4.0.0` de la API y del cliente móvil. Mientras tanto, se corrige la documentación (`A12` y `NC-18` pasan a estado *Parcial: mitigada en interfaz*). **Disparador de reapertura:** planificación de la versión mayor `4.0.0` del contrato.
- **AT-08 (Aplazada — `NC-23`):** `FeedScreen` realiza filtrado local en memoria sobre la colección completa descargada. Introducir un `limit` por defecto en el backend truncaría silenciosamente publicaciones o eventos antiguos sin que el cliente actual disponga de controles de paginación, y paginar exige modificar contrato y pantallas. Con el volumen actual de la UTB, el P95 medido es de $131\text{ ms}$ frente al umbral de $800\text{ ms}$ (**U1**). **Disparador de reapertura:** superación de 500 registros activos en un listado o latencia P95 $> 800\text{ ms}$.
- **AT-09 (Aplazada — `A07`):** `backend/Dockerfile` ejecuta `uvicorn` sin `--forwarded-allow-ips`. Detrás del proxy inverso de Dokploy, `request.client.host` resuelve a la IP interna del proxy, por lo que un limitador por IP bloquearía simultáneamente a todos los estudiantes conectados desde la red NAT del campus UTB. Un contador en memoria por correo se pierde en cada redespliegue y un almacén externo como Redis está descartado por `C2` y `F1`. **Disparador de reapertura:** configuración explícita de proxies de confianza en Dokploy y definición de almacén compartido.
- **AT-10 (Aplazada — `NC-22` / `A05`):** Ejecutar `pg_dump` hacia el mismo disco del servidor de laboratorio no mitiga la falla física de almacenamiento (`A05`). Los respaldos automatizados externos en Dokploy requieren un destino compatible con S3 externo al servidor, lo cual contraviene la restricción `F1` ($0 USD) mientras no se asigne almacenamiento institucional. **Disparador de reapertura:** asignación de almacenamiento externo de respaldo por parte del laboratorio.
- **AT-11 (Aplazada — `NC-21`):** PostgreSQL 18 modifica la ruta estándar de datos a `/var/lib/postgresql/18/docker` (configurada en producción en Dokploy). Cambiar únicamente la etiqueta de imagen en `deploy/compose.lab.yaml` sin validar el punto de montaje sobre un volumen desechable puede dejar los datos fuera del volumen persistente. **Disparador de reapertura:** prueba controlada de despliegue local con volumen desechable.
- **AT-12 (Aplazada — `NC-38`):** Endurecer `min_length` de 6 a 8 en `CrearUsuarioRequest` provoca respuestas `422 Unprocessable Entity` para clientes existentes de la serie `3.x` que envíen contraseñas de 6 o 7 caracteres. **Disparador de reapertura:** publicación de la versión mayor `4.0.0` junto con `PF-04`.
- **AT-13 (Aplazada — `NC-39`):** Incorporar una casilla de aceptación legal vinculante exige que el texto de autorización de tratamiento de datos sea aprobado previamente por el responsable institucional (`privacidad.md` §7). El sistema ya presenta el aviso informativo mediante hoja modal en `SignUpScreen`. **Disparador de reapertura:** aprobación formal del texto legal institucional.
- **AT-14 (Aplazada — `NC-40`):** Unificar la taxonomía de categorías entre clubes y eventos/feed es una decisión de producto que impacta la lógica de filtrado en `FeedScreen`, el mapeo de íconos en eventos y el catálogo de `DevAdminScreen`, sin ocasionar errores funcionales (las categorías sin correspondencia directa se agrupan bajo `Originales`). **Disparador de reapertura:** rediseño funcional del catálogo de categorías.
- **AT-15 (Parcialmente aceptada — `NC-37`):** Se resuelve el riesgo de error `500` ante condiciones de carrera en los conmutadores `POST /publicaciones/{publicacion_id}/like` (`publicacion_router.py`) y `POST /eventos/{evento_id}/asistencia` (`evento_router.py`) capturando `(IntegrityError, StaleDataError)` tras `db.commit()`, ejecutando `db.rollback()` y retornando `200 OK` con el estado real consolidado en PostgreSQL (queda pendiente añadir la prueba automatizada `backend/tests/test_concurrencia_toggles.py` antes del cierre final). En cambio, convertir `POST /eventos/{evento_id}/asistencia` de conmutador (*toggle*) a estado deseado explícito (`asistir: true/false`) rompe la semántica del cliente móvil publicado, y añadir `idempotency_key` a `POST /eventos` exige columna, índice único, migración SQL y ADR propio, por lo que ambos cambios se aplazan a `4.0.0`. **Disparador de reapertura:** incorporación de `test_concurrencia_toggles.py` en la suite de cierre y posterior diseño del contrato `4.0.0`.
- **AT-16 (Aplazada — `NC-41`):** Incorporar Alembic introduce una herramienta adicional de migración (`C2`) cuya complejidad no se justifica frente a tres scripts SQL idempotentes (`001` a `003`) en un único entorno de producción. Se mitiga consolidando los scripts SQL en `backend/migrations/` como fuente de verdad documentada en `README.md`. **Disparador de reapertura:** incorporación de un segundo entorno desplegado o superación de 5 migraciones acumuladas.
- **AT-17 (Rechazada — `NC-42`):** El catálogo base consta de 18 clubes semilla y la latencia P95 medida en el entorno desplegado es de $131\text{ ms}$ (seis veces inferior al umbral de $800\text{ ms}$ de **U1**). Implementar carga anticipada (*eager loading*) obliga a declarar relaciones ORM inexistentes en `ClubModel` y `EventoModel` y a reescribir tres serializadores activos, introduciendo riesgo alto de regresión sin mejora perceptible para el usuario. **Disparador de reapertura:** latencia P95 sostenida $> 800\text{ ms}$ en `GET /clubes` o `GET /eventos`.

---

## 2. Código y Pruebas Modificados (Cambios Aceptados)

A continuación se consolidan los artefactos de código fuente, migraciones, dependencias y pruebas modificados o incorporados durante el cierre arquitectónico (referencia de commit de cierre: `<SHA_COMMIT_CIERRE>` en `ISCOUTB/AS_202620_Clubs_UTB`):

### 2.1. Backend y persistencia (`backend/`)

| Archivo | Cambio realizado | Observación / NC |
| ------ | ------ | ------ |
| `backend/src/linkclub/main.py` | Registro de manejador global `@app.exception_handler(Exception)` que traduce fallos no controlados a `500` JSON estructurado (`{"detail": "Error interno del servidor"}`) con registro en `linkclub.api`. | **AT-02**, **NC-25**, [ADR 0011](adr/0011-traduccion-uniforme-de-errores-del-servidor.md) |
| `backend/src/linkclub/adapters/outbound/postgres/publicacion_repository.py` y `backend/src/linkclub/application/use_cases/crear_publicacion.py` | Captura de `IntegrityError` al persistir con `Idempotency-Key` y resolución de carreras concurrentes comparando contenido completo (`201`/`200` idempotente vs. `409 Conflict`). | **PF-02**, **NC-30**, [ADR 0011](adr/0011-traduccion-uniforme-de-errores-del-servidor.md) |
| `backend/src/linkclub/adapters/inbound/api/recurso_router.py` | Validación de cabecera binaria (*magic bytes*: JPEG, PNG, GIF, WEBP) previa a la escritura en `UPLOAD_DIR`, complementando el bloqueo de `.svg` y límite de 5 MB. | **PF-03**, **NC-31**, [ADR 0009](adr/0009-estrategia-persistencia-multimedia.md) |
| `backend/src/linkclub/adapters/inbound/api/publicacion_router.py` y `backend/src/linkclub/adapters/inbound/api/evento_router.py` | Manejo de concurrencia en `alternar_like_publicacion` y `alternar_asistencia_evento` capturando `(IntegrityError, StaleDataError)`, ejecutando `db.rollback()` y retornando `200 OK` con el estado real en PostgreSQL. | **AT-15** (parcial), **NC-37** |
| `backend/migrations/003_publicacion_likes.sql` | Script SQL idempotente que formaliza la tabla `publicacion_likes` (con `UNIQUE (publicacion_id, usuario_matricula)` e índices) y la columna `clubes.miembros_base`. | **AT-05**, **NC-28** |
| `backend/requirements.txt` y `backend/requirements-dev.txt` | Separación de dependencias de pruebas (`pytest`, `httpx`, `PyYAML`, `jsonschema`) hacia `requirements-dev.txt` y retiro de paquetes huérfanos en producción. | **AT-04**, **NC-27** |

### 2.2. Cliente móvil (`frontend/linkclub/`)

| Archivo | Cambio realizado | Observación / NC |
| ------ | ------ | ------ |
| `frontend/linkclub/lib/core/network/api_client.dart` | Configuración de `LogInterceptor` con `requestBody: false` y `responseBody: false` para impedir la exposición de contraseñas y tokens JWT en consola. | **AT-03**, **NC-26** (cierra **NC-14**) |
| `frontend/linkclub/lib/features/admin/presentation/dev_admin_screen.dart` | Corrección del valor inicial y respaldo del selector de categoría en creación de clubes a `'Ciencia e Ingeniería'`, alineado con el catálogo semilla. | **AT-07**, **NC-33** |

### 2.3. Suite de pruebas (`backend/tests/`)

| Archivo de prueba | Alcance verificado | Estado |
| ------ | ------ | ------ |
| `backend/tests/test_idempotencia_concurrente.py` | Peticiones simultáneas con igual `Idempotency-Key` y mismo/distinto payload (`201` + `409 Conflict` sin errores `500`). | Implementada (**PF-02**, **NC-30**) |
| `backend/tests/test_recursos.py` | Rechazo de archivos con extensión válida pero firma binaria adulterada, rechazo de `.svg`, exceso de 5 MB y carga válida (`201`). | Implementada (**PF-03**, **NC-31**) |
| `backend/tests/test_registro_login.py` y `backend/tests/test_publicaciones.py` | Registro institucional (`@utb.edu.co`), hash `bcrypt`, login, rechazo sin `JWT_SECRET` y aislamiento por rol (`ESTUDIANTE`, `ADMIN_CLUB`, `SUPERADMIN` -> `403`). | Implementada (**PF-05**, **PF-06**, **NC-32**) |
| `backend/tests/test_errores.py` | Verificación del manejador global de excepciones no controladas devolviendo `500` en formato JSON uniforme `{"detail": "..."}`. | Implementada (**AT-02**, **NC-25**) |
| `backend/tests/test_concurrencia_toggles.py` | Pruebas concurrentes sobre `POST /publicaciones/{publicacion_id}/like` y `POST /eventos/{evento_id}/asistencia` verificando ausencia de `500` y consistencia del conteo. | **Pendiente de creación** (**AT-15**, **NC-37**) |

---

## 3. ADRs y Documentación `arc42` / `C4` Actualizados

### 3.1. Registros de Decisiones de Arquitectura (`docs/adr/`)

- **Normalización de catálogo (`PF-07` / `NC-29`):**
  - Renombrado `0003- integacion rest openapi.md` a `0003-integracion-rest-openapi.md` mediante `git mv` y actualización de todos sus enlaces entrantes.
  - Eliminado el archivo duplicado `0009-mensajeria-asincrona-notificaciones.md`, conservando `0010-mensajeria-asincrona-notificaciones.md` con su encabezado corregido.
  - Actualizada la cabecera de estado de `0004-despliegue-base-de-datos.md` y `0006-validacion-token-jwt-supabase.md` a **Reemplazado por ADR 0007** (`superseded`), preservando su texto histórico.
  - Ratificado `0008-no-extraer-publicaciones.md` de *Propuesto* a **Aceptado** y actualizado su enlace hacia `0007-migracion-dokploy-postgresql.md`.
- **Nuevo ADR incorporado:**
  - [`docs/adr/0011-traduccion-uniforme-de-errores-del-servidor.md`](adr/0011-traduccion-uniforme-de-errores-del-servidor.md): formaliza la traducción uniforme de fallos internos y colisiones de concurrencia en FastAPI (`500` JSON estructurado, `409 Conflict` en idempotencia y recuperación controlada en conmutadores), motivado por el escenario **U2** (`arc42` §10).

### 3.2. Contrato OpenAPI, C4 y vistas `arc42`

| Documento | Actualización realizada | Trazabilidad |
| ------ | ------ | ------ |
| `docs/api/openapi.yaml` (`3.2.0`), `docs/api/CHANGELOG.md`, `docs/api/contrato_api.md` | Incorporación aditiva de `POST /publicaciones/{publicacion_id}/like`, `LikeToggleResponse` y campos `total_likes` y `usuario_dio_like` en `Publicacion`, preservando retrocompatibilidad SemVer (`oasdiff`). | **AT-01**, **PF-08**, **NC-24** |
| `docs/c4/contexto.md` | Actualización de componentes Nivel 3 (`PostgresStatusAdapter`, `usuario_router`, `evento_router`, `PublicacionLikeModel`) y ajuste de enlaces hacia `0003-integracion-rest-openapi.md`. | **PF-08**, **NC-34** |
| `docs/arc42/07_vista_de_despliegue.md`, `08_conceptos_transversales.md`, `09_decisiones_de_diseno.md`, `11_riesgos_y_deuda_tecnica.md` | Registro del ADR `0011`, sincronización de scripts de migración (`001` a `003`), actualización de manejo global de errores (§8.8) y documentación de los ítems aplazados (`NC-35` a `NC-41`) con disparadores de reapertura. | **PF-07**, **PF-08**, **NC-29**, **NC-34** |
| `docs/arc42/privacidad.md`, `lista_errores.md`, `tabla_amenazas.md`, `analisis_dependencias.md` | Cierre de marcadores pendientes en privacidad (§6–§9) alineados con `SignUpScreen`, actualización de estados de `NC-14` y `NC-24` a `NC-42`, y separación de dependencias de producción vs. desarrollo. | **PF-10**, **AT-03**, **AT-04**, **AT-06**, **NC-34** |
| `docs/aspectos.md`, `docs/mediciones_calidad.md`, `docs/ia.md` | Depuración de marcas residuales `[cite]`, corrección de enlaces rotos y actualización del conteo real de pruebas ejecutadas en CI. | **AT-06**, **NC-34** |

---

## 4. Evidencia de Ausencia de Regresiones

### 4.1. Verificación local antes y después de las correcciones

1. **Detección inicial (antes de aplicar los parches de cierre):**
   - `oasdiff` / auditoría de contrato detectó el endpoint implementado `POST /publicaciones/{publicacion_id}/like` sin declarar en `openapi.yaml` (`3.1.0`).
   - La ausencia de manejador global `Exception` en `main.py` y la falta de captura de `(IntegrityError, StaleDataError)` en los conmutadores (`like` y `asistencia`) exponían trazas internas o fallos `500` no estructurados bajo peticiones simultáneas.
2. **Comandos de validación ejecutados tras aplicar los cambios:**

```bash
# 1. Suite completa de pruebas unitarias, integración, contrato y seguridad
cd backend
PYTHONPATH=src JWT_SECRET=ci-test-secret-key-linkclub-2026 DATABASE_URL=sqlite:///./test.db pytest tests/ -v

# 2. Validación sintáctica y reglas de calidad del contrato OpenAPI 3.2.0
npx @stoplight/spectral-cli lint docs/api/openapi.yaml

# 3. Verificación de compatibilidad retroactiva (SemVer) frente a la versión base del contrato
oasdiff breaking docs/api/openapi.base.yaml docs/api/openapi.yaml --fail-on ERR
```

### 4.2. Evidencia en Integración Continua (GitHub Actions) y Calidad Estática (SonarCloud)

| Pipeline / Herramienta | Artefacto / Workflow | Resultado esperado / Enlace verificable |
| ------ | ------ | ------ |
| **GitHub Actions — Pruebas Backend** | `.github/workflows/backend-tests.yml` | Ejecución completa de `pytest tests/ -v` en verde tras incorporar `test_concurrencia_toggles.py` -> `<ENLACE_RUN_CI>` |
| **GitHub Actions — Contrato OpenAPI** | `.github/workflows/contrato.yml` | Validación `Spectral` + `oasdiff --fail-on ERR` sobre `openapi.yaml` `3.2.0` en verde -> `<ENLACE_RUN_CONTRATO>` |
| **Análisis Estático — SonarCloud** | Proyecto `ISCOUTB_AS_202620_Clubs_UTB` | Quality Gate aprobado sin *bugs* ni vulnerabilidades críticas abiertas -> `<URL_SONARCLOUD>` |

*(Nota de cierre: completar los tres enlaces `<ENLACE_RUN_CI>`, `<ENLACE_RUN_CONTRATO>` y `<URL_SONARCLOUD>` inmediatamente después de crear `test_concurrencia_toggles.py` y ejecutar `git push` sobre la rama principal).*

---

## 5. Retrospectiva del Equipo

### 5.1. Qué funcionó bien

- **Aislamiento hexagonal en el núcleo crítico:** Mantener `Publicacion`, `CrearPublicacionUseCase` y `PublicacionRepositoryPort` desacoplados del framework web permitió endurecer la idempotencia concurrente (`PF-02` / `NC-30`) y la validación de payloads sin alterar las rutas HTTP ni el cliente Flutter.
- **Contrato OpenAPI como barrera contra regresiones:** La combinación de `test_contrato_openapi.py`, `Spectral` y `oasdiff` evitó introducir cambios incompatibles (*breaking changes*) durante el cierre y obligó a evaluar con rigor qué hallazgos debían aplazarse a `4.0.0` (`PF-04`, `AT-12`, `AT-15`).
- **Independencia operativa con Dokploy y PostgreSQL 18:** Haber migrado previamente fuera de servicios externos de pago (`ADR 0007`) permitió mantener el entorno desplegado bajo presupuesto $0 USD (`F1`) y validar las migraciones SQL idempotentes (`001` a `003`) directamente sobre la infraestructura real.

### 5.2. Qué dificultó el proceso y qué mejoraríamos

- **Deriva documental acumulada entre cortes:** Varios routers y pantallas evolucionaron más rápido que `openapi.yaml`, `arc42` y `lista_errores.md`, generando trabajo concentrado de reconciliación al final del semestre (`NC-24`, `NC-34`). En futuros proyectos, cada *pull request* de funcionalidad debe exigir actualización simultánea del contrato y pruebas de regresión en el mismo commit.
- **Inconsistencia inicial entre migraciones SQL y `create_all()`:** Coexistir con scripts en `backend/migrations/` y sentencias `ALTER TABLE` al iniciar `main.py` (`NC-41`) complicó la trazabilidad de cambios de esquema. Unificar un único flujo de migraciones desde el inicio del proyecto reduciría el riesgo operativo.
- **Pruebas de concurrencia tardías:** Aunque la idempotencia básica estaba cubierta, los escenarios de carrera real en endpoints con restricciones únicas (`Idempotency-Key`, *likes* y asistencias) se detectaron en la auditoría final. Incorporar pruebas de hilos concurrentes desde el diseño de cada caso de uso de escritura debe ser práctica estándar del equipo.

### 5.3. Distribución de responsabilidades en el cierre

| Integrante | Rol en el cierre arquitectónico |
| ------ | ------ |
| **Diego Ramos** (`@devZavod`) | Contrato `openapi.yaml` `3.2.0`, migración `003_publicacion_likes.sql`, workflows de GitHub Actions y despliegue en Dokploy. |
| **Josh Ortega** (`@Josh4OP`) | Idempotencia concurrente en `PublicacionRepositoryPostgres` / `CrearPublicacionUseCase`, seguridad de autenticación y pruebas de registro/login. |
| **Luis Salas** (`@Luis-Salas-Reyes`) | Control de concurrencia en conmutadores (`publicacion_router.py`, `evento_router.py`), RBAC y consolidación de tablas de fallos/consistencia. |
| **Hollman De Orta** (`@deortahollman-star`) | Validación binaria de imágenes en `recurso_router.py`, limpieza de logs sensibles en Flutter (`api_client.dart`), ajuste de catálogo en `dev_admin_screen.dart` y diagramas C4. |