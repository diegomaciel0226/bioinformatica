# Flask y MySQL en Docker Compose

Flask consulta `usuarios` por el nombre de servicio `db`. MySQL arranca con un archivo SQL de solo lectura y conserva los datos en un volumen administrado por Compose. Flask recibe las credenciales de un usuario de aplicación. El chequeo de salud consulta la tabla inicializada antes del arranque de Flask.

Desde esta carpeta, crea el archivo local `.env` únicamente si todavía no existe:

```bash
if [ ! -e .env ]; then
  umask 077
  {
    printf 'MYSQL_ROOT_PASSWORD=%s\n' "$(openssl rand -hex 24)"
    printf 'MYSQL_PASSWORD=%s\n' "$(openssl rand -hex 24)"
    printf 'MYSQL_USER=portafolio\nWEB_PORT=15000\n'
  } > .env
fi
docker compose --project-name clase02flask --env-file .env config --quiet
docker compose --project-name clase02flask --env-file .env build web
docker compose --project-name clase02flask --env-file .env up -d --wait
docker compose --project-name clase02flask --env-file .env ps
curl -fsS --retry 8 --retry-all-errors --retry-delay 1 --max-time 8 http://127.0.0.1:15000/
```

Usa un nombre de proyecto propio si `clase02flask` ya existe. En esta copia el puerto interno 5000 se publica en la interfaz local. El README usa el externo 15000 para evitar el servicio anterior que ocupa 5000. El archivo `.env.example` documenta los nombres y deja vacías las contraseñas. Mantén `.env` fuera de Git y del contexto de Docker.

La página muestra Ana, Carlos y Laura. Para comprobar el volumen, consulta las filas, reinicia el servicio y espera a que vuelva a estar sano antes de consultar de nuevo:

```bash
docker compose --project-name clase02flask --env-file .env restart db
docker compose --project-name clase02flask --env-file .env up -d --wait
curl -fsS --retry 8 --retry-all-errors --retry-delay 1 --max-time 8 http://127.0.0.1:15000/
```

Las filas permanecen en el volumen del proyecto. Los valores de `.env` deben seguir siendo los mismos al reiniciar una base que ya se inicializó.
