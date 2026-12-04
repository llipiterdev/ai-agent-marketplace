"""Fábrica de la aplicación Flask."""
import logging

from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException

from . import db, rutas_admin, rutas_agentes, rutas_api, rutas_auth, rutas_cuenta, rutas_ejecuciones, rutas_generales, rutas_internas, rutas_programadas, rutas_transferencias
from .config import cargar_configuracion


def create_app() -> Flask:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    app = Flask(__name__)
    app.config.update(cargar_configuracion())

    app.register_blueprint(rutas_generales.bp)
    app.register_blueprint(rutas_auth.bp)
    app.register_blueprint(rutas_internas.bp)
    app.register_blueprint(rutas_admin.bp)
    app.register_blueprint(rutas_cuenta.bp)
    app.register_blueprint(rutas_agentes.bp)
    app.register_blueprint(rutas_api.bp)
    app.register_blueprint(rutas_ejecuciones.bp)
    app.register_blueprint(rutas_programadas.bp)
    app.register_blueprint(rutas_transferencias.bp)
    app.teardown_appcontext(db.cerrar)

    @app.errorhandler(HTTPException)
    def error_http(error):
        return jsonify(error=error.description or error.name), error.code

    @app.errorhandler(Exception)
    def error_inesperado(error):
        # El detalle queda en el log; al usuario no se le muestra.
        app.logger.exception("Error no controlado")
        return jsonify(error="Ocurrió un error interno."), 500

    return app
