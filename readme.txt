# Contador de Retos – Discord Bot

Bot de Discord que muestra un contador de días sin que un usuario se haya llevado un reto.
Incluye botón persistente, contador automático por fecha y registro de regaños.

## Características
- Mensaje fijo con botón
- Contador de días automático
- Contador de regaños acumulados
- Solo el GM puede reiniciar
- Persistente usando PostgreSQL (Railway)

## Variables de entorno

- DISCORD_TOKEN
- CHANNEL_ID
- GM_USER_ID
- TARGET_NAME
- DATABASE_URL (creada automáticamente por Railway)

## Deploy en Railway

1. Crear un proyecto nuevo
2. Añadir PostgreSQL Plugin
3. Configurar variables de entorno
4. Conectar repositorio
5. Deploy

## Requisitos

- Python 3.11
