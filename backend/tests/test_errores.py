from fastapi.testclient import TestClient

from linkclub.adapters.outbound.postgres.database import get_db
from linkclub.main import app


def _db_que_falla():
    raise RuntimeError("fallo simulado")
    yield


def test_error_no_controlado_devuelve_500_uniforme(validar):
    app.dependency_overrides[get_db] = _db_que_falla
    try:
        cliente = TestClient(app, raise_server_exceptions=False)
        respuesta = cliente.get("/health")
        assert respuesta.status_code == 500
        assert respuesta.json() == {"detail": "Error interno del servidor"}
        validar(respuesta.json(), "ErrorResponse")
    finally:
        app.dependency_overrides.pop(get_db, None)