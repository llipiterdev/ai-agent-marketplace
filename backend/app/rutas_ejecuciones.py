"""Ejecución e historial desde la interfaz web (con sesión)."""
from flask import Blueprint, jsonify, request

from . import ejecuciones
from .seguridad import rol_requerido, usuario_actual

bp = Blueprint("ejecuciones", __name__, url_prefix="/api")

ROLES = ("desarrollador", "empresa")


@bp.post("/agentes/<int:id_agente>/ejecutar")
@rol_requerido(*ROLES)
def ejecutar(id_agente):
    datos = request.get_json(silent=True)
    prompt = ejecuciones.validar_prompt(datos.get("prompt") if isinstance(datos, dict) else None)
    return jsonify(ejecuciones.ejecutar_agente(usuario_actual()["id"], id_agente, prompt, "web"))


@bp.get("/ejecuciones")
@rol_requerido(*ROLES)
def mis_ejecuciones():
    return jsonify(ejecuciones=ejecuciones.historial(usuario_actual()["id"]))
