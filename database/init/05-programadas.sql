-- Ejecuciones programadas
CREATE TABLE programaciones (
    id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    cuenta_id        BIGINT UNSIGNED NOT NULL,
    agente_id        BIGINT UNSIGNED NOT NULL,
    prompt           VARCHAR(2000)   NOT NULL,
    tipo             ENUM('recurrente', 'condicional') NOT NULL,
    intervalo        INT UNSIGNED    NULL,        -- segundos (recurrente)
    umbral           DECIMAL(12,2)   NULL,        -- saldo a superar (condicional)
    activa           BOOLEAN         NOT NULL DEFAULT TRUE,
    armada           BOOLEAN         NOT NULL DEFAULT TRUE,  -- condicional: lista para disparar
    proxima          DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ultima           DATETIME        NULL,
    ultimo_resultado VARCHAR(200)    NOT NULL DEFAULT '',
    CONSTRAINT fk_programaciones_cuenta FOREIGN KEY (cuenta_id) REFERENCES cuentas(id),
    CONSTRAINT fk_programaciones_agente FOREIGN KEY (agente_id) REFERENCES agentes(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
