from fastapi.testclient import TestClient
from linkclub.main import app

client = TestClient(app)

CLUB_1_ID = "00000000-0000-0000-0000-000000000001"
CLUB_2_ID = "00000000-0000-0000-0000-000000000002"
CLUB_3_ID = "00000000-0000-0000-0000-000000000003"
CLUB_4_ID = "00000000-0000-0000-0000-000000000004"


def test_crear_publicacion_tipo_aviso(headers_auth):
    response = client.post(
        f"/clubes/{CLUB_1_ID}/publicaciones",
        json={
            "titulo": "Reunión general",
            "contenido": "Este sábado a las 10am en el auditorio",
            "tipo": "aviso",
        },
        headers=headers_auth,
    )
    assert response.status_code == 201
    body = response.json()
    assert body["tipo"] == "aviso"
    assert body["club_id"] == CLUB_1_ID
    assert "creado_en" in body


def test_listar_publicaciones_por_club(headers_auth):
    client.post(
        f"/clubes/{CLUB_2_ID}/publicaciones",
        json={"titulo": "Torneo", "contenido": "Inscripciones abiertas", "tipo": "aviso"},
        headers=headers_auth,
    )
    response = client.get(f"/clubes/{CLUB_2_ID}/publicaciones")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_crear_publicacion_tipo_no_soportado(headers_auth):
    response = client.post(
        f"/clubes/{CLUB_4_ID}/publicaciones",
        json={"titulo": "x", "contenido": "y", "tipo": "invalido"},
        headers=headers_auth,
    )
    assert response.status_code == 422


def test_crear_publicacion_tipo_encuesta(headers_auth):
    response = client.post(
        f"/clubes/{CLUB_1_ID}/publicaciones",
        json={
            "titulo": "¿Qué horario prefieren para el torneo?",
            "contenido": "Vota por la opción que más te convenga",
            "tipo": "encuesta",
            "opciones": ["Sábado 9am", "Sábado 2pm", "Domingo 10am"],
        },
        headers=headers_auth,
    )
    assert response.status_code == 201
    body = response.json()
    assert body["tipo"] == "encuesta"
    assert body["opciones"] == ["Sábado 9am", "Sábado 2pm", "Domingo 10am"]


def test_crear_encuesta_sin_opciones_falla(headers_auth):
    response = client.post(
        f"/clubes/{CLUB_1_ID}/publicaciones",
        json={"titulo": "Encuesta vacía", "contenido": "x", "tipo": "encuesta"},
        headers=headers_auth,
    )
    assert response.status_code == 422


def test_crear_publicacion_tipo_noticia(headers_auth):
    response = client.post(
        f"/clubes/{CLUB_3_ID}/publicaciones",
        json={"titulo": "Ganamos", "contenido": "Torneo interno", "tipo": "noticia"},
        headers=headers_auth,
    )
    assert response.status_code == 201
    assert response.json()["tipo"] == "noticia"


def test_error_de_validacion_usa_formato_uniforme(headers_auth):
    response = client.post(
        f"/clubes/{CLUB_3_ID}/publicaciones",
        json={"titulo": "falta el contenido"},
        headers=headers_auth,
    )
    assert response.status_code == 422
    assert isinstance(response.json()["detail"], str)


def test_club_id_en_el_cuerpo_es_rechazado(headers_auth):
    response = client.post(
        f"/clubes/{CLUB_3_ID}/publicaciones",
        json={"club_id": "otro", "titulo": "x", "contenido": "y"},
        headers=headers_auth,
    )
    assert response.status_code == 422


def test_publicacion_persiste_imagen_url_en_listados(headers_auth):
    url = "https://api-linkclub.iscoutb.dev/static/ejemplo.png"
    creada = client.post(
        f"/clubes/{CLUB_1_ID}/publicaciones",
        json={
            "titulo": "Afiche oficial",
            "contenido": "Revisen el cronograma adjunto",
            "tipo": "noticia",
            "imagen_url": url,
        },
        headers=headers_auth,
    )
    assert creada.status_code == 201
    assert creada.json()["imagen_url"] == url

    feed = client.get("/publicaciones").json()
    assert any(p["id"] == creada.json()["id"] and p["imagen_url"] == url for p in feed)

    por_club = client.get(f"/clubes/{CLUB_1_ID}/publicaciones").json()
    assert any(p["id"] == creada.json()["id"] and p["imagen_url"] == url for p in por_club)


def test_idempotencia_reintento_identico_y_conflicto(headers_auth):
    headers = {**headers_auth, "Idempotency-Key": "clave-unica-prueba-001"}
    payload = {"titulo": "Aviso único", "contenido": "Texto original", "tipo": "aviso"}

    r1 = client.post(f"/clubes/{CLUB_1_ID}/publicaciones", json=payload, headers=headers)
    assert r1.status_code == 201

    r2 = client.post(f"/clubes/{CLUB_1_ID}/publicaciones", json=payload, headers=headers)
    assert r2.status_code == 201
    assert r2.json()["id"] == r1.json()["id"]

    r3 = client.post(
        f"/clubes/{CLUB_1_ID}/publicaciones",
        json={"titulo": "Aviso alterado", "contenido": "Otro texto", "tipo": "aviso"},
        headers=headers,
    )
    assert r3.status_code == 409

def test_estudiante_no_puede_publicar(headers_estudiante, validar):
    respuesta = client.post(
        f"/clubes/{CLUB_1_ID}/publicaciones",
        json={"titulo": "x", "contenido": "y"},
        headers=headers_estudiante,
    )
    assert respuesta.status_code == 403
    validar(respuesta.json(), "ErrorResponse")


def test_admin_de_club_publica_solo_en_su_club(headers_admin_club):
    propia = client.post(
        f"/clubes/{CLUB_1_ID}/publicaciones",
        json={"titulo": "x", "contenido": "y"},
        headers=headers_admin_club,
    )
    ajena = client.post(
        f"/clubes/{CLUB_2_ID}/publicaciones",
        json={"titulo": "x", "contenido": "y"},
        headers=headers_admin_club,
    )
    assert propia.status_code == 201
    assert ajena.status_code == 403


def test_alternar_like_de_publicacion(headers_auth, validar):
    creada = client.post(
        f"/clubes/{CLUB_1_ID}/publicaciones",
        json={"titulo": "Aviso", "contenido": "Texto", "tipo": "aviso"},
        headers=headers_auth,
    )
    publicacion_id = creada.json()["id"]
    primera = client.post(f"/publicaciones/{publicacion_id}/like", headers=headers_auth)
    assert primera.status_code == 200
    validar(primera.json(), "LikeToggleResponse")
    assert primera.json() == {"usuario_dio_like": True, "total_likes": 1}
    segunda = client.post(f"/publicaciones/{publicacion_id}/like", headers=headers_auth)
    assert segunda.json() == {"usuario_dio_like": False, "total_likes": 0}