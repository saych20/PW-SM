const reverseScored = [4, 9, 13, 17, 19];

document.addEventListener("DOMContentLoaded", () => {

    // --- Al enviar ---
    document.getElementById("zungForm").addEventListener("submit", async (e) => {
        e.preventDefault();

        let total = 0;
        let respuestas = {};

        for (let i = 1; i <= 20; i++) {
            const val = parseInt(document.querySelector(`input[name=q${i}]:checked`).value);
            respuestas[`q${i}`] = reverseScored.includes(i) ? (5 - val) : val;
            total += respuestas[`q${i}`];
        }

        let diagnostico = "";
        if (total < 45) diagnostico = "Normal";
        else if (total <= 59) diagnostico = "Ansiedad mínima";
        else if (total <= 74) diagnostico = "Ansiedad moderada";
        else diagnostico = "Ansiedad severa";

        // Mostrar pop-up
        if (!confirm(`Puntaje obtenido: ${total}\nDiagnóstico: ${diagnostico}\n\n¿Guardar resultados?`)) return;

        // AGREGAR DATOS DEL FORMULARIO PRINCIPAL
        respuestas["codigo_renipress"] = document.getElementById("codigo_renipress").value;
        respuestas["nombre_gestante"] = document.getElementById("nombre_gestante").value;
        respuestas["dni"] = document.getElementById("dni").value;
        respuestas["fecha_nacimiento"] = document.getElementById("fecha_nacimiento").value;
        respuestas["edad"] = document.getElementById("edad").value;
        respuestas["establecimiento"] = document.getElementById("establecimiento").value;
        respuestas["provincia_distrito"] = document.getElementById("provincia_distrito").value;
        respuestas["grado_instruccion"] = document.getElementById("grado_instruccion").value;
        respuestas["ocupacion"] = document.getElementById("ocupacion").value;
        respuestas["tipo_seguro"] = document.getElementById("tipo_seguro").value;
        respuestas["fecha_evaluacion"] = document.getElementById("fecha_evaluacion").value;
        respuestas["nombre_evaluador"] = document.getElementById("nombre_evaluador").value;
        respuestas["perfil_evaluador"] = document.getElementById("perfil_evaluador").value;

        respuestas["resultado"] = total;
        respuestas["diagnostico"] = diagnostico;

        // GUARDAR
        let req = await fetch("/guardar", {
            method: "POST",
            headers: { "Content-Type": "application/json"},
            body: JSON.stringify(respuestas)
        });

        if (req.ok) alert("Resultados guardados correctamente.");
        else alert("Error al guardar.");
    });
});
