"""Registro, inicio y cierre de sesión."""
import re

from flask import Blueprint, abort, current_app, jsonify, request, session

from werkzeug.security import check_password_hash, generate_password_hash

from . import correo, cuentas
from .db import confirmar, consultar, ejecutar
from .seguridad import login_requerido, usuario_actual

bp = Blueprint("auth", __name__, url_prefix="/api/auth")


FORMATO_EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")

# Hash de relleno: así el ingreso tarda parecido aunque el correo no exista.
HASH_FALSO = generate_password_hash("no-existe")


def _datos() -> dict:
    # Solo se acepta JSON. Un formulario enviado desde otro sitio no puede usarlo.
    datos = request.get_json(silent=True)
    return datos if isinstance(datos, dict) else {}


@bp.post("/registro")
def registro():
    datos = _datos()
    nombre = str(datos.get("nombre", "")).strip()
    email = str(datos.get("email", "")).strip().lower()
    password = str(datos.get("password", ""))
    rol = datos.get("rol", "")
    descripcion = str(datos.get("descripcion", "")).strip()
    codigo = str(datos.get("codigo_referido", "")).strip().upper()

    if not nombre or len(nombre) > 120 or not nombre.isprintable():
        abort(400, description="El nombre es obligatorio (máximo 120 caracteres).")
    if len(email) > 254 or not FORMATO_EMAIL.fullmatch(email):
        abort(400, description="El correo no es válido.")
    if not 8 <= len(password) <= 128:
        abort(400, description="La contraseña debe tener entre 8 y 128 caracteres.")

    # El rol se valida en el servidor: nadie puede registrarse como administrador.
    roles = current_app.config["CASO"]["roles"]
    if not isinstance(rol, str) or not roles.get(rol, {}).get("registro_publico"):
        abort(400, description="Tipo de cuenta no válido.")

    if len(descripcion) > 500:
        abort(400, description="La descripción admite máximo 500 caracteres.")

    referido_por = None
    if codigo:
        referidor = consultar(
            "SELECT id FROM cuentas WHERE codigo_referido = %s AND estado = 'activo'", (codigo[:16],), uno=True
        )
        if not referidor:
            abort(400, description="El código de referido no existe.")
        referido_por = referidor["id"]

    if consultar("SELECT id FROM cuentas WHERE email = %s", (email,), uno=True):
        return jsonify(error="El correo ya está registrado."), 409

    estado = "pendiente" if roles[rol].get("requiere_aprobacion") else "activo"
    ejecutar(
        "INSERT INTO cuentas (nombre, email, password_hash, rol, estado, descripcion, referido_por, codigo_referido) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
        (nombre, email, generate_password_hash(password), rol, estado, descripcion, referido_por,
         cuentas.nuevo_codigo() if estado == "activo" else None),
    )
    confirmar()

    texto = (
        "Su cuenta fue creada y quedó pendiente de aprobación."
        if estado == "pendiente"
        else "Su cuenta fue creada y ya puede iniciar sesión."
    )
    correo.enviar(email, "Registro recibido", f"Hola {nombre}. {texto}")
    return jsonify(mensaje=texto), 201


@bp.post("/ingresar")
def ingresar():
    datos = _datos()
    email = str(datos.get("email", "")).strip().lower()
    password = str(datos.get("password", ""))

    cuenta = consultar("SELECT * FROM cuentas WHERE email = %s", (email,), uno=True)
    guardado = cuenta["password_hash"] if cuenta else HASH_FALSO
    if not check_password_hash(guardado, password) or not cuenta:
        return jsonify(error="Correo o contraseña incorrectos."), 401
    if cuenta["estado"] != "activo":
        return jsonify(error=f"La cuenta está en estado '{cuenta['estado']}'."), 403

    # Se limpia la sesión anterior y solo se guarda el id.
    session.clear()
    session.permanent = True
    session["id_cuenta"] = cuenta["id"]
    return jsonify(usuario=usuario_actual())


@bp.post("/salir")
def salir():
    session.clear()
    return jsonify(mensaje="Sesión cerrada.")


@bp.get("/yo")
@login_requerido
def yo():
    return jsonify(usuario=usuario_actual())
