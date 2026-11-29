# ADR 0011: Traducción uniforme de errores del servidor al formato {"detail": "mensaje"}

## Estado
Aceptado. Complementa el [ADR 0003](0003-integracion-rest-openapi.md), que fija el formato uniforme de error.

## Fecha
29/11/2026

## Contexto
El ADR 0003 define `{"detail": "mensaje"}` para 401, 403, 404, 409 y 422, y el escenario U2 exige que el 100 % de las peticiones reciban una respuesta HTTP controlada. Dos hechos lo incumplían:
- Una excepción no controlada producía la respuesta de texto plano del servidor, fuera del contrato. La sección 8.8 de arc42 y la NC-06 afirmaban un manejador global que no existía en `main.py`.
- Una violación de unicidad de `(autor_matricula, idempotency_key)` por solicitudes concurrentes se traducía en el router a `404` ("Club o autor no encontrado"), un mensaje engañoso. El profesor lo señaló como duplicados concurrentes sin probar en los seguimientos del 26 de octubre, 2 y 4 de noviembre.

## Alternativas

### A. Bloques try/except en cada router
**A favor:** control fino por ruta. **En contra:** repetición en siete routers, fácil de omitir en rutas nuevas, y deja sin cubrir los errores de dependencias.

### B. Manejador global de `Exception` y traducción de errores de persistencia conocidos en el repositorio (elegida)
Un manejador en `main.py` cubre cualquier ruta, presente o futura. El repositorio traduce la violación de unicidad de idempotencia a una excepción de dominio, y el caso de uso resuelve la carrera.

### C. Página de error del proxy inverso
**En contra:** fuera del repositorio y no verificable por pruebas; el formato no es JSON.

## Decisión
Se adopta la alternativa B:
- `main.py` registra un manejador de `Exception` que responde `500` con `{"detail": "Error interno del servidor"}` y registra la traza en el logger `linkclub.api`. Las excepciones HTTP y de validación conservan su camino.
- `PublicacionRepositoryPostgres.guardar` captura `IntegrityError`, revierte la transacción y, si existe un registro con la misma clave de idempotencia del autor, lanza `PublicacionDuplicada`.
- `CrearPublicacionUseCase` atrapa esa excepción: si el contenido coincide devuelve la publicación original (`201`); si difiere, propaga el conflicto (`409`).

## Consecuencias

- **Positivas:** el contrato de error es uniforme también en `500`; el cliente móvil recibe siempre un `detail`; la carrera de reintentos deja de producir `404`; no se filtran trazas internas.
- **Negativas / costos asumidos:** el detalle genérico no distingue la causa; hay que leer el log del servidor. La comprobación de la carrera depende de la restricción única de PostgreSQL y se ejercita con un repositorio simulado, no con dos transacciones reales.
- **Riesgos y qué los dispararía:** el conmutador de asistencia y de Me gusta tiene la misma carrera sobre su restricción única y hoy produce un `500` genérico. Se registra como deuda aplazada (NC-37) y se reabre al diseñar el contrato 4.0.0.
- **Qué habría que revisar si cambia Y:** si se agrega un middleware de observabilidad, debe conservarse el formato de este manejador.

## Trazabilidad

- Escenarios: U2 y U3 de la [Sección 10](../arc42/10_requisitos_de_calidad.md).
- No conformidades: NC-25 y NC-30 de [lista_errores.md](../arc42/lista_errores.md).
- Código: `backend/src/linkclub/main.py`, `adapters/outbound/postgres/publicacion_repository.py`, `application/use_cases/crear_publicacion.py`.
- Pruebas: `backend/tests/test_errores.py`, `backend/tests/test_idempotencia_concurrente.py`.
- Decisiones relacionadas: [ADR 0003](0003-integracion-rest-openapi.md), [ADR 0008](0008-no-extraer-publicaciones.md).