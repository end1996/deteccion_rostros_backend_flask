import cv2
from utils.image_utils import encode_image_to_base64

face_classifier = cv2.CascadeClassifier("haarcascade_frontalface_default.xml")

if face_classifier.empty():
    raise Exception("No se pudo cargar haarcascade_frontalface_default.xml")

def detectar_rostros(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    rostros = face_classifier.detectMultiScale(gray, 1.1, 5, minSize=(40, 40))
    return rostros

def dibujar_recuadros(img, rostros):
    for x, y, w, h in rostros:
        cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)
    return encode_image_to_base64(img)
