"""Datos de la cuenta del usuario: saldo, referidos y API key."""
from flask import Blueprint, jsonify

from . import cuentas
from .db import confirmar, consultar
from .seguridad import rol_requerido, usuario_actual

bp = Blueprint("cuenta", __name__, url_prefix="/api/mi-cuenta")

ROLES = ("desarrollador", "empresa")


@bp.get("")
@rol_requerido(*ROLES)
def resumen():
    id_cuenta = usuario_actual()["id"]
    datos = consultar(
        "SELECT saldo, codigo_referido, api_key_prefijo FROM cuentas WHERE id = %s", (id_cuenta,), uno=True
    )
    referidos = consultar(
        "SELECT COUNT(*) AS total FROM cuentas WHERE referido_por = %s AND estado = 'activo'",
        (id_cuenta,),
        uno=True,
    )
    movimientos = consultar(
        "SELECT tipo, monto, detalle, creado_en FROM movimientos WHERE cuenta_id = %s ORDER BY id DESC LIMIT 20",
        (id_cuenta,),
    )
    return jsonify(**datos, referidos=referidos["total"], movimientos=movimientos)


@bp.post("/api-key")
@rol_requerido(*ROLES)
def regenerar_api_key():
    # La llave anterior deja de servir. La nueva solo se muestra esta vez.
    api_key = cuentas.asignar_api_key(usuario_actual()["id"])
    confirmar()
    return jsonify(api_key=api_key)
