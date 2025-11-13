# Backend Flask — Detección Facial

Este documento describe la arquitectura y el propósito de cada componente del backend contenido en `M:\\Proyectos\\backend-flask`. Está centrado en explicar qué hace cada archivo/módulo y cómo se integran para ofrecer la funcionalidad de detección de rostros.

## Resumen funcional

La aplicación expone un endpoint HTTP que recibe una imagen, detecta rostros usando OpenCV (clasificador Haar Cascade) y devuelve información sobre los rostros detectados junto con la imagen resultante (codificada en Base64).

## Estructura del proyecto

- `app.py` — Punto de entrada HTTP (rutas y orquestación).
- `config.py` — Configuración central (parámetros, credenciales, rutas a recursos).
- `db.py` — Funciones de conexión a la base de datos y helpers de acceso a datos.
- `haarcascade_frontalface_default.xml` — Recurso: clasificador Haar para detección frontal de rostros.
- `services/` — Lógica de negocio y procesamiento de imágenes:
  - `services/face_service.py` — Implementa la interacción directa con OpenCV y funciones para detectar y marcar rostros.
  - `services/face_utils.py` — Funciones auxiliares para trabajar con imágenes en formatos no nativos (bytes, Base64) y reutilizar `face_service`.
  - `services/user_service.py` — Funciones para consultar datos de usuarios y datos asociados (consultas a la BD).
- `utils/` — Utilidades generales:
  - `utils/image_utils.py` — Decodificación/lectura de imágenes desde requests y codificación a Base64.
- `faces/` — Carpeta opcional para almacenar imágenes de entrada/salida o ejemplos.

## Arquitectura (capas)

- Capa API / Presentación:
  - Archivo: `app.py`.
  - Responsabilidad: Exponer rutas HTTP, validar requests (presencia de archivo), orquestar el flujo (leer imagen → detectar → dibujar → consultar datos → responder JSON).

- Capa de Servicios:
  - Archivos: `services/face_service.py`, `services/face_utils.py`, `services/user_service.py`.
  - Responsabilidad: Encapsular la lógica de detección (OpenCV), transformar formatos de imagen y acceder a datos de negocio (BD).

- Capa de Utilidades:
  - Archivo: `utils/image_utils.py`.
  - Responsabilidad: Funciones reutilizables de E/S de imágenes (leer desde `multipart/form-data`, codificar/decodificar Base64).

- Persistencia:
  - Archivo: `db.py`.
  - Responsabilidad: Proveer conexiones y helpers para consultas a la base de datos, según la configuración en `config.py`.

## Detalle por archivo / módulo

- `app.py`
  - Define rutas HTTP (por ejemplo `POST /api/identificar`).
  - Flujo típico de la ruta `identificar`:
    1. Validar que el request contiene un archivo en el campo esperado (por ejemplo `imagen`).
    2. Usar `utils.image_utils` para leer y convertir la imagen a un array compatible con OpenCV (BGR NumPy array).
    3. Llamar a `services.face_service.detectar_rostros(img)` para obtener las coordenadas de los rostros.
    4. Si se requiere devolver la imagen con recuadros, llamar a `services.face_service.dibujar_recuadros(img, rostros)` y obtener la imagen codificada en Base64.
    5. Enriquecer la respuesta con datos obtenidos vía `services.user_service` (si aplica).
    6. Devolver JSON con `ok`, `rostros` (lista de rectángulos), `imagen_detectada` (Base64) y campos de negocio (`usuario`, `tramites`, etc.).

- `services/face_service.py`
  - Inicialización:
    - Crea un objeto `cv2.CascadeClassifier` apuntando a `haarcascade_frontalface_default.xml`.
    - Comprueba que el clasificador se cargó correctamente y eleva excepción si no es así.
  - Funciones principales:
    - `detectar_rostros(img)`:
      - Asume `img` como array BGR (OpenCV).
      - Convierte la imagen a escala de grises (`cv2.cvtColor`) y ejecuta `detectMultiScale` con parámetros por defecto/ajustables (por ejemplo `scaleFactor`, `minNeighbors`, `minSize`).
      - Devuelve una lista/array de rectángulos `[x, y, w, h]` que representan cada rostro detectado.
    - `dibujar_recuadros(img, rostros)`:
      - Dibuja rectángulos verdes alrededor de cada rostro en la copia/imagen proporcionada usando `cv2.rectangle`.
      - Llama a `utils.image_utils.encode_image_to_base64(img)` para retornar la representación Base64 con prefijo `data:image/...;base64,` adecuada para incrustar en respuestas JSON o HTML.

- `services/face_utils.py` (función típica)
  - Propósito: Proveer adaptadores entre formatos (bytes/Base64/file streams) y la API de `face_service`.
  - Ejemplo de responsabilidades:
    - Decodificar bytes recibidos (por ejemplo `file.read()` o Base64) a un `np.ndarray` con `cv2.imdecode`.
    - Llamar a `face_service.detectar_rostros` y `face_service.dibujar_recuadros`.
    - Devolver una estructura compuesta: coordenadas de rostros y la imagen resultante en Base64.

- `services/user_service.py`
  - Propósito: Encapsular consultas relacionadas con usuarios y cualquier dato de negocio que la respuesta necesite.
  - Responsabilidad típica:
    - Obtener una conexión desde `db.py` y ejecutar consultas parametrizadas para recuperar `usuario` y `tramites`.
    - Devolver datos ya serializables (diccionarios/JSON-friendly) para incluirlos en la respuesta HTTP.

- `utils/image_utils.py`
  - Funciones esperadas y su comportamiento:
    - `read_image_from_request(file)`:
      - Lee los bytes del archivo subido en el request, crea un `np.frombuffer` y usa `cv2.imdecode` para convertirlos en un `ndarray` BGR compatible con OpenCV.
      - Debe validar que la decodificación fue exitosa y lanzar/retornar error informativo si la imagen está corrupta o el formato no es válido.
    - `encode_image_to_base64(img, fmt='jpg')`:
      - Usa `cv2.imencode` para codificar la imagen a bytes (`.jpg` o `.png`) y luego `base64.b64encode` para producir una cadena Base64.
      - Devuelve la cadena con el prefijo `data:image/{fmt};base64,` para facilitar su uso directo en clientes.

- `db.py` y `config.py`
  - `config.py` mantiene parámetros (cadena de conexión, timeouts, rutas relativas a recursos).
  - `db.py` expone funciones como `get_connection()` (o un pool) que `services/user_service.py` usa para ejecutar queries.

## Flujo de ejecución (resumen técnico)

1. Cliente envía `POST /api/identificar` con `multipart/form-data` y el campo `imagen`.
2. `app.py` obtiene el archivo y usa `utils.image_utils.read_image_from_request` para obtener `img: np.ndarray` en BGR.
3. `services.face_service.detectar_rostros(img)` devuelve una lista de rectángulos.
4. `services.face_service.dibujar_recuadros(img, rostros)` devuelve una imagen codificada en Base64 si se necesita incluirla en la respuesta.
5. `services.user_service` (si es invocado) obtiene y añade datos de negocio.
6. Respuesta JSON compuesta y enviada al cliente.

## Ejemplo mínimo de petición (curl / PowerShell)

```powershell
curl -X POST http://localhost:5000/api/identificar -F "imagen=@C:/ruta/a/imagen.jpg"
```

## Ejecución (PowerShell) — comandos básicos

```powershell
& .\\venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
$env:FLASK_APP = "app.py"
flask run --host=0.0.0.0 --port=5000
```

## Nota final

Este README describe únicamente la arquitectura y el propósito de cada componente del backend y cómo se interconectan para realizar la detección de rostros. No incluye sugerencias ni recomendaciones adicionales.

