"""Despacho de ejecuciones programadas (lo pide el robot)."""
from werkzeug.exceptions import HTTPException, NotFound

from . import ejecuciones
from .db import confirmar, consultar, ejecutar, modificar

# Una programación recurrente está lista cuando llega su hora. Una condicional,
# cuando el saldo supera el umbral y está "armada".
LISTA = (
    "p.activa AND c.estado = 'activo' AND ("
    "(p.tipo = 'recurrente' AND p.proxima <= NOW()) OR "
    "(p.tipo = 'condicional' AND p.armada AND c.saldo > p.umbral))"
)


def pendientes() -> list:
    # Las condicionales se vuelven a armar cuando el saldo baja del umbral.
    # Así se disparan una vez por cada vez que se cumple, no cada segundo.
    modificar(
        "UPDATE programaciones p JOIN cuentas c ON c.id = p.cuenta_id SET p.armada = TRUE "
        "WHERE p.tipo = 'condicional' AND NOT p.armada AND c.saldo <= p.umbral"
    )
    confirmar()
    filas = consultar(
        f"SELECT p.id FROM programaciones p JOIN cuentas c ON c.id = p.cuenta_id WHERE {LISTA} ORDER BY p.id LIMIT 20"
    )
    return [f["id"] for f in filas]


def despachar(id_programacion: int) -> bool:
    # Primero se "toma" la programación en un solo UPDATE; así no se lanza dos veces.
    tomada = modificar(
        "UPDATE programaciones p JOIN cuentas c ON c.id = p.cuenta_id SET "
        "p.proxima = IF(p.tipo = 'recurrente', NOW() + INTERVAL p.intervalo SECOND, p.proxima), "
        "p.armada = IF(p.tipo = 'condicional', FALSE, p.armada), p.ultima = NOW() "
        f"WHERE p.id = %s AND {LISTA}",
        (id_programacion,),
    )
    confirmar()
    if not tomada:
        return False

    p = consultar("SELECT cuenta_id, agente_id, prompt FROM programaciones WHERE id = %s", (id_programacion,), uno=True)
    activa = True
    try:
        r = ejecuciones.ejecutar_agente(p["cuenta_id"], p["agente_id"], p["prompt"], "programada")
        resultado = f"Completada (ejecución #{r['id']})"
    except HTTPException as error:
        resultado = error.description
        # Si el agente ya no existe, no tiene sentido seguir intentando.
        activa = not isinstance(error, NotFound)
    ejecutar(
        "UPDATE programaciones SET ultimo_resultado = %s, activa = activa AND %s WHERE id = %s",
        (resultado[:200], activa, id_programacion),
    )
    confirmar()
    return True
