ALTER TABLE clubes
    ADD COLUMN IF NOT EXISTS miembros_base INTEGER NOT NULL DEFAULT 0;

CREATE TABLE IF NOT EXISTS publicacion_likes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    publicacion_id UUID NOT NULL REFERENCES publicaciones(id) ON DELETE CASCADE,
    usuario_matricula VARCHAR NOT NULL REFERENCES usuarios(matricula) ON DELETE CASCADE,
    creado_en TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_publicacion_likes_pub_usuario UNIQUE (publicacion_id, usuario_matricula)
);