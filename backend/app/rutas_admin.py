"""Panel del administrador: solicitudes de activación."""
from flask import Blueprint, abort, jsonify

from . import cuentas
from .db import consultar
from .seguridad import rol_requerido

bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@bp.get("/solicitudes")
@rol_requerido("admin")
def solicitudes():
    pendientes = consultar(
        "SELECT c.id, c.nombre, c.email, c.rol, c.descripcion, c.creado_en, r.email AS referido_por "
        "FROM cuentas c LEFT JOIN cuentas r ON r.id = c.referido_por "
        "WHERE c.estado = 'pendiente' ORDER BY c.id"
    )
    return jsonify(solicitudes=pendientes)


@bp.post("/solicitudes/<int:id_cuenta>/aprobar")
@rol_requerido("admin")
def aprobar(id_cuenta):
    if not cuentas.aprobar(id_cuenta):
        abort(409, description="La solicitud ya no está pendiente.")
    return jsonify(mensaje="Cuenta aprobada.")


@bp.post("/solicitudes/<int:id_cuenta>/rechazar")
@rol_requerido("admin")
def rechazar(id_cuenta):
    if not cuentas.rechazar(id_cuenta):
        abort(409, description="La solicitud ya no está pendiente.")
    return jsonify(mensaje="Solicitud rechazada.")
