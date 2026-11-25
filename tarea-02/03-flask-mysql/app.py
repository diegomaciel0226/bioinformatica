
import os

from flask import Flask, render_template
import mysql.connector

app = Flask(__name__)

print("Valor de __name__:", __name__)
print("Ruta raíz detectada por Flask:", app.root_path)
print("Carpeta de templates:", app.template_folder)
print("Carpeta static:", app.static_folder)


def get_db_connection():
    return mysql.connector.connect(
        host="db",
        user="root",
        password=os.environ["MYSQL_ROOT_PASSWORD"],
        database="test_db"
    )


@app.route("/")
def usuarios():
    conexion = get_db_connection()
    cursor = conexion.cursor()

    # Escribe aquí la consulta SELECT que recupere
    # las columnas nombre y edad de la tabla usuarios.
    # Ejemplo equivalente:
    # cursor.execute("SELECT nombre, precio FROM productos")

    resultados = cursor.fetchall()

    cursor.close()
    conexion.close()

    return render_template(
        "usuarios.html",
        usuarios=resultados
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0")
