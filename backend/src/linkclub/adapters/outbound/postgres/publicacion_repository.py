from typing import Optional
import uuid

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from linkclub.adapters.outbound.postgres.models.publicacion_model import PublicacionModel
from linkclub.application.ports.outbound_publicacion_repository_port import (
    PublicacionRepositoryPort,
)
from linkclub.domain.publicacion import Publicacion, PublicacionDuplicada, TipoPublicacion


class PublicacionRepositoryPostgres(PublicacionRepositoryPort):
    def __init__(self, db: Session):
        self.db = db

    @staticmethod
    def _resolver_uuid(valor: Optional[object]) -> uuid.UUID:
        if isinstance(valor, uuid.UUID):
            return valor
        if valor:
            return uuid.UUID(str(valor))
        return uuid.uuid4()

    def obtener_por_idempotencia(
        self,
        autor_id: str,
        idempotency_key: str,
    ) -> Optional[Publicacion]:
        pub_db = (
            self.db.query(PublicacionModel)
            .filter(
                PublicacionModel.autor_matricula == autor_id,
                PublicacionModel.idempotency_key == idempotency_key,
            )
            .first()
        )
        if not pub_db:
            return None
        return self._mapear_a_dominio(pub_db)

    def guardar(self, publicacion: Publicacion) -> Publicacion:
        club_uuid = uuid.UUID(str(publicacion.club_id))
        pub_uuid = self._resolver_uuid(publicacion.id)
        tipo_valor = (
            publicacion.tipo.value
            if hasattr(publicacion.tipo, "value")
            else str(publicacion.tipo)
        )

        nueva_pub_db = PublicacionModel(
            id=pub_uuid,
            club_id=club_uuid,
            autor_matricula=publicacion.autor_id,
            titulo=publicacion.titulo,
            contenido=publicacion.contenido,
            tipo=tipo_valor,
            opciones=publicacion.opciones,
            imagen_url=publicacion.imagen_url,
            idempotency_key=publicacion.idempotency_key,
        )

        try:
            self.db.add(nueva_pub_db)
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            if publicacion.idempotency_key and self.obtener_por_idempotencia(
                publicacion.autor_id, publicacion.idempotency_key
            ):
                raise PublicacionDuplicada(
                    "La Idempotency-Key ya fue utilizada por una solicitud concurrente"
                )
            raise
        self.db.refresh(nueva_pub_db)

        return self._mapear_a_dominio(nueva_pub_db)

    def listar_por_club(self, club_id: str) -> list[Publicacion]:
        club_uuid = uuid.UUID(str(club_id))
        pubs_db = (
            self.db.query(PublicacionModel)
            .filter(PublicacionModel.club_id == club_uuid)
            .order_by(PublicacionModel.creado_en.desc())
            .all()
        )
        return [self._mapear_a_dominio(p) for p in pubs_db]

    def _mapear_a_dominio(self, pub_db: PublicacionModel) -> Publicacion:
        return Publicacion(
            id=str(pub_db.id),
            club_id=str(pub_db.club_id),
            autor_id=pub_db.autor_matricula,
            titulo=pub_db.titulo,
            contenido=pub_db.contenido,
            tipo=TipoPublicacion(pub_db.tipo),
            opciones=pub_db.opciones,
            creada_en=pub_db.creado_en,
            idempotency_key=pub_db.idempotency_key,
            imagen_url=pub_db.imagen_url,
        )