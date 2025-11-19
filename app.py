import sqlite3
import pandas as pd
from flask import Flask, request, jsonify, render_template, send_file, redirect, url_for
from datetime import datetime
from io import BytesIO # Para manejar el archivo CSV en memoria

app = Flask(__name__)
DATABASE = 'zung_data.db'

# --- Configuración de la Base de Datos ---

def get_db():
    """Conecta a la base de datos."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Inicializa la estructura de la base de datos."""
    with app.app_context():
        db = get_db()
        cursor = db.cursor()
        # Nombres de las columnas de respuestas (Q1 a Q20)
        q_cols = ", ".join([f"Q{i} INTEGER NOT NULL" for i in range(1, 21)])

        # Creamos la tabla con todos los campos solicitados
        cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS resultados (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                renipress TEXT,
                nombre_gestante TEXT,
                dni TEXT,
                fecha_nacimiento TEXT,
                edad INTEGER,
                establecimiento_salud TEXT,
                residencia TEXT,
                grado_instruccion TEXT,
                ocupacion TEXT,
                tipo_seguro TEXT,
                fecha_evaluacion TEXT,
                nombre_evaluador TEXT,
                perfil_profesional TEXT,
                {q_cols},
                resultado_final INTEGER NOT NULL,
                diagnostico TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            );
        """)
        db.commit()

# Inicializar la DB al iniciar la aplicación
init_db()

# --- Rutas de la Aplicación ---

@app.route('/')
def index():
    """Muestra el formulario del cuestionario."""
    return render_template('index.html') # Usaremos el HTML actualizado en una carpeta 'templates'

@app.route('/guardar', methods=['POST'])
def guardar_resultados():
    """Recibe y guarda los resultados del cuestionario."""
    try:
        data = request.json
        db = get_db()
        cursor = db.cursor()

        # Separar datos personales y respuestas del cuestionario
        datos_personales = {k: data[k] for k in data if not k.startswith('Q')}
        respuestas_zung = {k: data[k] for k in data if k.startswith('Q')}
        
        # Validar que tengamos las 20 respuestas
        if len(respuestas_zung) != 20:
             return jsonify({'status': 'error', 'message': 'Faltan respuestas del cuestionario.'}), 400

        # Calcular Resultado Final y Diagnóstico
        resultado_final = sum(respuestas_zung.values())
        diagnostico_texto = get_diagnostico(resultado_final)

        # Preparar la sentencia SQL para inserción
        columnas = list(datos_personales.keys()) + list(respuestas_zung.keys()) + ['resultado_final', 'diagnostico', 'fecha_evaluacion']
        valores = list(datos_personales.values()) + list(respuestas_zung.values()) + [resultado_final, diagnostico_texto, datetime.now().strftime('%Y-%m-%d')]
        
        placeholders = ', '.join(['?' for _ in columnas])
        column_names = ', '.join(columnas)
        
        # Insertar datos
        cursor.execute(f"INSERT INTO resultados ({column_names}) VALUES ({placeholders})", valores)
        db.commit()

        return jsonify({
            'status': 'ok',
            'resultado': resultado_final,
            'diagnostico': diagnostico_texto,
            'message': 'Resultados guardados correctamente.'
        })

    except Exception as e:
        print(f"Error al guardar: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

def get_diagnostico(score):
    """Lógica de diagnóstico basada en la puntuación de Zung."""
    if score < 45:
        return "Dentro de los límites normales. No hay ansiedad presente."
    elif score <= 59:
        return "Presencia de Ansiedad mínima a moderada."
    elif score <= 74:
        return "Presencia de Ansiedad marcada a severa."
    else:
        return "Presencia de ansiedad en grado máximo."

# --- Intranet y Descarga de Resultados ---

@app.route('/resultados')
def ver_resultados():
    """Muestra la tabla de resultados (Intranet)."""
    # En una aplicación real, aquí se implementaría la autenticación (login)
    db = get_db()
    cursor = db.cursor()
    resultados = cursor.execute('SELECT * FROM resultados ORDER BY timestamp DESC').fetchall()
    
    # Obtener nombres de las columnas para los encabezados de la tabla
    column_names = [description[0] for description in cursor.description]
    
    return render_template('resultados.html', resultados=resultados, column_names=column_names)

@app.route('/descargar_excel')
def descargar_excel():
    """Genera y descarga el archivo Excel (CSV)."""
    conn = get_db()
    # Leer toda la tabla en un DataFrame de pandas
    df = pd.read_sql_query("SELECT * FROM resultados", conn)

    # Renombrar columnas para los encabezados solicitados en el Excel
    column_map = {
        'renipress': 'Código RENIPRESS del Establecimiento',
        'nombre_gestante': 'NOMBRE Y APELLIDOS DE LA GESTANTE',
        'dni': 'DNI',
        'fecha_nacimiento': 'FECHA DE NACIMIENTO',
        'edad': 'EDAD',
        'establecimiento_salud': 'ESTABLECIMIENTO DE SALUD AL QUE PERTENECE LA PACIENTE',
        'residencia': 'PROVINCIA / DISTRITO DE RESIDENCIA ACTUAL',
        'grado_instruccion': 'GRADO DE INSTRUCCION',
        'ocupacion': 'OCUPACION',
        'tipo_seguro': 'TIPO DE SEGURO',
        'fecha_evaluacion': 'FECHA DE EVALUACIÓN',
        'nombre_evaluador': 'NOMBRE DEL EVALUADOR',
        'perfil_profesional': 'PERFIL PROFESIONAL DEL EVALUADOR',
        'Q1': '1. Me siento más nervioso y ansioso que de costumbre',
        # ... (Agregar el resto de Q2 a Q20 siguiendo el patrón)
        'Q2': '2. Me siento con temor sin razón',
        'Q3': '3. Despierto con facilidad o siento pánico',
        'Q4': '4. Me siento como si fuera a reventar y partirme en pedazos',
        'Q5': '5. Siento que todo está bien y que nada malo puede sucederme',
        'Q6': '6. Me tiemblan los brazos y las piernas',
        'Q7': '7. Me mortifican dolores de cabeza, cuello o cintura',
        'Q8': '8. Me siento débil y me canso fácilmente',
        'Q9': '9. Me siento tranquilo y puedo permanecer en calma fácilmente',
        'Q10': '10. Puedo sentir que me late muy rápido el corazón',
        'Q11': '11. Sufro de mareos',
        'Q12': '12. Sufro de desmayos o siento que me voy a desmayar',
        'Q13': '13. Puedo inspirar y expirar fácilmente',
        'Q14': '14. Se me adormecen o hincan los dedos de las manos y pies',
        'Q15': '15. Sufro de molestias estomacales o indigestión',
        'Q16': '16. Orino con mucha frecuencia',
        'Q17': '17. Generalmente mis manos están secas y calientes',
        'Q18': '18. Siento bochornos',
        'Q19': '19. Me quedo dormido con facilidad y descanso bien durante la noche',
        'Q20': '20. Tengo pesadillas',
        'resultado_final': 'Resultado',
        'diagnostico': 'Diagnóstico'
    }
    
    # Aplicar el mapeo de nombres
    df = df.rename(columns=column_map)
    
    # Eliminar columnas no necesarias (como 'id' y 'timestamp')
    df = df.drop(columns=['id', 'timestamp'], errors='ignore')

    # Generar el archivo CSV en memoria
    output = BytesIO()
    # Usamos separator=';' para que sea más fácil de abrir en Excel en algunos países
    df.to_csv(output, index=False, encoding='utf-8-sig', sep=';')
    output.seek(0)

    # Enviar el archivo al navegador
    filename = f"Resultados_Zung_{datetime.now().strftime('%Y%m%d')}.csv"
    return send_file(output, 
                     mimetype='text/csv',
                     as_attachment=True,
                     download_name=filename)

if __name__ == '__main__':
    print("Iniciando Flask server en http://127.0.0.1:5000/")
    # Quitar el modo debug y el puerto para no revelar información
    # app.run(debug=True)
    app.run(debug=True, port=5000)

# El login lo omití para simplicidad, puedes usar la ruta /resultados como la 'intranet'