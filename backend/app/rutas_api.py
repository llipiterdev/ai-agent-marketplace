"""API para programas externos. Se autentica con la API key, no con la sesión.

    Authorization: Bearer mk_...
"""
from functools import wraps

from flask import Blueprint, abort, g, jsonify, request

from . import ejecuciones
from .cuentas import hash_api_key
from .db import consultar

bp = Blueprint("api", __name__, url_prefix="/api/v1")


def api_key_requerida(vista):
    @wraps(vista)
    def envoltura(*args, **kwargs):
        tipo, _, llave = request.headers.get("Authorization", "").partition(" ")
        cuenta = None
        if tipo == "Bearer" and llave:
            cuenta = consultar(
                "SELECT id FROM cuentas WHERE api_key_hash = %s AND estado = 'activo' "
                "AND rol IN ('desarrollador', 'empresa')",
                (hash_api_key(llave),),
                uno=True,
            )
        if not cuenta:
            abort(401, description="API key no válida.")
        g.id_cuenta = cuenta["id"]
        return vista(*args, **kwargs)

    return envoltura


@bp.get("/agentes")
@api_key_requerida
def agentes():
    return jsonify(
        agentes=consultar(
            "SELECT a.id, a.nombre, a.descripcion, a.categoria, a.precio FROM agentes a "
            "JOIN cuentas c ON c.id = a.autor_id WHERE a.estado = 'aprobado' AND c.estado = 'activo' ORDER BY a.id"
        )
    )


@bp.post("/agentes/<int:id_agente>/ejecutar")
@api_key_requerida
def ejecutar(id_agente):
    datos = request.get_json(silent=True)
    prompt = ejecuciones.validar_prompt(datos.get("prompt") if isinstance(datos, dict) else None)
    return jsonify(ejecuciones.ejecutar_agente(g.id_cuenta, id_agente, prompt, "api"))


@bp.get("/ejecuciones")
@api_key_requerida
def mis_ejecuciones():
    return jsonify(ejecuciones=ejecuciones.historial(g.id_cuenta))
