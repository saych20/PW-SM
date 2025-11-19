// La lista de preguntas y opciones se mantiene igual
const questions = [
    "Me siento más nervioso y ansioso que de costumbre", "Me siento con temor sin razón", "Despierto con facilidad o siento pánico", "Me siento como si fuera a reventar y partirme en pedazos",
    "Siento que todo está bien y que nada malo puede sucederme", "Me tiemblan los brazos y las piernas", "Me mortifican dolores de cabeza, cuello o cintura", "Me siento débil y me canso fácilmente",
    "Me siento tranquilo y puedo permanecer en calma fácilmente", "Puedo sentir que me late muy rápido el corazón", "Sufro de mareos", "Sufro de desmayos o siento que me voy a desmayar",
    "Puedo inspirar y expirar fácilmente", "Se me adormecen o hincan los dedos de las manos y pies", "Sufro de molestias estomacales o indigestión", "Orino con mucha frecuencia",
    "Generalmente mis manos están secas y calientes", "Siento bochornos", "Me quedo dormido con facilidad y descanso bien durante la noche", "Tengo pesadillas"
];

const options = [
    { label: "Muy pocas veces", value: 1 },
    { label: "Algunas veces", value: 2 },
    { label: "Buen número de veces", value: 3 },
    { label: "La mayoría de veces", value: 4 }
];

const reverseScored = [5, 9, 13, 17, 19]; // Preguntas con puntuación invertida (índice base 1)

function renderQuestions() {
    const questionsDiv = document.getElementById('questions');
    questions.forEach((q, i) => {
        const qNum = i + 1;
        // La lógica de puntuación invertida se maneja aquí al asignar el valor real para enviar al servidor.
        const isReverse = reverseScored.includes(qNum);
        
        const group = document.createElement('div');
        group.className = 'question';
        group.innerHTML = `<label class="form-label"><b>${qNum}.</b> ${q}</label>`;
        
        options.forEach((opt, j) => {
            // Asignar el valor de la respuesta (1 a 4)
            const actualValue = opt.value;
            // Calcular el valor que realmente se enviará al servidor después de la inversión
            const serverValue = isReverse ? (5 - actualValue) : actualValue;
            
            group.innerHTML += `
                <div class="form-check">
                    <input class="form-check-input" type="radio" name="Q${qNum}" id="q${qNum}_${j}" value="${serverValue}" required>
                    <label class="form-check-label" for="q${qNum}_${j}">${opt.label}</label>
                </div>`;
        });
        questionsDiv.appendChild(group);
    });
}

document.addEventListener('DOMContentLoaded', () => {
    renderQuestions();
    
    // Inicializar el Modal de Bootstrap
    const resultsModal = new bootstrap.Modal(document.getElementById('resultsModal'));

    document.getElementById('zungForm').addEventListener('submit', async function (e) {
        e.preventDefault();

        // 1. Recopilar Datos Personales y Respuestas
        const formData = new FormData(this);
        const dataToSend = {};

        // Recopilar todos los campos (incluyendo los nuevos datos personales)
        for (const [key, value] of formData.entries()) {
            // Las preguntas Q1 a Q20 se envían como INTEGER, el resto como TEXT
            if (key.startsWith('Q')) {
                 dataToSend[key] = parseInt(value);
            } else if (key === 'edad') {
                 dataToSend[key] = parseInt(value);
            } else {
                 dataToSend[key] = value;
            }
        }

        const modalDiagnostico = document.getElementById('modalDiagnostico');
        const modalGuardado = document.getElementById('modalGuardado');
        
        // Limpiar el modal antes de usarlo
        modalDiagnostico.innerHTML = '';
        modalGuardado.innerHTML = '<span class="text-info">Guardando...</span>';
        modalGuardado.className = 'alert alert-info mt-3 text-center';

        // 2. Enviar a Backend (Flask)
        try {
            const resp = await fetch('/guardar', { // Usar ruta relativa
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(dataToSend)
            });

            const resultData = await resp.json();

            if (resp.ok && resultData.status === 'ok') {
                // 3. Mostrar Resultado en Modal
                const { resultado, diagnostico } = resultData;
                let colorClass = '';
                if (resultado < 45) colorClass = 'text-success';
                else if (resultado <= 59) colorClass = 'text-warning';
                else colorClass = 'text-danger';

                modalDiagnostico.innerHTML = `
                    <p class="mb-1">Índice Zung: <span class="${colorClass} fs-2 fw-bold">${resultado}</span></p>
                    <p class="fs-5">${diagnostico}</p>
                `;
                
                // 4. Confirmación de Guardado
                modalGuardado.innerHTML = '<i class="fas fa-check-circle me-2"></i> Respuestas guardadas **correctamente** en el servidor.';
                modalGuardado.className = 'alert alert-success mt-3 text-center';

            } else {
                throw new Error(resultData.message || 'Error desconocido al guardar.');
            }
        } catch (err) {
            // 4. Mostrar Error en Modal
            modalDiagnostico.innerHTML = '<p class="text-danger fs-5">**¡ERROR!**</p>';
            modalGuardado.innerHTML = `<i class="fas fa-times-circle me-2"></i> No se pudo guardar: ${err.message}`;
            modalGuardado.className = 'alert alert-danger mt-3 text-center';
        }
        
        // Mostrar la ventana emergente
        resultsModal.show();
    });
    
    // Extra: Limpiar el formulario al cerrar el modal después de guardar exitosamente.
    const modalElement = document.getElementById('resultsModal');
    modalElement.addEventListener('hidden.bs.modal', function () {
         const alertClass = document.getElementById('modalGuardado').className;
         if (alertClass.includes('alert-success')) {
             document.getElementById('zungForm').reset();
         }
    });
});