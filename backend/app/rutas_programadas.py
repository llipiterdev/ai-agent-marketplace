"""El usuario crea, pausa y elimina sus ejecuciones programadas."""
from flask import Blueprint, abort, jsonify, request

from . import ejecuciones, validaciones
from .db import confirmar, consultar, ejecutar, modificar
from .seguridad import rol_requerido, usuario_actual

bp = Blueprint("programadas", __name__, url_prefix="/api/programadas")

ROLES = ("desarrollador", "empresa")
# Opciones de repetición, en segundos
INTERVALOS = {"minuto": 60, "hora": 3600, "dia": 86400, "semana": 604800}
MAXIMO_POR_CUENTA = 10


@bp.get("")
@rol_requerido(*ROLES)
def listar():
    filas = consultar(
        "SELECT p.id, a.nombre AS agente, p.prompt, p.tipo, p.intervalo, p.umbral, p.activa, p.proxima, "
        "p.ultima, p.ultimo_resultado FROM programaciones p JOIN agentes a ON a.id = p.agente_id "
        "WHERE p.cuenta_id = %s ORDER BY p.id DESC",
        (usuario_actual()["id"],),
    )
    return jsonify(programaciones=filas, intervalos=INTERVALOS)


@bp.post("")
@rol_requerido(*ROLES)
def crear():
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        abort(400, description="Datos no válidos.")
    id_agente = datos.get("agente_id")
    if type(id_agente) is not int:
        abort(400, description="Seleccione un agente.")
    ejecuciones.buscar_agente(id_agente)
    prompt = ejecuciones.validar_prompt(datos.get("prompt"))

    tipo = datos.get("tipo")
    intervalo = umbral = None
    if tipo == "recurrente":
        intervalo = INTERVALOS.get(str(datos.get("cada")))
        if not intervalo:
            abort(400, description="Seleccione cada cuánto se repite.")
    elif tipo == "condicional":
        umbral = validaciones.monto(datos.get("umbral"), "umbral", 100000)
    else:
        abort(400, description="Tipo de programación no válido.")

    id_cuenta = usuario_actual()["id"]
    # Se bloquea la cuenta para que el límite no se salte con peticiones simultáneas.
    consultar("SELECT id FROM cuentas WHERE id = %s FOR UPDATE", (id_cuenta,), uno=True)
    total = consultar(
        "SELECT COUNT(*) AS n FROM programaciones WHERE cuenta_id = %s FOR UPDATE", (id_cuenta,), uno=True
    )
    if total["n"] >= MAXIMO_POR_CUENTA:
        abort(400, description=f"Solo se permiten {MAXIMO_POR_CUENTA} programaciones por cuenta.")
    ejecutar(
        "INSERT INTO programaciones (cuenta_id, agente_id, prompt, tipo, intervalo, umbral) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        (id_cuenta, id_agente, prompt, tipo, intervalo, umbral),
    )
    confirmar()
    return jsonify(mensaje="Programación creada."), 201


def _exigir_propia(id_programacion):
    fila = consultar(
        "SELECT id FROM programaciones WHERE id = %s AND cuenta_id = %s",
        (id_programacion, usuario_actual()["id"]),
        uno=True,
    )
    if not fila:
        abort(404, description="La programación no existe.")


@bp.post("/<int:id_programacion>/estado")
@rol_requerido(*ROLES)
def cambiar_estado(id_programacion):
    _exigir_propia(id_programacion)
    datos = request.get_json(silent=True)
    activa = datos.get("activa") if isinstance(datos, dict) else None
    if type(activa) is not bool:
        abort(400, description="Indique si queda activa.")
    modificar("UPDATE programaciones SET activa = %s WHERE id = %s", (activa, id_programacion))
    confirmar()
    return jsonify(mensaje="Programación actualizada.")


@bp.delete("/<int:id_programacion>")
@rol_requerido(*ROLES)
def eliminar(id_programacion):
    _exigir_propia(id_programacion)
    modificar("DELETE FROM programaciones WHERE id = %s", (id_programacion,))
    confirmar()
    return jsonify(mensaje="Programación eliminada.")
