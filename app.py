from flask import Flask, request, jsonify
from face_utils import detectar_rostros_y_dibujar
from flask_cors import CORS
from io import BytesIO
import base64
import cv2
import numpy as np
import mysql.connector  # Para conectarse a MySQL

# --- CONFIGURA TU BASE DE DATOS AQUÍ ---
db_config = {
    "host": "localhost",
    "user": "root",  # Tu usuario
    "password": "admin",  # <-- TU PASSWORD DE MYSQL
    "database": "municipalidad",  # <-- TU NOMBRE DE DB
}
# ----------------------------------------

# Cargar el clasificador de OpenCV (desde el archivo)
# Asegúrate de que este archivo esté en la misma carpeta
face_classifier = cv2.CascadeClassifier("haarcascade_frontalface_default.xml")
if face_classifier.empty():
    print("❌ Error: No se pudo cargar haarcascade_frontalface_default.xml")
    raise Exception("No se pudo cargar haarcascade_frontalface_default.xml")


app = Flask(__name__)
CORS(app)  # Permite que React se conecte


@app.route("/api/identificar", methods=["POST"])
def identificar():
    # 1. Recibir la imagen desde React
    if "imagen" not in request.files:
        return jsonify({"error": "No se envió ninguna imagen"}), 400

    imagen_file = request.files["imagen"]

    # 2. Procesar la imagen con OpenCV
    try:
        # Leer el archivo de imagen en memoria
        filestr = imagen_file.read()
        # Convertir a un array de numpy
        npimg = np.frombuffer(filestr, np.uint8)
        # Decodificar la imagen para que OpenCV la lea
        img = cv2.imdecode(npimg, cv2.IMREAD_COLOR)

        # Convertir a escala de grises (como en tu Ejemplo_01)
        gray_image = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # Detectar rostros
        rostros = face_classifier.detectMultiScale(
            gray_image, scaleFactor=1.1, minNeighbors=5, minSize=(40, 40)
        )

        # Dibuja los recuadros
        for x, y, w, h in rostros:
            cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)

        # Convertir la imagen con el recuadro a Base64
        _, buffer = cv2.imencode(".jpg", img)
        img_base64 = base64.b64encode(buffer).decode("utf-8")

        # 3. EL "TRUCO" ESTÁ AQUÍ
        usuario_id_a_buscar = None

        if len(rostros) > 0:
            # ¡SE DETECTÓ UNA CARA!
            # Para la demo, asumimos que es el usuario ID 1
            print("¡Se detectó un rostro! Buscando datos del ID 1...")
            usuario_id_a_buscar = 1
        else:
            # No se detectó ninguna cara
            print("No se detectó ningún rostro.")
            return jsonify({"error": "No se detectó ningún rostro en la imagen"}), 404

        # 4. Consultar la Base de Datos (si se detectó un rostro)
        if usuario_id_a_buscar:
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor(
                dictionary=True
            )  # Devuelve resultados como diccionarios

            # Buscar usuario
            cursor.execute(
                "SELECT * FROM Usuarios WHERE id = %s", (usuario_id_a_buscar,)
            )
            usuario = cursor.fetchone()

            # Buscar trámites
            cursor.execute(
                "SELECT * FROM Tramites WHERE usuario_id = %s", (usuario_id_a_buscar,)
            )
            tramites = cursor.fetchall()

            cursor.close()
            conn.close()

            if not usuario:
                return jsonify({"error": "Usuario ID 1 no encontrado en la DB"}), 404

            # 5. Devolver JSON a React
            return jsonify(
                {
                    "usuario": usuario,
                    "tramites": tramites,
                    "imagen_detectada": img_base64,
                }
            )

    except Exception as e:
        print(f"Error procesando la imagen: {e}")
        return (
            jsonify({"error": "Error interno del servidor al procesar la imagen"}),
            500,
        )


if __name__ == "__main__":
    # El backend corre en el puerto 5000
    app.run(debug=True, port=5000)
