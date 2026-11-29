from fastapi.testclient import TestClient

from linkclub.main import app

client = TestClient(app)

CLUB_1_ID = "00000000-0000-0000-0000-000000000001"

REGISTRO = {
    "nombre": "Nuevo Usuario",
    "matricula": "T00033333",
    "correo": "nuevo.usuario@utb.edu.co",
    "password": "clave-segura-1",
}


def test_registro_crea_usuario_sin_exponer_credenciales(validar):
    respuesta = client.post("/auth/registro", json=REGISTRO)
    assert respuesta.status_code == 201
    cuerpo = respuesta.json()
    validar(cuerpo, "Usuario")
    assert cuerpo["rol"] == "ESTUDIANTE"
    assert cuerpo["verificado"] is True
    assert "password" not in cuerpo
    assert "password_hash" not in cuerpo


def test_registro_duplicado_devuelve_409(validar):
    client.post("/auth/registro", json=REGISTRO)
    respuesta = client.post("/auth/registro", json=REGISTRO)
    assert respuesta.status_code == 409
    validar(respuesta.json(), "ErrorResponse")


def test_registro_rechaza_correo_no_institucional():
    cuerpo = {**REGISTRO, "correo": "alguien@gmail.com"}
    respuesta = client.post("/auth/registro", json=cuerpo)
    assert respuesta.status_code == 422


def test_registro_con_solicitud_de_admin_queda_sin_verificar(validar):
    cuerpo = {
        **REGISTRO,
        "solicitar_admin": True,
        "club_id": CLUB_1_ID,
        "justificacion_admin": "Presidente del club",
    }
    respuesta = client.post("/auth/registro", json=cuerpo)
    assert respuesta.status_code == 201
    assert respuesta.json()["rol"] == "ADMIN_CLUB"
    assert respuesta.json()["verificado"] is False


def test_login_devuelve_token_con_credenciales_validas(validar):
    client.post("/auth/registro", json=REGISTRO)
    respuesta = client.post(
        "/auth/login",
        json={"correo": REGISTRO["correo"], "password": REGISTRO["password"]},
    )
    assert respuesta.status_code == 200
    validar(respuesta.json(), "TokenResponse")
    assert respuesta.json()["token_type"] == "bearer"


def test_login_rechaza_password_incorrecta(validar):
    client.post("/auth/registro", json=REGISTRO)
    respuesta = client.post(
        "/auth/login",
        json={"correo": REGISTRO["correo"], "password": "incorrecta-123"},
    )
    assert respuesta.status_code == 401
    validar(respuesta.json(), "ErrorResponse")