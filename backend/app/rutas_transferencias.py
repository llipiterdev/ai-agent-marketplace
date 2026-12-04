"""Transferencias de saldo entre usuarios."""
from flask import Blueprint, abort, jsonify, request

from . import validaciones
from .cuentas import abonar
from .db import confirmar, consultar
from .ejecuciones import SaldoInsuficiente
from .seguridad import rol_requerido, usuario_actual

bp = Blueprint("transferencias", __name__, url_prefix="/api/transferencias")

ROLES = ("desarrollador", "empresa")


@bp.post("")
@rol_requerido(*ROLES)
def transferir():
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        abort(400, description="Datos no válidos.")
    valor = validaciones.monto(datos.get("monto"), "monto", 10000)
    email = str(datos.get("email", "")).strip().lower()

    origen = usuario_actual()
    destino = consultar(
        "SELECT id, email FROM cuentas WHERE email = %s AND estado = 'activo' AND rol IN ('desarrollador', 'empresa')",
        (email,),
        uno=True,
    )
    if not destino:
        abort(404, description="No hay un usuario activo con ese correo.")
    if destino["id"] == origen["id"]:
        abort(400, description="No puede transferirse a sí mismo.")

    # Se bloquean las dos cuentas siempre en el mismo orden (por id) para que dos
    # transferencias cruzadas no se queden esperando una a la otra.
    filas = consultar(
        "SELECT id, saldo FROM cuentas WHERE id IN (%s, %s) ORDER BY id FOR UPDATE", (origen["id"], destino["id"])
    )
    saldos = {f["id"]: f["saldo"] for f in filas}
    if saldos[origen["id"]] < valor:
        raise SaldoInsuficiente()

    # Descuento y abono van en la misma transacción: o pasan los dos o ninguno.
    abonar(origen["id"], -valor, "transferencia", f"Enviado a {destino['email']}")
    abonar(destino["id"], valor, "transferencia", f"Recibido de {origen['email']}")
    confirmar()
    return jsonify(mensaje=f"Transferencia de {valor} USD realizada.")


@bp.get("")
@rol_requerido(*ROLES)
def historial():
    filas = consultar(
        "SELECT monto, detalle, creado_en FROM movimientos "
        "WHERE cuenta_id = %s AND tipo = 'transferencia' ORDER BY id DESC LIMIT 100",
        (usuario_actual()["id"],),
    )
    return jsonify(transferencias=filas)
