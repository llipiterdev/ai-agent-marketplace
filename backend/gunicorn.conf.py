# Servidor de aplicación para el backend (reemplaza al servidor de desarrollo de Flask).
import os
import secrets

# Si no se define SECRET_KEY se genera una al arrancar (las sesiones se cierran al reiniciar).
if not os.environ.get("SECRET_KEY"):
    os.environ["SECRET_KEY"] = secrets.token_hex(32)

bind = "0.0.0.0:8000"
workers = 2
threads = 2
timeout = 30
accesslog = "-"
errorlog = "-"
loglevel = "info"
