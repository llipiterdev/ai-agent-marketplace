-- Tablas de los módulos del Marketplace.

-- Datos del perfil, saldo, referidos y API key
ALTER TABLE cuentas
    ADD COLUMN descripcion     VARCHAR(500)  NOT NULL DEFAULT '',
    ADD COLUMN saldo           DECIMAL(12,2) NOT NULL DEFAULT 0,
    ADD COLUMN codigo_referido VARCHAR(16)   NULL UNIQUE,
    ADD COLUMN referido_por    BIGINT UNSIGNED NULL,
    ADD COLUMN api_key_hash    CHAR(64)      NULL UNIQUE,
    ADD COLUMN api_key_prefijo VARCHAR(12)   NULL,
    ADD CONSTRAINT fk_cuentas_referido FOREIGN KEY (referido_por) REFERENCES cuentas(id),
    ADD CONSTRAINT ck_cuentas_saldo CHECK (saldo >= 0);

-- Cada cambio de saldo queda registrado
CREATE TABLE movimientos (
    id        BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    cuenta_id BIGINT UNSIGNED NOT NULL,
    tipo      VARCHAR(30)     NOT NULL,
    monto     DECIMAL(12,2)   NOT NULL,
    detalle   VARCHAR(200)    NOT NULL,
    creado_en TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_movimientos_cuenta FOREIGN KEY (cuenta_id) REFERENCES cuentas(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
