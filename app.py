from flask import Flask, request, jsonify
from flask_cors import CORS
from utils.image_utils import read_image_from_request
from services.face_service import detectar_rostros, dibujar_recuadros
from services.user_service import obtener_usuario_y_tramites

app = Flask(__name__)
CORS(app)

@app.route("/api/identificar", methods=["POST"])
def identificar():
    if "imagen" not in request.files:
        return jsonify({"error": "No se envió ninguna imagen"}), 400

    imagen_file = request.files["imagen"]

    try:
        img = read_image_from_request(imagen_file)
        rostros = detectar_rostros(img)

        if not len(rostros):
            return jsonify({"error": "No se detectó ningún rostro en la imagen"}), 404

        img_base64 = dibujar_recuadros(img, rostros)
        usuario_id = 1  # Demo

        usuario, tramites = obtener_usuario_y_tramites(usuario_id)
        if not usuario:
            return jsonify({"error": "Usuario no encontrado"}), 404

        return jsonify({
            "usuario": usuario,
            "tramites": tramites,
            "imagen_detectada": img_base64
        })

    except Exception as e:
        print(f"Error procesando la imagen: {e}")
        return jsonify({"error": "Error interno del servidor"}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
