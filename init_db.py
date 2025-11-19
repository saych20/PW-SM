import sqlite3


DDL = """
CREATE TABLE IF NOT EXISTS resultados_zung (
id INTEGER PRIMARY KEY AUTOINCREMENT,
codigo_renipress TEXT,
nombre_gestante TEXT,
dni TEXT,
fecha_nacimiento TEXT,
edad INTEGER,
establecimiento TEXT,
provincia_distrito TEXT,
grado_instruccion TEXT,
ocupacion TEXT,
tipo_seguro TEXT,
fecha_evaluacion TEXT,
nombre_evaluador TEXT,
perfil_evaluador TEXT,
q1 INTEGER, q2 INTEGER, q3 INTEGER, q4 INTEGER, q5 INTEGER,
q6 INTEGER, q7 INTEGER, q8 INTEGER, q9 INTEGER, q10 INTEGER,
q11 INTEGER, q12 INTEGER, q13 INTEGER, q14 INTEGER, q15 INTEGER,
q16 INTEGER, q17 INTEGER, q18 INTEGER, q19 INTEGER, q20 INTEGER,
resultado INTEGER,
diagnostico TEXT,
fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""


conn = sqlite3.connect('database.db')
cur = conn.cursor()
cur.executescript(DDL)
conn.commit()
conn.close()
print('Base de datos inicializada (database.db)')