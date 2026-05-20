CREATE TABLE artistas (
    id_artista       SERIAL         PRIMARY KEY,
    nombre_artistico VARCHAR(120)   NOT NULL,
    nombre_real      VARCHAR(150),
    nacionalidad     VARCHAR(80)    NOT NULL,
    genero_musical   VARCHAR(80)    NOT NULL,
    tipo_artista     VARCHAR(30)    NOT NULL
        CHECK (tipo_artista IN ('nacional', 'internacional')),
    contacto_manager VARCHAR(200),
    rider_tecnico    TEXT,
    fecha_registro   TIMESTAMP      NOT NULL DEFAULT NOW()
);

CREATE TABLE contratos (
    id_contrato          SERIAL         PRIMARY KEY,
    id_artista           INT            NOT NULL
        REFERENCES artistas(id_artista) ON DELETE RESTRICT,
    monto_pago           NUMERIC(14,2)  NOT NULL CHECK (monto_pago > 0),
    moneda               CHAR(3)        NOT NULL DEFAULT 'COP',
    fecha_firma          DATE           NOT NULL,
    fecha_vencimiento    DATE           NOT NULL,
    clausulas_especiales TEXT,
    estado               VARCHAR(20)    NOT NULL DEFAULT 'activo'
        CHECK (estado IN ('activo', 'completado', 'cancelado', 'en_revision')),
    CONSTRAINT ck_fechas_contrato CHECK (fecha_vencimiento >= fecha_firma)
);

CREATE TABLE escenarios (
    id_escenario     SERIAL        PRIMARY KEY,
    nombre_escenario VARCHAR(120)  NOT NULL UNIQUE,
    capacidad_max    INT           NOT NULL CHECK (capacidad_max > 0),
    tipo_sonido      VARCHAR(80),
    ubicacion_zona   VARCHAR(120),
    es_principal     BOOLEAN       NOT NULL DEFAULT FALSE
);

CREATE TABLE staff (
    id_staff        SERIAL        PRIMARY KEY,
    id_escenario    INT           NOT NULL
        REFERENCES escenarios(id_escenario) ON DELETE RESTRICT,
    nombre_completo VARCHAR(150)  NOT NULL,
    rol             VARCHAR(80)   NOT NULL,
    turno           VARCHAR(20)   NOT NULL
        CHECK (turno IN ('mañana', 'tarde', 'noche', 'completo')),
    contacto        VARCHAR(120),
    activo          BOOLEAN       NOT NULL DEFAULT TRUE
);

CREATE TABLE presentaciones (
    id_presentacion SERIAL      PRIMARY KEY,
    id_artista      INT         NOT NULL REFERENCES artistas(id_artista),
    id_escenario    INT         NOT NULL REFERENCES escenarios(id_escenario),
    id_contrato     INT         NOT NULL REFERENCES contratos(id_contrato),
    inicio          TIMESTAMP   NOT NULL,
    fin             TIMESTAMP   NOT NULL,
    duracion_min    INT         GENERATED ALWAYS AS
                        (EXTRACT(EPOCH FROM (fin - inicio))::INT / 60) STORED,
    estado          VARCHAR(20) NOT NULL DEFAULT 'programada'
        CHECK (estado IN ('programada','en_curso','finalizada','cancelada')),
    CONSTRAINT ck_horario CHECK (fin > inicio)
);


CREATE TABLE tipos_boleta (
    id_tipo_boleta SERIAL        PRIMARY KEY,
    nombre         VARCHAR(80)   NOT NULL UNIQUE,
    precio         NUMERIC(10,2) NOT NULL CHECK (precio >= 0),
    cupo_total     INT           NOT NULL CHECK (cupo_total > 0),
    cupo_vendido   INT           NOT NULL DEFAULT 0 CHECK (cupo_vendido >= 0),
    dia_valido     SMALLINT      CHECK (dia_valido BETWEEN 1 AND 3),
    -- NULL en dia_valido + es_fullpass=TRUE = acceso los 3 días
    es_fullpass    BOOLEAN       NOT NULL DEFAULT FALSE,
    descripcion    TEXT,
    CONSTRAINT ck_cupo CHECK (cupo_vendido <= cupo_total),
    CONSTRAINT ck_fullpass_dia CHECK (
        (es_fullpass = TRUE  AND dia_valido IS NULL) OR
        (es_fullpass = FALSE AND dia_valido IS NOT NULL)
    )
);

CREATE TABLE asistentes (
    id_asistente        SERIAL        PRIMARY KEY,
    nombre_completo     VARCHAR(150)  NOT NULL,
    documento_identidad VARCHAR(30)   NOT NULL UNIQUE,
    email               VARCHAR(150)  NOT NULL UNIQUE,
    telefono            VARCHAR(20),
    fecha_nacimiento    DATE,
    ciudad_origen       VARCHAR(80)
);


CREATE TABLE ventas (
    id_venta         SERIAL        PRIMARY KEY,
    id_asistente     INT           NOT NULL
        REFERENCES asistentes(id_asistente) ON DELETE RESTRICT,
    id_tipo_boleta   INT           NOT NULL
        REFERENCES tipos_boleta(id_tipo_boleta) ON DELETE RESTRICT,
    -- Sin FK a presentaciones: una boleta de día da acceso
    -- a TODAS las presentaciones de ese día (relación lógica).
    fecha_hora_venta TIMESTAMP     NOT NULL DEFAULT NOW(),
    cantidad         INT           NOT NULL DEFAULT 1 CHECK (cantidad > 0),
    total_pagado     NUMERIC(12,2) NOT NULL CHECK (total_pagado >= 0),
    metodo_pago      VARCHAR(30)   NOT NULL
        CHECK (metodo_pago IN (
            'efectivo','tarjeta_credito','tarjeta_debito',
            'nequi','daviplata','pse','transferencia'
        )),
    codigo_boleta    VARCHAR(50)   NOT NULL UNIQUE
        DEFAULT ('TCH-' || to_char(NOW(),'YYYYMMDD') || '-' ||
                 floor(random()*999999)::TEXT),
    estado_venta     VARCHAR(20)   NOT NULL DEFAULT 'confirmada'
        CHECK (estado_venta IN ('pendiente','confirmada','cancelada','reembolsada'))
);


CREATE TABLE auditoria_presentaciones (
    id_auditoria     SERIAL      PRIMARY KEY,
    id_presentacion  INT         NOT NULL,
    campo_modificado VARCHAR(50),
    valor_anterior   TEXT,
    valor_nuevo      TEXT,
    usuario_bd       VARCHAR(80) NOT NULL DEFAULT current_user,
    fecha_cambio     TIMESTAMP   NOT NULL DEFAULT NOW()
);

