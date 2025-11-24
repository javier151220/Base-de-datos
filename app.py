from flask import Flask, jsonify, render_template, request
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime

app = Flask(__name__)

DB_CONFIG = {
    'host': 'localhost',
    'database': 'Base de datos javier',
    'user': 'postgres',
    'password': '123456',
    'port': 5432
}

def conectar_bd():
    try:
        conexion = psycopg2.connect(**DB_CONFIG)
        return conexion
    except psycopg2.Error as e:
        print(f"Error al conectar a la base de datos: {e}")
        return None

def crear_tabla_si_no_existe():
    conexion = conectar_bd()
    if conexion:
        cursor = conexion.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS contactoss (
                id SERIAL PRIMARY KEY,
                nombre VARCHAR(100) NOT NULL,
                apellido VARCHAR(100),
                direccion VARCHAR(200),
                telefono VARCHAR(50),
                correo VARCHAR(100) NOT NULL,
                mensaje TEXT,
                creado TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        conexion.commit()
        cursor.close()
        conexion.close()

crear_tabla_si_no_existe()

@app.route('/')
def inicio():
    return render_template('index.html')

@app.route('/formulario', methods=['POST'])
def guardar_contacto():
    conexion = None
    cursor = None
    try:
        conexion = conectar_bd()
        if conexion is None:
            return jsonify({'error': 'No se pudo conectar a la base de datos'}), 500

        datos = request.form
        nombre = datos.get('nombre', '').strip()
        apellido = datos.get('apellido', '').strip()
        direccion = datos.get('direccion', '').strip()
        telefono = datos.get('telefono', '').strip()
        correo = datos.get('correo', '').strip()
        mensaje = datos.get('mensaje', '').strip()

        if not nombre or not correo:
            return jsonify({'error': 'Nombre y correo son obligatorios'}), 400

        cursor = conexion.cursor()
        cursor.execute("""
            INSERT INTO contactoss (nombre, apellido, direccion, telefono, correo, mensaje)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id;
        """, (nombre, apellido, direccion, telefono, correo, mensaje))

        contacto_id = cursor.fetchone()[0]
        conexion.commit()

        return jsonify({'mensaje': 'Contacto guardado exitosamente', 'id': contacto_id}), 201

    except Exception as e:
        print(f"Error al guardar el contacto: {e}")
        return jsonify({'error': str(e)}), 500

    finally:
        if cursor:
            cursor.close()
        if conexion:
            conexion.close()

@app.route('/ver-contactos', methods=['GET'])
def ver_contactos():
    conexion = None
    cursor = None
    try:
        conexion = conectar_bd()
        if conexion is None:
            return jsonify({'error': 'No se pudo conectar a la base de datos'}), 500

        cursor = conexion.cursor(cursor_factory=RealDictCursor)
        cursor.execute("""
            SELECT id, nombre, apellido, direccion, telefono, correo, mensaje, creado
            FROM contactoss
            ORDER BY creado DESC;
        """)
        contactos = cursor.fetchall()
        for c in contactos:
            if c['creado']:
                c['creado'] = c['creado'].strftime('%Y-%m-%d %H:%M:%S')

        return jsonify(contactos), 200

    except Exception as e:
        print(f"Error al obtener contactos: {e}")
        return jsonify({'error': str(e)}), 500

    finally:
        if cursor:
            cursor.close()
        if conexion:
            conexion.close()

if __name__ == '__main__':
    print("Iniciando servidor Flask...")
    app.run(debug=True, host='0.0.0.0', port=5000)

