"""Rutas de soporte y ejemplos: salud, configuración, directorio, perfil y API externa."""
from flask import Blueprint, abort, current_app, jsonify, request

from . import api_externa
from .db import confirmar, consultar, ejecutar
from .seguridad import login_requerido, usuario_actual

bp = Blueprint("general", __name__, url_prefix="/api")


@bp.get("/salud")
def salud():
    consultar("SELECT 1 AS ok", uno=True)
    return jsonify(estado="ok")


@bp.get("/config")
def config_publica():
    caso = current_app.config["CASO"]
    return jsonify(
        caso=caso["clave"],
        nombre=caso["nombre"],
        roles=caso["roles"],
    )


# ----------------------------------------------------------------- Directorio
@bp.get("/directorio")
def directorio():
    """Busca cuentas activas por nombre."""
    termino = request.args.get("q", "")[:120]
    resultados = consultar(
        "SELECT id, nombre, rol FROM cuentas WHERE estado = 'activo' AND nombre LIKE %s ORDER BY nombre",
        (f"%{termino}%",),
    )
    return jsonify(resultados=resultados)


# --------------------------------------------------------------------- Perfil
def _cuenta_publica(id_cuenta):
    # Nunca se devuelve password_hash.
    return consultar(
        "SELECT id, nombre, email, rol, estado, creado_en FROM cuentas WHERE id = %s",
        (id_cuenta,),
        uno=True,
    )


def _exigir_dueno_o_admin(id_cuenta):
    usuario = usuario_actual()
    if usuario["id"] != id_cuenta and usuario["rol"] != "admin":
        abort(403, description="No tiene permiso sobre esta cuenta.")


@bp.get("/cuentas/<int:id_cuenta>")
@login_requerido
def ver_cuenta(id_cuenta):
    _exigir_dueno_o_admin(id_cuenta)
    cuenta = _cuenta_publica(id_cuenta)
    if not cuenta:
        abort(404)
    return jsonify(cuenta=cuenta)


@bp.put("/cuentas/<int:id_cuenta>")
@login_requerido
def actualizar_cuenta(id_cuenta):
    _exigir_dueno_o_admin(id_cuenta)
    datos = request.get_json(silent=True)
    # Solo se puede cambiar el nombre; rol y estado no se reciben del cliente.
    if not isinstance(datos, dict) or set(datos) != {"nombre"}:
        abort(400, description="Solo se puede actualizar el nombre.")
    nombre = str(datos["nombre"]).strip()
    if not nombre or len(nombre) > 120 or not nombre.isprintable():
        abort(400, description="El nombre es obligatorio (máximo 120 caracteres).")
    ejecutar("UPDATE cuentas SET nombre = %s WHERE id = %s", (nombre, id_cuenta))
    confirmar()
    return jsonify(cuenta=_cuenta_publica(id_cuenta))


# ---------------------------------------------------------------- API externa
@bp.get("/ejemplo/api-externa")
@login_requerido
def ejemplo_api_externa():
    """Consulta la API externa del caso. La URL la define el servidor, no el usuario."""
    caso = current_app.config["CASO"]["clave"]
    try:
        if caso == "healthsync":
            respuesta = api_externa.get(
                api_externa.url("dataPoints"),
                params={"schema": "heart-rate", "usuario": usuario_actual()["id"], "dias": 1},
            )
            return jsonify(fuente="Open mHealth (simulada)", muestras=respuesta.json()[:5])
        respuesta = api_externa.get(api_externa.url("models"))
        return jsonify(fuente="OpenRouter (simulada)", modelos=respuesta.json()["data"])
    except api_externa.ErrorApiExterna:
        current_app.logger.exception("Fallo al consultar la API externa")
        return jsonify(error="La API externa no respondió."), 502
