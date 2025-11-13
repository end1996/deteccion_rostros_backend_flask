from db import get_connection

def obtener_usuario_y_tramites(usuario_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM Usuarios WHERE id = %s", (usuario_id,))
    usuario = cursor.fetchone()

    cursor.execute("SELECT * FROM Tramites WHERE usuario_id = %s", (usuario_id,))
    tramites = cursor.fetchall()

    cursor.close()
    conn.close()

    return usuario, tramites
