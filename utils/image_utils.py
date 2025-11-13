import cv2
import numpy as np
import base64

def read_image_from_request(imagen_file):
    filestr = imagen_file.read()
    npimg = np.frombuffer(filestr, np.uint8)
    return cv2.imdecode(npimg, cv2.IMREAD_COLOR)

def encode_image_to_base64(img):
    _, buffer = cv2.imencode(".jpg", img)
    return base64.b64encode(buffer).decode("utf-8")
