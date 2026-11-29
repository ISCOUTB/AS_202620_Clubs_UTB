from fastapi.testclient import TestClient

from linkclub.adapters.inbound.api import recurso_router
from linkclub.main import app

client = TestClient(app)

PNG_VALIDO = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32


def test_subida_rechaza_contenido_que_no_es_imagen(headers_auth, tmp_path, monkeypatch):
    monkeypatch.setattr(recurso_router, "UPLOAD_DIR", tmp_path)
    respuesta = client.post(
        "/recursos/upload",
        files={"file": ("falso.png", b"<html><script>alert(1)</script></html>", "image/png")},
        headers=headers_auth,
    )
    assert respuesta.status_code == 400
    assert list(tmp_path.iterdir()) == []


def test_subida_acepta_imagen_con_firma_valida(headers_auth, tmp_path, monkeypatch):
    monkeypatch.setattr(recurso_router, "UPLOAD_DIR", tmp_path)
    respuesta = client.post(
        "/recursos/upload",
        files={"file": ("afiche.png", PNG_VALIDO, "image/png")},
        headers=headers_auth,
    )
    assert respuesta.status_code == 201
    assert respuesta.json()["url"].endswith(".png")
    assert len(list(tmp_path.iterdir())) == 1


def test_subida_rechaza_svg(headers_auth, tmp_path, monkeypatch):
    monkeypatch.setattr(recurso_router, "UPLOAD_DIR", tmp_path)
    respuesta = client.post(
        "/recursos/upload",
        files={"file": ("logo.svg", b"<svg></svg>", "image/svg+xml")},
        headers=headers_auth,
    )
    assert respuesta.status_code == 400


def test_subida_sin_token_devuelve_401(tmp_path, monkeypatch):
    monkeypatch.setattr(recurso_router, "UPLOAD_DIR", tmp_path)
    respuesta = client.post(
        "/recursos/upload",
        files={"file": ("afiche.png", PNG_VALIDO, "image/png")},
    )
    assert respuesta.status_code == 401