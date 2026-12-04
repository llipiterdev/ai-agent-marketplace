-- Historial de ejecuciones de agentes
CREATE TABLE ejecuciones (
    id         BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    cuenta_id  BIGINT UNSIGNED NOT NULL,
    agente_id  BIGINT UNSIGNED NOT NULL,
    costo      DECIMAL(12,2)   NOT NULL,
    origen     ENUM('web', 'api', 'programada') NOT NULL,
    estado     ENUM('en_proceso', 'completada', 'fallida') NOT NULL DEFAULT 'en_proceso',
    resumen    VARCHAR(300)    NOT NULL DEFAULT '',
    creado_en  TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_ejecuciones_cuenta FOREIGN KEY (cuenta_id) REFERENCES cuentas(id),
    CONSTRAINT fk_ejecuciones_agente FOREIGN KEY (agente_id) REFERENCES agentes(id),
    INDEX ix_ejecuciones_cuenta (cuenta_id, id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
