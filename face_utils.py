import cv2
import numpy as np
import base64

# Cargar el clasificador de OpenCV
face_classifier = cv2.CascadeClassifier("haarcascade_frontalface_default.xml")

def detectar_rostros_y_dibujar(imagen_bytes: bytes):
    """
    Recibe una imagen en bytes, detecta rostros y devuelve:
      - una lista de coordenadas de rostros [(x, y, w, h), ...]
      - la imagen procesada con los recuadros en formato Base64
    """

    try:
        # 1️⃣ Convertir bytes a imagen OpenCV
        npimg = np.frombuffer(imagen_bytes, np.uint8)
        img = cv2.imdecode(npimg, cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError("No se pudo decodificar la imagen")

        # 2️⃣ Convertir a escala de grises
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # 3️⃣ Detectar rostros
        rostros = face_classifier.detectMultiScale(
            gray, scaleFactor=1.1, minNeighbors=5, minSize=(40, 40)
        )

        # 4️⃣ Dibujar los recuadros
        for (x, y, w, h) in rostros:
            cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)

        # 5️⃣ Convertir la imagen con el recuadro a Base64
        _, buffer = cv2.imencode('.jpg', img)
        img_base64 = base64.b64encode(buffer).decode('utf-8')

        return rostros, img_base64

    except Exception as e:
        print(f"Error en detección facial: {e}")
        return [], None
