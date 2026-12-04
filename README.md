# AI Agent Marketplace

Proyecto del curso Seguridad en Software. Los desarrolladores publican agentes de inteligencia artificial y los usuarios los ejecutan pagando con saldo de la plataforma.

## Requisitos

- Docker Desktop (Windows o macOS) o Docker Engine con Compose v2 (Linux o WSL).
- Unos 4 GB libres en disco e Internet para la primera construcción.
- Puertos 8080 y 8025 libres.

No hace falta instalar Python, Node, MySQL ni un compilador de C++: todo corre dentro de Docker.

## Instalación y ejecución

**1. Obtener el código**, de una de estas dos formas:

```bash
git clone https://github.com/llipiterdev/ai-agent-marketplace.git
cd ai-agent-marketplace
```

o descomprimir el ZIP de la entrega y entrar en la carpeta que contiene `docker-compose.yml`. El repositorio es privado: para clonarlo hay que tener acceso.

**2. Encender Docker.** En Windows o macOS, abrir Docker Desktop. En Linux o WSL con Docker Engine: `sudo service docker start`.

**3. Crear el archivo de variables** (trae valores de ejemplo que funcionan sin cambiar nada):

```bash
cp .env.example .env
```

En Windows PowerShell: `Copy-Item .env.example .env`

**4. Construir y levantar.** La primera vez tarda varios minutos.

```bash
docker compose up --build -d
```

**5. Comprobar** con `docker compose ps -a`: `db` y `backend` deben aparecer como `healthy` y `seed` como `Exited (0)` (solo se ejecuta una vez).

- Aplicación: http://localhost:8080
- Correos que envía la aplicación: http://localhost:8025

| Para | Comando |
|---|---|
| Ver los logs | `docker compose logs -f backend` |
| Apagar | `docker compose down` |
| Borrar los datos y empezar de cero | `docker compose down -v` y luego `docker compose up --build -d` |

## Problemas comunes

| Síntoma | Solución |
|---|---|
| `Cannot connect to the Docker daemon` | Docker no está encendido (paso 2) |
| `env file ... not found` | Falta el paso 3 |
| Un puerto está ocupado | Cambiar el número de la izquierda en `ports` dentro de `docker-compose.yml` |
| El ingreso responde con error 429 | Hubo más de 10 intentos en un minuto; esperar un momento |
| WSL con `networkingMode=mirrored` y Docker Engine: Windows no abre `localhost:8080` | En WSL: `sudo iptables -t nat -I PREROUTING -i loopback0 -j ACCEPT` (se repite al reiniciar WSL) |

## Cuentas de prueba

Las contraseñas son las variables `ADMIN_PASSWORD` y `SEED_PASSWORD` del archivo `.env`.

| Rol | Correos | Contraseña |
|---|---|---|
| Administrador | admin@plantilla.test, admin2@marketplace.test | `ADMIN_PASSWORD` |
| Desarrollador | dev1@marketplace.test, dev2@marketplace.test | `SEED_PASSWORD` |
| Empresa | empresa1@marketplace.test, empresa2@marketplace.test | `SEED_PASSWORD` |
| Solicitudes pendientes | pendiente1@marketplace.test, pendiente2@marketplace.test | `SEED_PASSWORD` |

Las cuentas de desarrollador y empresa arrancan con 50 USD. Hay dos agentes aprobados y uno pendiente.

## Cómo recorrer los flujos

1. **Registro:** crear una cuenta en "Registrarse". Si la descripción tiene 30 caracteres o más, el robot la aprueba en un minuto; si no, la aprueba el administrador en "Solicitudes". Llega un correo con la API key.
2. **Referidos:** copiar el código del "Panel" y usarlo al registrar otra cuenta. Al aprobarse, el referidor recibe 5 USD.
3. **Catálogo:** con un desarrollador, publicar en "Mis agentes". El administrador lo aprueba en "Solicitudes" y aparece en "Catálogo".
4. **Ejecución:** en "Catálogo", escribir un prompt y ejecutar. Se descuenta el saldo y queda en "Historial".
5. **Programadas:** en "Programadas", crear una recurrente (cada minuto, hora, día o semana) o condicional (cuando el saldo supere un valor; se dispara una vez cada vez que se cumple).
6. **Transferencias:** en "Transferencias", enviar saldo al correo de otro usuario.

## Uso de la API con la API key

La llave llega por correo al aprobar la cuenta o se genera desde el panel. Las cuentas de prueba deben generarla en el panel.

```bash
curl -H "Authorization: Bearer mk_SU_LLAVE" http://localhost:8080/api/v1/agentes
curl -H "Authorization: Bearer mk_SU_LLAVE" -H "Content-Type: application/json" \\
     -d '{"prompt": "Hola"}' http://localhost:8080/api/v1/agentes/1/ejecutar
curl -H "Authorization: Bearer mk_SU_LLAVE" http://localhost:8080/api/v1/ejecuciones
```

## Arquitectura

```
Navegador -> web (nginx + Vue) -> /api -> backend (Flask) -> db (MySQL)
                                              |-> mailpit (correo)
                                              |-> mock-api (OpenRouter simulado)
worker y worker-despacho (robot en C++) -> backend /api/internal
```

| Servicio | Función |
|---|---|
| `web` | Sirve la interfaz y redirige `/api` al backend |
| `backend` | Lógica de negocio |
| `db` | Base de datos |
| `seed` | Crea las cuentas y datos de prueba al arrancar |
| `worker` | Robot que aprueba solicitudes cada minuto |
| `worker-despacho` | Robot que lanza las ejecuciones programadas cada segundo |
| `mailpit` | Captura los correos; no envía nada a Internet |
| `mock-api` | Simula la API de OpenRouter |

## Estructura del código

```
backend/app/
  __init__.py             Crea la aplicación y registra las rutas
  config.py, db.py        Configuración y base de datos
  seguridad.py            Control de sesión y roles
  validaciones.py         Validaciones compartidas
  cuentas.py              Aprobación, API key, referidos y saldo
  ejecuciones.py          Cobro, llamada al modelo e historial
  programadas.py          Despacho de programaciones
  correo.py, api_externa.py
  rutas_*.py              Un archivo de rutas por módulo
  seed.py                 Datos de prueba
database/init/            Tablas, un archivo por módulo
frontend/src/views/       Una pantalla por archivo
worker/src/robot.cpp      Robot en C++
casos/                    Enunciados y configuración del caso
```

## Seguridad aplicada

- Contraseñas con hash y sal; de la API key solo se guarda el hash.
- Consultas con parámetros.
- Permisos por rol y por dueño comprobados en el servidor.
- Cookie de sesión `HttpOnly` y `SameSite=Lax`; cabeceras de seguridad y límite de intentos de ingreso.
- Cobros y transferencias seguros ante peticiones simultáneas.
- El robot no ejecuta comandos del sistema y compila con protecciones.
