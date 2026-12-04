-- Catálogo de agentes de IA
CREATE TABLE agentes (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    autor_id        BIGINT UNSIGNED NOT NULL,
    nombre          VARCHAR(80)     NOT NULL,
    descripcion     VARCHAR(500)    NOT NULL,
    categoria       VARCHAR(30)     NOT NULL,
    modelo          VARCHAR(100)    NOT NULL,
    precio          DECIMAL(12,2)   NOT NULL,
    endpoint_prueba VARCHAR(255)    NOT NULL,
    estado          ENUM('pendiente', 'aprobado', 'rechazado') NOT NULL DEFAULT 'pendiente',
    creado_en       TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_agentes_autor FOREIGN KEY (autor_id) REFERENCES cuentas(id),
    CONSTRAINT ck_agentes_precio CHECK (precio > 0),
    INDEX ix_agentes_estado (estado)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
