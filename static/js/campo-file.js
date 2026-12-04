document.addEventListener("DOMContentLoaded", () => {
    const inputArchivo = document.querySelector('input[name="archivos"]');
    const infoArchivo = document.getElementById("archivo-info");
    const opcionesArchivo = document.querySelectorAll('input[name="opcion_archivo"]');
    const checkboxEliminar = document.querySelector('#id_eliminar_archivo');
    const campoSubir = document.getElementById('campo-subir-archivo');

    // ─── Helpers ──────────────────────────────────────────────────────────────

    /** Muestra la info del archivo seleccionado en el input */
    function actualizarInfoArchivo() {
        if (!inputArchivo || !infoArchivo) return;

        if (inputArchivo.files && inputArchivo.files.length > 0) {
            const archivo = inputArchivo.files[0];
            const tamano = (archivo.size / (1024 * 1024)).toFixed(2);

            inputArchivo.classList.add("cargado");
            infoArchivo.innerHTML = `
                <div class="info-archivo-detalle">
                    <span class="nombre">📄 ${archivo.name}</span>
                    <span class="tamano">(${tamano} MB)</span>
                    <span class="estado">✓ Listo para subir</span>
                </div>`;
            infoArchivo.classList.add("archivo-cargado");
        } else {
            inputArchivo.classList.remove("cargado");
            infoArchivo.textContent = "Ningún archivo seleccionado";
            infoArchivo.classList.remove("archivo-cargado");
        }
    }

    /** Habilita o deshabilita el campo de subida según la opción elegida */
    function aplicarOpcion(opcion) {
        // opcion: 'reemplazar' | 'eliminar'
        const avisoEliminar = document.getElementById('eliminar-confirmacion');
        const labelReemplazar = document.getElementById('label-opcion-reemplazar');
        const labelEliminar   = document.getElementById('label-opcion-eliminar');

        if (opcion === 'eliminar') {
            // — Marcar checkbox oculto de Django
            if (checkboxEliminar) checkboxEliminar.checked = true;

            // — Deshabilitar e invisibilizar el campo de subida
            if (campoSubir) {
                campoSubir.style.opacity = '0.35';
                campoSubir.style.pointerEvents = 'none';
            }
            if (inputArchivo) {
                inputArchivo.disabled = true;
                inputArchivo.value = '';
            }
            if (infoArchivo) {
                infoArchivo.innerHTML = '';
                infoArchivo.classList.remove("archivo-cargado");
            }

            // — Mostrar aviso de confirmación
            if (avisoEliminar) avisoEliminar.style.display = 'block';

            // — Estilos activos en los labels
            if (labelEliminar)   labelEliminar.style.cssText   = 'border-color:#dc3545;background:#fff5f5;color:#dc3545;';
            if (labelReemplazar) labelReemplazar.style.cssText = '';

        } else {
            // opcion === 'reemplazar'
            if (checkboxEliminar) checkboxEliminar.checked = false;

            if (campoSubir) {
                campoSubir.style.opacity = '1';
                campoSubir.style.pointerEvents = '';
            }
            if (inputArchivo) {
                inputArchivo.disabled = false;
            }

            // — Ocultar aviso de confirmación
            if (avisoEliminar) avisoEliminar.style.display = 'none';

            // — Estilos activos en los labels
            if (labelReemplazar) labelReemplazar.style.cssText = 'border-color:#338c36;background:#f0faf0;color:#338c36;';
            if (labelEliminar)   labelEliminar.style.cssText   = '';

            actualizarInfoArchivo();
        }

        // Notificar al sistema de validación que el estado cambió
        sincronizarBotonGuardar(opcion);
    }

    /**
     * Cuando la sección es "Archivo" el botón Guardar está deshabilitado
     * por la validación genérica (campo archivos requerido). 
     * Lo habilitamos manualmente cuando el usuario elige una opción válida:
     *   - 'eliminar' → siempre válido
     *   - 'reemplazar' → válido si hay archivo seleccionado
     * 
     * Si no hay opciones de radio (alta nueva sin archivo previo) el botón
     * depende sólo de si se seleccionó un archivo.
     */
    function sincronizarBotonGuardar(opcion) {
        const btnGuardar = document.getElementById('btn-guardar');
        if (!btnGuardar) return;

        let esValido = false;

        if (opcion === 'eliminar') {
            esValido = true;
        } else {
            // 'reemplazar': necesita archivo seleccionado
            esValido = inputArchivo && !inputArchivo.disabled &&
                       inputArchivo.files && inputArchivo.files.length > 0;
        }

        btnGuardar.disabled = !esValido;
        btnGuardar.style.opacity = esValido ? '1' : '0.6';
        btnGuardar.style.cursor = esValido ? 'pointer' : 'not-allowed';

        // Actualizar mensaje de estado si existe
        const estado = document.getElementById('estado-val');
        if (estado) {
            if (esValido) {
                estado.innerHTML = '✅ Podés guardar los cambios';
                estado.style.cssText = 'margin:15px 0;padding:12px;border-radius:6px;background:#e8f5e9;border:1px solid #4caf50;color:#2e7d32;';
            } else {
                const msg = opcion === 'eliminar'
                    ? '❌ Completá los campos obligatorios'
                    : '❌ Seleccioná un archivo para subir o elegí "Eliminar"';
                estado.innerHTML = msg;
                estado.style.cssText = 'margin:15px 0;padding:12px;border-radius:6px;background:#ffebee;border:1px solid #f44336;color:#c62828;';
            }
        }
    }

    // ─── Determinar opción actual ──────────────────────────────────────────────

    function opcionActual() {
        let opcion = 'reemplazar';
        opcionesArchivo.forEach(r => { if (r.checked) opcion = r.value; });
        return opcion;
    }

    // ─── Listeners ────────────────────────────────────────────────────────────

    if (inputArchivo) {
        inputArchivo.addEventListener("change", () => {
            actualizarInfoArchivo();
            sincronizarBotonGuardar(opcionActual());
        });
    }

    if (opcionesArchivo.length > 0) {
        opcionesArchivo.forEach(radio => {
            radio.addEventListener("change", () => aplicarOpcion(radio.value));
        });

        // Estado inicial según el radio que venga seleccionado por defecto
        aplicarOpcion(opcionActual());
    } else {
        // Sin radios: solo hay campo de subida (sin archivo previo)
        // En este caso el botón de validación lo maneja la validación genérica,
        // pero igualmente actualizamos la info si se elige archivo.
        actualizarInfoArchivo();
    }

    // ─── Archivo precargado (edición con archivo actual en el input) ───────────

    if (inputArchivo && inputArchivo.dataset && inputArchivo.dataset.preloaded) {
        const nombrePrecargado = inputArchivo.dataset.preloaded;
        if (infoArchivo) {
            infoArchivo.innerHTML = `
                <div class="info-archivo-detalle">
                    <span class="nombre">📄 ${nombrePrecargado}</span>
                    <span class="estado">(Archivo actual)</span>
                </div>`;
            infoArchivo.classList.add("archivo-cargado");
        }
    }
});