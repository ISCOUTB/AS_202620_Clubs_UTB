import pytest

from linkclub.application.ports.outbound_publicacion_repository_port import (
    PublicacionRepositoryPort,
)
from linkclub.application.use_cases.crear_publicacion import CrearPublicacionUseCase
from linkclub.domain.publicacion import Publicacion, PublicacionDuplicada, TipoPublicacion


class RepositorioConCarrera(PublicacionRepositoryPort):
    def __init__(self, existente):
        self.existente = existente
        self.consultas = 0

    def obtener_por_idempotencia(self, autor_id, idempotency_key):
        self.consultas += 1
        if self.consultas == 1:
            return None
        return self.existente

    def guardar(self, publicacion):
        raise PublicacionDuplicada("clave en uso")

    def listar_por_club(self, club_id):
        return []


def _existente():
    return Publicacion(
        club_id="c1",
        autor_id="u1",
        titulo="t",
        contenido="x",
        tipo=TipoPublicacion.AVISO,
        idempotency_key="k",
    )


def test_carrera_con_mismo_contenido_devuelve_la_publicacion_original():
    existente = _existente()
    caso_de_uso = CrearPublicacionUseCase(RepositorioConCarrera(existente))
    resultado = caso_de_uso.ejecutar(
        club_id="c1",
        autor_id="u1",
        titulo="t",
        contenido="x",
        tipo="aviso",
        idempotency_key="k",
    )
    assert resultado is existente


def test_carrera_con_contenido_distinto_lanza_conflicto():
    caso_de_uso = CrearPublicacionUseCase(RepositorioConCarrera(_existente()))
    with pytest.raises(PublicacionDuplicada):
        caso_de_uso.ejecutar(
            club_id="c1",
            autor_id="u1",
            titulo="t",
            contenido="otro contenido",
            tipo="aviso",
            idempotency_key="k",
        )