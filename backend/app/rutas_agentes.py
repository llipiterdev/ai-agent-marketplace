"""Catálogo de agentes: publicación y aprobación."""
from decimal import Decimal, InvalidOperation
from urllib.parse import urlparse

from flask import Blueprint, abort, current_app, jsonify, request

from . import api_externa
from .db import confirmar, consultar, ejecutar, modificar
from .seguridad import login_requerido, rol_requerido, usuario_actual

bp = Blueprint("agentes", __name__, url_prefix="/api/agentes")

CATEGORIAS = ("productividad", "soporte", "analisis", "contenido", "otros")

CONSULTA = (
    "SELECT a.id, a.nombre, a.descripcion, a.categoria, a.modelo, a.precio, a.endpoint_prueba, "
    "a.estado, c.nombre AS autor FROM agentes a JOIN cuentas c ON c.id = a.autor_id "
)


def modelos_disponibles() -> list:
    """Modelos que ofrece la API externa (OpenRouter o el simulador)."""
    try:
        respuesta = api_externa.get(api_externa.url("models"))
        return [m["id"] for m in respuesta.json()["data"]]
    except (api_externa.ErrorApiExterna, ValueError, KeyError):
        current_app.logger.exception("No se pudieron consultar los modelos")
        abort(502, description="La API externa no respondió.")


def _texto(datos, campo, minimo, maximo) -> str:
    valor = str(datos.get(campo, "")).strip()
    if not minimo <= len(valor) <= maximo:
        abort(400, description=f"El campo '{campo}' debe tener entre {minimo} y {maximo} caracteres.")
    return valor


def _precio(valor) -> Decimal:
    try:
        precio = Decimal(str(valor))
        if not precio.is_finite() or not Decimal("0.01") <= precio <= 1000:
            raise InvalidOperation
        if precio != precio.quantize(Decimal("0.01")):
            raise InvalidOperation
    except InvalidOperation:
        abort(400, description="El precio debe estar entre 0.01 y 1000 USD, con máximo dos decimales.")
    return precio


def _endpoint(datos) -> str:
    # El servidor solo guarda esta dirección, nunca la visita (evita SSRF).
    direccion = _texto(datos, "endpoint_prueba", 10, 255)
    try:
        partes = urlparse(direccion)
    except ValueError:
        partes = None
    if not partes or partes.scheme not in ("http", "https") or not partes.netloc or " " in direccion:
        abort(400, description="El endpoint de prueba debe ser una dirección http o https.")
    return direccion


@bp.get("")
@login_requerido
def catalogo():
    """Solo se ven los agentes aprobados."""
    agentes = consultar(CONSULTA + "WHERE a.estado = 'aprobado' AND c.estado = 'activo' ORDER BY a.nombre")
    return jsonify(agentes=agentes, categorias=CATEGORIAS)


@bp.get("/modelos")
@rol_requerido("desarrollador")
def modelos():
    return jsonify(modelos=modelos_disponibles(), categorias=CATEGORIAS)


@bp.get("/mios")
@rol_requerido("desarrollador")
def mios():
    agentes = consultar(CONSULTA + "WHERE a.autor_id = %s ORDER BY a.id DESC", (usuario_actual()["id"],))
    return jsonify(agentes=agentes)


@bp.post("")
@rol_requerido("desarrollador")
def publicar():
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        abort(400, description="Datos no válidos.")
    nombre = _texto(datos, "nombre", 3, 80)
    descripcion = _texto(datos, "descripcion", 10, 500)
    categoria = datos.get("categoria")
    if categoria not in CATEGORIAS:
        abort(400, description="Categoría no válida.")
    modelo = datos.get("modelo")
    if modelo not in modelos_disponibles():
        abort(400, description="El modelo no está disponible.")
    precio = _precio(datos.get("precio"))
    endpoint = _endpoint(datos)

    # El autor y el estado los pone el servidor.
    ejecutar(
        "INSERT INTO agentes (autor_id, nombre, descripcion, categoria, modelo, precio, endpoint_prueba) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s)",
        (usuario_actual()["id"], nombre, descripcion, categoria, modelo, precio, endpoint),
    )
    confirmar()
    return jsonify(mensaje="Agente enviado. Será visible cuando un administrador lo apruebe."), 201


# ------------------------------------------------------------- Administrador
@bp.get("/pendientes")
@rol_requerido("admin")
def pendientes():
    return jsonify(agentes=consultar(CONSULTA + "WHERE a.estado = 'pendiente' ORDER BY a.id"))


def _resolver(id_agente, estado):
    if not modificar("UPDATE agentes SET estado = %s WHERE id = %s AND estado = 'pendiente'", (estado, id_agente)):
        abort(409, description="El agente ya no está pendiente.")
    confirmar()
    return jsonify(mensaje=f"Agente {estado}.")


@bp.post("/<int:id_agente>/aprobar")
@rol_requerido("admin")
def aprobar(id_agente):
    return _resolver(id_agente, "aprobado")


@bp.post("/<int:id_agente>/rechazar")
@rol_requerido("admin")
def rechazar(id_agente):
    return _resolver(id_agente, "rechazado")
