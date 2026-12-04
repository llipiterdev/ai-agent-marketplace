"""Validaciones que usan varios módulos."""
from decimal import Decimal, InvalidOperation

from flask import abort


def monto(valor, campo: str, maximo: int) -> Decimal:
    """Valor en USD entre 0.01 y el máximo, con máximo dos decimales."""
    try:
        numero = Decimal(str(valor))
        if not numero.is_finite() or not Decimal("0.01") <= numero <= maximo:
            raise InvalidOperation
        if numero != numero.quantize(Decimal("0.01")):
            raise InvalidOperation
    except InvalidOperation:
        abort(400, description=f"El campo '{campo}' debe estar entre 0.01 y {maximo} USD, con máximo dos decimales.")
    return numero
