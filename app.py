from flask import Flask, request, jsonify, render_template, send_file
import sqlite3
import pandas as pd

app = Flask(__name__)

# ------------------ GUARDAR RESULTADOS ------------------
@app.route("/guardar", methods=["POST"])
def guardar():
    data = request.json
    
    try:
        conn = sqlite3.connect("database.db")
        cur = conn.cursor()

        campos = (
            "codigo_renipress, nombre_gestante, dni, fecha_nacimiento, edad, "
            "establecimiento, provincia_distrito, grado_instruccion, ocupacion, tipo_seguro, "
            "fecha_evaluacion, nombre_evaluador, perfil_evaluador, "
            + ", ".join([f"q{i}" for i in range(1, 21)]) +
            ", resultado, diagnostico"
        )

        valores = tuple([
            data["codigo_renipress"],
            data["nombre_gestante"],
            data["dni"],
            data["fecha_nacimiento"],
            data["edad"],
            data["establecimiento"],
            data["provincia_distrito"],
            data["grado_instruccion"],
            data["ocupacion"],
            data["tipo_seguro"],
            data["fecha_evaluacion"],
            data["nombre_evaluador"],
            data["perfil_evaluador"],
        ] + [data[f"q{i}"] for i in range(1, 21)] + [data["resultado"], data["diagnostico"]])

        cur.execute(f"INSERT INTO resultados_zung ({campos}) VALUES ({'?,' * 32}?)", valores)

        conn.commit()
        return jsonify({"status": "ok"})
    except Exception as e:
        print("ERROR:", e)
        return jsonify({"status": "error"})
    finally:
        conn.close()


# ------------- EXPORTAR EXCEL ----------------
@app.route("/exportar")
def exportar():
    conn = sqlite3.connect("database.db")
    df = pd.read_sql_query("SELECT * FROM resultados_zung", conn)
    file = "resultados_zung.xlsx"
    df.to_excel(file, index=False)
    return send_file(file, as_attachment=True)


# ------------- VISTAS --------------
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/login")
def login():
    return render_template("login.html")

@app.route("/resultados")
def resultados():
    conn = sqlite3.connect("database.db")
    df = pd.read_sql_query("SELECT * FROM resultados_zung", conn)
    return render_template("resultados.html", datos=df.to_dict(orient="records"))


# ------------------------------
if __name__ == "__main__":
    app.run(debug=True)
