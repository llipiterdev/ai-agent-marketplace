"""Aprobación de cuentas, API keys, códigos de referido y saldo."""
import hashlib
import secrets
from decimal import Decimal

from . import correo
from .db import confirmar, consultar, ejecutar, modificar

BONO_REFERIDO = Decimal("5.00")


def nuevo_codigo() -> str:
    return secrets.token_hex(4).upper()


def hash_api_key(api_key: str) -> str:
    # La llave es larga y aleatoria, por eso basta con SHA-256.
    return hashlib.sha256(api_key.encode()).hexdigest()


def asignar_api_key(id_cuenta: int) -> str:
    """Crea una llave nueva. En la base solo queda el hash y el inicio de la llave."""
    api_key = "mk_" + secrets.token_urlsafe(32)
    ejecutar(
        "UPDATE cuentas SET api_key_hash = %s, api_key_prefijo = %s WHERE id = %s",
        (hash_api_key(api_key), api_key[:8], id_cuenta),
    )
    return api_key


def abonar(id_cuenta: int, monto: Decimal, tipo: str, detalle: str):
    ejecutar("UPDATE cuentas SET saldo = saldo + %s WHERE id = %s", (monto, id_cuenta))
    ejecutar(
        "INSERT INTO movimientos (cuenta_id, tipo, monto, detalle) VALUES (%s, %s, %s, %s)",
        (id_cuenta, tipo, monto, detalle),
    )


def aprobar(id_cuenta: int) -> bool:
    """Activa una cuenta pendiente. La usan el administrador y el robot."""
    # El cambio solo ocurre si sigue pendiente, así el bono no se paga dos veces.
    cambiadas = modificar(
        "UPDATE cuentas SET estado = 'activo', codigo_referido = %s WHERE id = %s AND estado = 'pendiente'",
        (nuevo_codigo(), id_cuenta),
    )
    if not cambiadas:
        return False

    cuenta = consultar("SELECT nombre, email, referido_por FROM cuentas WHERE id = %s", (id_cuenta,), uno=True)
    api_key = asignar_api_key(id_cuenta)
    if cuenta["referido_por"]:
        abonar(cuenta["referido_por"], BONO_REFERIDO, "referido", f"Bono por referir a la cuenta #{id_cuenta}")
    confirmar()

    correo.enviar(
        cuenta["email"],
        "Bienvenido: su cuenta fue aprobada",
        f"Hola {cuenta['nombre']}. Su cuenta ya está activa.\n\n"
        f"Su API key es:\n{api_key}\n\n"
        "Guárdela en un lugar seguro. Si la pierde, puede generar otra desde su panel.",
    )
    return True


def rechazar(id_cuenta: int) -> bool:
    cambiadas = modificar(
        "UPDATE cuentas SET estado = 'rechazado' WHERE id = %s AND estado = 'pendiente'", (id_cuenta,)
    )
    if not cambiadas:
        return False
    confirmar()
    cuenta = consultar("SELECT nombre, email FROM cuentas WHERE id = %s", (id_cuenta,), uno=True)
    correo.enviar(cuenta["email"], "Solicitud rechazada", f"Hola {cuenta['nombre']}. Su solicitud no fue aprobada.")
    return True
