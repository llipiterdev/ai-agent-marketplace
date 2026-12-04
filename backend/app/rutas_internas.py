"""Endpoints internos para el robot C++ (servicio "worker").

Cada petición debe traer el encabezado X-Internal-Token con el valor de WORKER_TOKEN.
Agregue aquí los endpoints que necesiten sus robots.
"""
import hmac

from flask import Blueprint, Response, abort, current_app, request

from . import cuentas, programadas
from .db import consultar

bp = Blueprint("interno", __name__, url_prefix="/api/internal")


@bp.before_request
def verificar_token():
    recibido = request.headers.get("X-Internal-Token", "")
    if not hmac.compare_digest(recibido.encode(), current_app.config["WORKER_TOKEN"].encode()):
        abort(401)


@bp.get("/pendientes")
def pendientes():
    """Solicitudes pendientes, una por línea: id|largo del nombre|largo de la descripción."""
    filas = consultar(
        "SELECT id, CHAR_LENGTH(nombre) AS nombre, CHAR_LENGTH(descripcion) AS descripcion "
        "FROM cuentas WHERE estado = 'pendiente' ORDER BY id"
    )
    lineas = [f"{f['id']}|{f['nombre']}|{f['descripcion']}" for f in filas]
    return Response("\n".join(lineas) + ("\n" if lineas else ""), mimetype="text/plain")


@bp.post("/pendientes/<int:id_cuenta>/aprobar")
def aprobar(id_cuenta):
    if not cuentas.aprobar(id_cuenta):
        abort(409)
    return Response("aprobada\n", mimetype="text/plain")


@bp.get("/programadas")
def programadas_listas():
    """Programaciones que cumplen su condición, un id por línea."""
    return Response("".join(f"{i}\n" for i in programadas.pendientes()), mimetype="text/plain")


@bp.post("/programadas/<int:id_programacion>/despachar")
def despachar(id_programacion):
    if not programadas.despachar(id_programacion):
        abort(409)
    return Response("despachada\n", mimetype="text/plain")
