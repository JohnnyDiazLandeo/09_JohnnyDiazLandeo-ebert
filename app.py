from flask import Flask, render_template, request, redirect, url_for, flash
import pymysql
import os
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
# Es crucial usar una clave secreta segura en un entorno real
app.secret_key = os.getenv('SECRET_KEY', 'una_clave_secreta_de_desarrollo_insegura')

# Configuración de la base de datos (usando variables de entorno por seguridad)
DB_HOST = os.getenv('DB_HOST', 'ebert-bd.clqb1rq4qjnk.us-east-1.rds.amazonaws.com')
DB_USER = os.getenv('DB_USER', 'admin')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'johnny_21f3432g3g')
DB_NAME = os.getenv('DB_NAME', 'cloudcontacts')

def get_db_connection():
    """Establece y devuelve una conexión a la base de datos."""
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor,
        # Opcional: añade timeout si es necesario
        connect_timeout=10
    )


@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        nombre = request.form.get('nombre', '').strip()
        correo = request.form.get('correo', '').strip()
        telefono = request.form.get('telefono', '').strip()
        
        # Validación básica
        if len(nombre) < 3:
            flash('El nombre debe tener al menos 3 caracteres.', 'error')
        elif not correo or '@' not in correo:
            flash('Correo electrónico inválido.', 'error')
        else:
            conn = None
            try:
                conn = get_db_connection()
                with conn.cursor() as cursor:
                    # Uso de parámetros para prevenir inyección SQL (ya lo hacías correctamente)
                    cursor.execute(
                        "INSERT INTO contactos (nombre, correo, telefono) VALUES (%s, %s, %s)",
                        (nombre, correo, telefono if telefono else None)
                    )
                conn.commit()
                flash('Contacto guardado correctamente.', 'success')
                return redirect(url_for('index'))
            except pymysql.err.IntegrityError:
                # Se lanza si hay una restricción UNIQUE (asumo que 'correo' es UNIQUE)
                flash('El correo electrónico ya está registrado.', 'error')
            except Exception as e:
                # Captura cualquier otro error de DB o conexión
                flash(f'Error al guardar el contacto: {str(e)}', 'error')
            finally:
                # ¡CORRECCIÓN CRÍTICA! Asegura que la conexión se cierre.
                if conn:
                    conn.close()

    return render_template('index.html')


@app.route('/contacts')
def contacts():
    contactos = []
    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT correo, nombre, telefono, fecha_registro FROM contactos WHERE eliminado_logico=0 ORDER BY fecha_registro DESC")
            contactos = cursor.fetchall()
    except Exception as e:
        flash(f'Error al obtener los contactos: {str(e)}', 'error')
    finally:
        # ¡CORRECCIÓN CRÍTICA! Asegura que la conexión se cierre.
        if conn:
            conn.close()
            
    return render_template('contacts.html', contactos=contactos)

# Ruta para eliminar (borrado lógico)
@app.route('/delete/<correo>', methods=['POST'])
def delete_contact(correo):
    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute("UPDATE contactos SET eliminado_logico=1 WHERE correo=%s", (correo,))
        conn.commit()
        flash('Contacto eliminado correctamente.', 'success')
    except Exception as e:
        flash(f'Error al eliminar el contacto: {str(e)}', 'error')
    finally:
        # ¡CORRECCIÓN CRÍTICA! Asegura que la conexión se cierre.
        if conn:
            conn.close()
            
    return redirect(url_for('contacts'))

# Ruta para mostrar el formulario de edición
@app.route('/edit/<correo>', methods=['GET', 'POST'])
def edit_contact(correo):
    conn = None
    
    if request.method == 'POST':
        nombre = request.form.get('nombre', '').strip()
        telefono = request.form.get('telefono', '').strip()
        
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                # Uso de parámetros para prevenir inyección SQL
                cursor.execute("UPDATE contactos SET nombre=%s, telefono=%s WHERE correo=%s", (nombre, telefono if telefono else None, correo))
            conn.commit()
            flash('Contacto editado correctamente.', 'success')
            return redirect(url_for('contacts'))
        except Exception as e:
            flash(f'Error al editar el contacto: {str(e)}', 'error')
        finally:
            # ¡CORRECCIÓN CRÍTICA! Asegura que la conexión se cierre.
            if conn:
                conn.close()

    else: # GET request
        contacto = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute("SELECT nombre, correo, telefono FROM contactos WHERE correo=%s AND eliminado_logico=0", (correo,))
                contacto = cursor.fetchone()
        except Exception as e:
            flash(f'Error al obtener el contacto: {str(e)}', 'error')
        finally:
            # ¡CORRECCIÓN CRÍTICA! Asegura que la conexión se cierre.
            if conn:
                conn.close()

        if not contacto:
            flash('Contacto no encontrado.', 'error')
            return redirect(url_for('contacts'))
            
        return render_template('edit_contact.html', contacto=contacto)

if __name__ == '__main__':
    # Nota: En producción, se recomienda no usar debug=True y servir con un WSGI (como Gunicorn).
    app.run(host='0.0.0.0', port=5000, debug=True)