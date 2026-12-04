"""Ejecución de agentes: cobro, llamada a la API externa e historial."""
from flask import abort, current_app
from werkzeug.exceptions import HTTPException

from . import api_externa
from .cuentas import abonar
from .db import confirmar, consultar, ejecutar, modificar

MAX_PROMPT = 2000


class SaldoInsuficiente(HTTPException):
    # Werkzeug no trae el error 402, así que se define aquí.
    code = 402
    description = "Saldo insuficiente."


def validar_prompt(valor) -> str:
    prompt = valor.strip() if isinstance(valor, str) else ""
    if not 1 <= len(prompt) <= MAX_PROMPT:
        abort(400, description=f"El prompt debe tener entre 1 y {MAX_PROMPT} caracteres.")
    return prompt


def buscar_agente(id_agente: int) -> dict:
    agente = consultar(
        "SELECT a.id, a.nombre, a.descripcion, a.modelo, a.precio FROM agentes a "
        "JOIN cuentas c ON c.id = a.autor_id "
        "WHERE a.id = %s AND a.estado = 'aprobado' AND c.estado = 'activo'",
        (id_agente,),
        uno=True,
    )
    if not agente:
        abort(404, description="El agente no existe o no está disponible.")
    return agente


def _llamar_modelo(agente: dict, prompt: str) -> str:
    cuerpo = {
        "model": agente["modelo"],
        "messages": [
            {"role": "system", "content": agente["descripcion"]},
            {"role": "user", "content": prompt},
        ],
    }
    respuesta = api_externa.post(api_externa.url("chat/completions"), cuerpo)
    respuesta.raise_for_status()
    return str(respuesta.json()["choices"][0]["message"]["content"])


def ejecutar_agente(id_cuenta: int, id_agente: int, prompt: str, origen: str) -> dict:
    agente = buscar_agente(id_agente)
    precio = agente["precio"]

    # 1. Cobro. La condición "saldo >= precio" va en el mismo UPDATE, así dos
    #    peticiones al tiempo no pueden dejar el saldo en negativo.
    if not modificar(
        "UPDATE cuentas SET saldo = saldo - %s WHERE id = %s AND saldo >= %s", (precio, id_cuenta, precio)
    ):
        raise SaldoInsuficiente()
    ejecutar(
        "INSERT INTO movimientos (cuenta_id, tipo, monto, detalle) VALUES (%s, 'ejecucion', %s, %s)",
        (id_cuenta, -precio, f"Ejecución de {agente['nombre']}"),
    )
    id_ejecucion = ejecutar(
        "INSERT INTO ejecuciones (cuenta_id, agente_id, costo, origen) VALUES (%s, %s, %s, %s)",
        (id_cuenta, id_agente, precio, origen),
    )
    confirmar()

    # 2. Llamada al modelo. Si falla se devuelve el dinero.
    try:
        texto = _llamar_modelo(agente, prompt)
    except Exception:
        current_app.logger.exception("Falló la ejecución %s", id_ejecucion)
        ejecutar("UPDATE ejecuciones SET estado = 'fallida' WHERE id = %s", (id_ejecucion,))
        abonar(id_cuenta, precio, "reembolso", f"Reembolso de la ejecución #{id_ejecucion}")
        confirmar()
        abort(502, description="La API externa falló. No se hizo el cobro.")

    ejecutar(
        "UPDATE ejecuciones SET estado = 'completada', resumen = %s WHERE id = %s", (texto[:300], id_ejecucion)
    )
    confirmar()
    return {"id": id_ejecucion, "agente": agente["nombre"], "costo": precio, "resultado": texto}


def historial(id_cuenta: int) -> list:
    return consultar(
        "SELECT e.id, a.nombre AS agente, e.costo, e.origen, e.estado, e.resumen, e.creado_en "
        "FROM ejecuciones e JOIN agentes a ON a.id = e.agente_id "
        "WHERE e.cuenta_id = %s ORDER BY e.id DESC LIMIT 100",
        (id_cuenta,),
    )
