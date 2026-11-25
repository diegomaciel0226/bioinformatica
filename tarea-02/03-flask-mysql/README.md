# Flask y MySQL

El proyecto usa Docker Compose. Define `MYSQL_ROOT_PASSWORD` en la terminal antes de iniciarlo.

```bash
read -r -s -p 'Contraseña de MySQL: ' MYSQL_ROOT_PASSWORD
printf '\n'
export MYSQL_ROOT_PASSWORD
docker compose up --build
```

Flask queda disponible en `http://localhost:5000`. Usa la contraseña con la que se inicializó el volumen si ejecutas el proyecto con un volumen MySQL que ya existe. La consulta `SELECT` sigue pendiente en `app.py`, tal como indica el ejercicio.
