"""Datos semilla. Se ejecuta una vez en cada arranque (servicio "seed").

Crea la cuenta de administrador (ADMIN_EMAIL / ADMIN_PASSWORD) y las cuentas
de prueba de casos/<caso>/caso.json, todas con SEED_PASSWORD. Si una cuenta ya
existe, no la modifica.

Agregue al final de main() los datos semilla de sus propios módulos
(saldos iniciales, agentes del catálogo, métricas de ejemplo...).
"""
import os
import sys
import time

import mysql.connector
from werkzeug.security import generate_password_hash

from .config import cargar_caso, parametros_db
from .cuentas import nuevo_codigo

SALDO_INICIAL = 50


def conectar(intentos: int = 30):
    for intento in range(1, intentos + 1):
        try:
            return mysql.connector.connect(**parametros_db(), autocommit=False)
        except mysql.connector.Error as error:
            print(f"[seed] Base de datos no disponible (intento {intento}): {error}", flush=True)
            time.sleep(2)
    raise SystemExit("[seed] No fue posible conectarse a la base de datos.")


def crear_cuenta(cursor, nombre: str, email: str, password: str, rol: str) -> bool:
    cursor.execute("SELECT id FROM cuentas WHERE email = %s", (email.lower(),))
    if cursor.fetchone():
        return False
    cursor.execute(
        "INSERT INTO cuentas (nombre, email, password_hash, rol, estado, codigo_referido) "
        "VALUES (%s, %s, %s, %s, 'activo', %s)",
        (nombre, email.lower(), generate_password_hash(password), rol, nuevo_codigo()),
    )
    # Saldo de prueba para los usuarios del marketplace
    if rol != "admin":
        id_cuenta = cursor.lastrowid
        cursor.execute("UPDATE cuentas SET saldo = %s WHERE id = %s", (SALDO_INICIAL, id_cuenta))
        cursor.execute(
            "INSERT INTO movimientos (cuenta_id, tipo, monto, detalle) VALUES (%s, 'inicial', %s, 'Saldo de prueba')",
            (id_cuenta, SALDO_INICIAL),
        )
    return True


def crear_pendiente(cursor, nombre: str, email: str, password: str, rol: str):
    """Cuenta sin descripción: el robot no la aprueba y queda para el administrador."""
    cursor.execute("SELECT id FROM cuentas WHERE email = %s", (email,))
    if cursor.fetchone():
        return
    cursor.execute(
        "INSERT INTO cuentas (nombre, email, password_hash, rol, estado) VALUES (%s, %s, %s, %s, 'pendiente')",
        (nombre, email, generate_password_hash(password), rol),
    )


def main() -> int:
    caso = cargar_caso()
    seed_password = os.environ["SEED_PASSWORD"]

    conn = conectar()
    cursor = conn.cursor()
    try:
        creadas = 0
        creadas += crear_cuenta(
            cursor,
            "Administrador",
            os.environ["ADMIN_EMAIL"],
            os.environ["ADMIN_PASSWORD"],
            "admin",
        )
        for cuenta in caso.get("cuentas_prueba", []):
            creadas += crear_cuenta(cursor, cuenta["nombre"], cuenta["email"], seed_password, cuenta["rol"])

        crear_pendiente(cursor, "Pendiente Uno", "pendiente1@marketplace.test", seed_password, "desarrollador")
        crear_pendiente(cursor, "Pendiente Dos", "pendiente2@marketplace.test", seed_password, "empresa")

        conn.commit()
        print(f"[seed] Caso '{caso['clave']}': {creadas} cuenta(s) nueva(s).", flush=True)
        return 0
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    sys.exit(main())
