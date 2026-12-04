# Ficha de entrega

## Datos del grupo

- **Grupo:** <!-- PENDIENTE: identificador del grupo -->
- **Integrantes:** Brayan Calderon, Julian Corredor, Yerlin Maturana, GeronimoAv <!-- revisar nombres completos -->
- **Caso:** marketplace
- **Versión entregada:** rama main del repositorio
- **Fecha:** 2026-12-03

## Cómo levantar la aplicación

Ninguno adicional: seguir `GUIA_AUDITOR.md`.

## Cuentas de prueba

Todas usan la contraseña `SEED_PASSWORD` del `.env`, salvo los administradores, que usan `ADMIN_PASSWORD`.

| Rol | Correo | Datos semilla asociados |
|---|---|---|
| admin | admin@plantilla.test | |
| admin | admin2@marketplace.test | |
| desarrollador | dev1@marketplace.test | 50 USD, agentes "Resumidor" (aprobado) y "Analista lento" (pendiente) |
| desarrollador | dev2@marketplace.test | 50 USD, agente "Eco de soporte" (aprobado) |
| empresa | empresa1@marketplace.test | 50 USD |
| empresa | empresa2@marketplace.test | 50 USD |
| pendientes | pendiente1@marketplace.test, pendiente2@marketplace.test | Sin descripción, para aprobar a mano |

## Estado de los módulos

| Módulo | Estado | Observaciones |
|---|---|---|
| Registro y verificación | completo | Panel de administrador, API key por correo, referidos y robot en C++ |
| Catálogo de agentes | completo | El endpoint de prueba se guarda y se muestra; el servidor no lo llama |
| Ejecución de agentes | completo | Por API key y desde la interfaz, contra el OpenRouter simulado |
| Ejecuciones programadas | completo | Recurrentes y condicionales, robot en C++ cada segundo |
| Transferencias de crédito | completo | Con historial |

## Limitaciones conocidas

- Funciona con el simulador de OpenRouter; las respuestas no son de una IA real.
- No usa HTTPS (entorno local).
- No hay opción para editar o retirar un agente ya publicado.
- El autor de un agente no recibe el pago de las ejecuciones.
