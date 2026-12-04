// ============================================
// FORMULARIO MULTIPASO - VERSIÓN CORREGIDA COMPLETA
// ============================================

class FormularioMultipaso {
    constructor() {
        this.form = document.getElementById("formularioPrincipal");
        this.steps = document.querySelectorAll(".step");
        this.stepNames = ["preferencia", "personales", "formacion", "experiencia", "archivo"];
        this.currentStep = 0;
        this.validationTimeout = null;
        this.camposInteractuados = {};
        this.completedSteps = new Set(); // Pasos completados
        this.stepValidations = {}; // Validaciones por paso
        
        // Inicializar sets de campos interactuados
        this.stepNames.forEach(step => {
            this.camposInteractuados[step] = new Set();
            this.stepValidations[step] = false;
        });
        
        this.init();
    }

    init() {
        this.showStep(this.currentStep);
        this.attachEventListeners();
        this.setupBotonesActual();
        this.setupFormulariosDinamicos();
        this.setupSubmit();
        this.setupStepNavigation();
        this.updateStepLinks();
        
        // Marcar el paso actual como activo en la navegación
        this.markInitialStep();
        
        // Validar inicialmente el paso de formación si ya tiene datos
        this.checkFormacionInicial();
        this.checkExperienciaInicial();
    }

    markInitialStep() {
        // Solo el paso 0 debe estar disponible al inicio
        this.completedSteps.clear();
        this.updateStepLinks();
    }

    checkFormacionInicial() {
        // Verificar si ya hay datos en formación
        if (this.currentStep >= 2) { // 2 = índice de formación
            const formacionOk = this.validarFormacionCompleta(1);
            const segundaExiste = !!document.querySelector('.formacion-item[data-formacion-id="2"]');
            const segundaOk = segundaExiste ? this.validarFormacionCompleta(2) : true;
            
            if (formacionOk && segundaOk) {
                this.completedSteps.add(2); // Marcar paso formación como completado
                this.stepValidations['formacion'] = true;
                this.updateStepLinks();
            }
        }
    }

    checkExperienciaInicial() {
        // Verificar si ya hay datos en experiencia
        if (this.currentStep >= 3) { // 3 = índice de experiencia
            const experienciaOk = this.validarExperienciaCompleta(1);
            const segundaExiste = !!document.querySelector('.experiencia-item[data-experiencia-id="2"]');
            const segundaOk = segundaExiste ? this.validarExperienciaCompleta(2) : true;
            
            if (experienciaOk && segundaOk) {
                this.completedSteps.add(3); // Marcar paso experiencia como completado
                this.stepValidations['experiencia'] = true;
                this.updateStepLinks();
            }
        }
    }

    // ==================== NAVEGACIÓN ====================

    setupStepNavigation() {
        document.querySelectorAll('.step-link').forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                const stepIndex = parseInt(link.getAttribute('data-step-index'));
                
                // Solo permitir navegar a pasos completados o al actual
                if (this.canNavigateToStep(stepIndex)) {
                    this.currentStep = stepIndex;
                    this.showStep(this.currentStep);
                } else {
                    // Mostrar mensaje si el paso no está disponible
                    this.showStepNotAvailableMessage(stepIndex);
                }
            });
        });
    }

    canNavigateToStep(stepIndex) {
        // Navegación permitida:
        // 1. Al paso actual (siempre permitido)
        if (stepIndex === this.currentStep) return true;
        
        // 2. A pasos anteriores solo si están completados
        if (stepIndex < this.currentStep) {
            return this.completedSteps.has(stepIndex);
        }
        
        // 3. A pasos siguientes solo si TODOS los pasos anteriores están completados
        for (let i = 0; i < stepIndex; i++) {
            if (!this.completedSteps.has(i)) {
                return false;
            }
        }
        return true;
    }

    showStepNotAvailableMessage(stepIndex) {
        const stepNames = ["Categoría", "Datos Personales", "Educación", "Experiencia", "Archivos"];
        const targetStepName = stepNames[stepIndex];
        
        if (stepIndex > this.currentStep) {
            // Encontrar el primer paso no completado
            for (let i = 0; i < stepIndex; i++) {
                if (!this.completedSteps.has(i)) {
                    const missingStepName = stepNames[i];
                    alert(`Debes completar "${missingStepName}" antes de acceder a "${targetStepName}".`);
                    return;
                }
            }
        } else if (stepIndex < this.currentStep && !this.completedSteps.has(stepIndex)) {
            alert(`Debes completar el paso actual antes de poder editar "${targetStepName}" nuevamente.`);
        }
    }

    updateStepLinks() {
        document.querySelectorAll('.step-link').forEach(link => {
            const stepIndex = parseInt(link.getAttribute('data-step-index'));
            const navItem = link.closest('.nav-item');
            
            // Resetear clases
            navItem.classList.remove('completed', 'available', 'locked', 'active');
            
            // Determinar estado del paso
            if (this.completedSteps.has(stepIndex)) {
                navItem.classList.add('completed');
                link.style.cursor = 'pointer';
                link.style.opacity = '1';
                link.style.pointerEvents = 'auto';
            } else if (this.canNavigateToStep(stepIndex)) {
                navItem.classList.add('available');
                link.style.cursor = 'pointer';
                link.style.opacity = '1';
                link.style.pointerEvents = 'auto';
            } else {
                navItem.classList.add('locked');
                link.style.cursor = 'not-allowed';
                link.style.opacity = '0.5';
                link.style.pointerEvents = 'none';
            }
            
            // Marcar como activo si es el paso actual
            if (stepIndex === this.currentStep) {
                navItem.classList.add('active');
            }
        });
    }

    // ==================== VALIDACIÓN ====================
    async validarPaso() {
        clearTimeout(this.validationTimeout);
        this.validationTimeout = setTimeout(() => this.realizarValidacion(), 500);
    }

    async realizarValidacion() {
        const paso = this.stepNames[this.currentStep];
        const btn = this.getBotonActual();
        
        if (!btn) return;

        console.log(`🔍 Validando: ${paso}`);

        const formData = this.recopilarDatosPaso();
        
        try {
            const response = await fetch(`/formulario/validar_parcial/?step=${paso}`, {
                method: "POST",
                body: formData
            });

            const data = await response.json();
            
            if (data.valid) {
                this.limpiarErrores();
                this.habilitarBoton(btn);
                this.stepValidations[paso] = true;
                this.completedSteps.add(this.currentStep);
                console.log('✅ Paso válido');
            } else {
                this.mostrarErrores(data.errors || {}, paso);
                this.deshabilitarBoton(btn);
                this.stepValidations[paso] = false;
                this.completedSteps.delete(this.currentStep);
                console.log('❌ Errores:', data.errors);
            }
            
            // Actualizar estado después de validación
            this.actualizarEstadoBotones();
            this.updateStepLinks(); // Actualizar navegación
            
        } catch (err) {
            console.error("Error de validación:", err);
            this.deshabilitarBoton(btn);
            this.stepValidations[paso] = false;
            this.completedSteps.delete(this.currentStep);
            this.updateStepLinks();
        }
    }

    showStep(index) {
        this.steps.forEach((step, i) => {
            step.style.display = i === index ? "block" : "none";
            step.classList.toggle("active", i === index);
        });
        
        this.currentStep = index;
        this.actualizarEstadoBotones();
        this.limpiarErrores();
        this.actualizarNavActivo();
        this.updateStepLinks(); // Actualizar navegación
        console.log(`📍 Paso actual: ${this.stepNames[index]}`);
    }

    recopilarDatosPaso() {
        const activeStep = this.steps[this.currentStep];
        const formData = new FormData();
        const inputs = activeStep.querySelectorAll("input, select, textarea");

        inputs.forEach(input => {
            if (input.type === "file" && input.files.length > 0) {
                formData.append(input.name, input.files[0]);
            } else if (input.type === "checkbox") {
                if (input.checked) formData.append(input.name, input.value);
            } else if (input.type === "radio") {
                if (input.checked) formData.append(input.name, input.value);
            } else {
                formData.append(input.name, input.value || '');
            }
        });

        formData.append("csrfmiddlewaretoken", 
            document.querySelector("[name=csrfmiddlewaretoken]").value);

        return formData;
    }

    // ==================== VALIDACIÓN ESPECÍFICA ====================
    validarFormacionCompleta(numero) {
        const container = document.querySelector(
            `.formacion-item[data-formacion-id="${numero}"]`
        );
        if (!container) return false;

        const suffix = numero === 1 ? "" : "2";
        const campos = {
            institucion: container.querySelector(`[name="institucion${suffix}"]`),
            especialidad: container.querySelector(`[name="especialidad${suffix}"]`),
            inicio: container.querySelector(`[name="inicio${suffix}"]`),
            fin: container.querySelector(`[name="fin${suffix}"]`),
            grado: container.querySelector(`[name="grado${suffix}"]`),
            actualField: container.querySelector(`[name="${numero === 1 ? 'campoActual' : 'campoActual2'}"]`)
        };

        // 1. Validar campos básicos requeridos
        if (!campos.institucion?.value.trim() || 
            !campos.especialidad?.value || 
            !campos.inicio?.value || 
            !campos.grado?.value) {
            return false;
        }

        // 2. Validar reglas de negocio
        const tieneFechaFin = !!campos.fin?.value;
        const esActual = campos.actualField?.value === "true";
        
        if (!tieneFechaFin && !esActual) {
            return false;
        }
        
        if (tieneFechaFin && esActual) {
            return false;
        }

        // 3. Validar orden de fechas
        if (tieneFechaFin) {
            const fechaInicio = new Date(campos.inicio.value);
            const fechaFin = new Date(campos.fin.value);
            
            if (fechaInicio > fechaFin) {
                return false;
            }
        }

        return true;
    }

    validarExperienciaCompleta(numero) {
        const container = document.querySelector(
            `.experiencia-item[data-experiencia-id="${numero}"]`
        );
        if (!container) return false;

        const suffix = numero === 1 ? "" : "2";
        const actualFieldName = numero === 1 ? "campoActual3" : "campoActual4";
        
        const campos = {
            empresa: container.querySelector(`[name="empresa${suffix}"]`),
            descripcion: container.querySelector(`[name="descripcion${suffix}"]`),
            tareas: container.querySelector(`[name="tareas${suffix}"]`),
            desde: container.querySelector(`[name="desde${suffix}"]`),
            hasta: container.querySelector(`[name="hasta${suffix}"]`),
            area: container.querySelector(`[name="area_experiencia${suffix}"]`),
            actualField: container.querySelector(`[name="${actualFieldName}"]`)
        };

        // 🔹 VERIFICAR QUE TODOS LOS CAMPOS REQUERIDOS EXISTAN
        if (!campos.empresa || !campos.descripcion || !campos.tareas || 
            !campos.desde || !campos.area) {
            return false;
        }

        // 1. Validar campos básicos requeridos con valores no vacíos
        if (!campos.empresa.value.trim() || 
            !campos.descripcion.value.trim() || 
            !campos.tareas.value.trim() || 
            !campos.desde.value || 
            !campos.area.value) {
            return false;
        }

        // 2. Validar longitud mínima de tareas (debe ser >= 10)
        if (campos.tareas.value.trim().length < 10) {
            return false;
        }

        // 3. Validar longitud de descripción (debe ser >= 2)
        if (campos.descripcion.value.trim().length < 2) {
            return false;
        }

        // 4. Validar reglas de negocio (campo actual / fecha hasta)
        const tieneFechaHasta = !!campos.hasta?.value;
        const esActual = campos.actualField?.value === "true";
        
        if (!tieneFechaHasta && !esActual) {
            return false;
        }
        
        if (tieneFechaHasta && esActual) {
            return false;
        }

        // 5. Validar orden de fechas (si hay fecha hasta)
        if (tieneFechaHasta) {
            const fechaDesde = new Date(campos.desde.value);
            const fechaHasta = new Date(campos.hasta.value);
            
            if (fechaDesde > fechaHasta) {
                return false;
            }
        }

        return true;
    }

    // ==================== ESTADO DE BOTONES ====================
    actualizarEstadoBotones() {
        const paso = this.stepNames[this.currentStep];
        
        if (paso === 'formacion') {
            this.actualizarBotonesFormacion();
            
            // Actualizar estado del paso formación
            const primeraOk = this.validarFormacionCompleta(1);
            const segundaExiste = !!document.querySelector('.formacion-item[data-formacion-id="2"]');
            const segundaOk = segundaExiste ? this.validarFormacionCompleta(2) : true;
            
            if (primeraOk && segundaOk) {
                this.completedSteps.add(2); // Índice 2 = formación
                this.stepValidations['formacion'] = true;
            } else {
                this.completedSteps.delete(2);
                this.stepValidations['formacion'] = false;
            }
            
            this.updateStepLinks();
            
        } else if (paso === 'experiencia') {
            this.actualizarBotonesExperiencia();
            
            // Actualizar estado del paso experiencia
            const primeraOk = this.validarExperienciaCompleta(1);
            const segundaExiste = !!document.querySelector('.experiencia-item[data-experiencia-id="2"]');
            const segundaOk = segundaExiste ? this.validarExperienciaCompleta(2) : true;
            
            if (primeraOk && segundaOk) {
                this.completedSteps.add(3); // Índice 3 = experiencia
                this.stepValidations['experiencia'] = true;
            } else {
                this.completedSteps.delete(3);
                this.stepValidations['experiencia'] = false;
            }
            
            this.updateStepLinks();
        }
    }

    actualizarBotonesFormacion() {
        const primeraOk = this.validarFormacionCompleta(1);
        const segundaExiste = !!document.querySelector('.formacion-item[data-formacion-id="2"]');
        const segundaOk = segundaExiste ? this.validarFormacionCompleta(2) : true;

        // Botón Agregar
        const btnAgregar = document.getElementById("agregar-formacion");
        if (btnAgregar) {
            this.toggleBoton(btnAgregar, primeraOk && !segundaExiste);
        }

        // Botón Siguiente
        const btnSiguiente = document.getElementById("next-3");
        if (btnSiguiente) {
            this.toggleBoton(btnSiguiente, primeraOk && segundaOk);
        }
    }

    actualizarBotonesExperiencia() {
        const primeraOk = this.validarExperienciaCompleta(1);
        const segundaExiste = !!document.querySelector('.experiencia-item[data-experiencia-id="2"]');
        const segundaOk = segundaExiste ? this.validarExperienciaCompleta(2) : true;

        // Botón Agregar
        const btnAgregar = document.getElementById("agregar-experiencia");
        if (btnAgregar) {
            this.toggleBoton(btnAgregar, primeraOk && !segundaExiste);
        }

        // Botón Siguiente
        const btnSiguiente = document.getElementById("next-4");
        if (btnSiguiente) {
            this.toggleBoton(btnSiguiente, primeraOk && segundaOk);
        }
    }

    toggleBoton(boton, habilitar) {
        boton.disabled = !habilitar;
        boton.style.opacity = habilitar ? "1" : "0.6";
        boton.style.cursor = habilitar ? "pointer" : "not-allowed";
    }

    habilitarBoton(btn) {
        this.toggleBoton(btn, true);
    }

    deshabilitarBoton(btn) {
        this.toggleBoton(btn, false);
    }

    getBotonActual() {
        if (this.currentStep === this.steps.length - 1) {
            return document.querySelector("#finalizar");
        }
        return document.querySelector(`#next-${this.currentStep + 1}`);
    }

    // ==================== ERRORES ====================
    mostrarErrores(errors, paso) {
        this.limpiarErrores();
        
        for (let campo in errors) {
            if (!this.camposInteractuados[paso].has(campo)) continue;
            
            const input = document.querySelector(`[name="${campo}"]`);
            if (!input) continue;

            const msg = document.createElement("small");
            msg.className = "error-msg campo-error-msg visible";
            msg.textContent = errors[campo].join(", ");
            
            input.parentNode.insertBefore(msg, input.nextSibling);
            input.classList.add("invalido");
        }
    }

    limpiarErrores() {
        document.querySelectorAll(".error-msg").forEach(e => e.remove());
        document.querySelectorAll(".invalido").forEach(e => e.classList.remove("invalido"));
    }

    // ==================== EVENT LISTENERS ====================
    attachEventListeners() {
        // Función handler reutilizable
        const crearHandler = (input) => {
            return () => {
                const paso = this.stepNames[this.currentStep];
                if (input.name) {
                    this.camposInteractuados[paso].add(input.name);
                }
                
                // 🔹 Si es un campo de fecha fin/hasta, validar inmediatamente
                if (input.name === 'fin' || input.name === 'fin2' || 
                    input.name === 'hasta' || input.name === 'hasta2') {
                    setTimeout(() => {
                        this.actualizarEstadoBotones();
                    }, 50);
                }
                
                this.validarPaso();
                this.actualizarEstadoBotones();
                
                // Actualizar navegación después de cambios
                this.updateStepLinks();
            };
        };

        // Agregar listeners a todos los campos existentes
        const agregarListenersACampos = () => {
            document.querySelectorAll("input, select, textarea").forEach(input => {
                // Evitar duplicar listeners
                if (input.hasAttribute('data-listener-attached')) return;
                input.setAttribute('data-listener-attached', 'true');

                const handler = crearHandler(input);
                input.addEventListener("input", handler);
                input.addEventListener("change", handler);
                input.addEventListener("blur", handler);
            });
        };

        // Inicializar listeners
        agregarListenersACampos();

        // Observer para campos dinámicos nuevos
        const observer = new MutationObserver(() => {
            agregarListenersACampos();
            // Actualizar navegación cuando se agrega/quita formación/experiencia
            this.updateStepLinks();
        });

        observer.observe(document.body, { childList: true, subtree: true });

        // Botones siguiente - MODIFICADO para una mejor validación
        this.steps.forEach((_, i) => {
            const btn = document.getElementById(`next-${i + 1}`);
            if (btn) {
                btn.addEventListener("click", async (e) => {
                    e.preventDefault();
                    
                    if (btn.disabled) return;
                    
                    // Para formación y experiencia, verificar validación específica
                    const pasoActual = this.stepNames[i];
                    
                    if (pasoActual === 'formacion') {
                        const primeraOk = this.validarFormacionCompleta(1);
                        const segundaExiste = !!document.querySelector('.formacion-item[data-formacion-id="2"]');
                        const segundaOk = segundaExiste ? this.validarFormacionCompleta(2) : true;
                        
                        if (!primeraOk || !segundaOk) {
                            alert("Por favor, completa correctamente todos los campos de formación antes de continuar.");
                            return;
                        }
                    } else if (pasoActual === 'experiencia') {
                        const primeraOk = this.validarExperienciaCompleta(1);
                        const segundaExiste = !!document.querySelector('.experiencia-item[data-experiencia-id="2"]');
                        const segundaOk = segundaExiste ? this.validarExperienciaCompleta(2) : true;
                        
                        if (!primeraOk || !segundaOk) {
                            alert("Por favor, completa correctamente todos los campos de experiencia antes de continuar.");
                            return;
                        }
                    }
                    
                    // Realizar validación del paso actual
                    await this.realizarValidacion();
                    
                    // Solo avanzar si la validación fue exitosa
                    if (this.stepValidations[this.stepNames[i]]) {
                        this.currentStep = i + 1;
                        this.showStep(this.currentStep);
                    } else {
                        console.log('No se puede avanzar: paso no válido');
                    }
                });
            }
        });

        // Botones volver
        this.steps.forEach((_, i) => {
            const btn = document.getElementById(`back-${i + 1}`);
            if (btn) {
                btn.addEventListener("click", (e) => {
                    e.preventDefault();
                    this.currentStep = i - 1;
                    this.showStep(this.currentStep);
                });
            }
        });
    }

    // ==================== BOTONES ACTUAL ====================
    setupBotonesActual() {
        const manejarClick = (e) => {
            const boton = e.currentTarget;
            const item = boton.closest('.formacion-item, .experiencia-item');
            if (!item) return;

            const esFormacion = boton.hasAttribute('data-formacion');
            const id = boton.getAttribute(esFormacion ? 'data-formacion' : 'data-experiencia');
            
            let fechaField, actualField, actualName;
            
            if (esFormacion) {
                fechaField = item.querySelector(`[name="${id === '1' ? 'fin' : 'fin2'}"]`);
                actualName = id === '1' ? 'campoActual' : 'campoActual2';
            } else {
                fechaField = item.querySelector(`[name="${id === '1' ? 'hasta' : 'hasta2'}"]`);
                actualName = id === '1' ? 'campoActual3' : 'campoActual4';
            }
            
            actualField = item.querySelector(`[name="${actualName}"]`);
            
            if (!fechaField || !actualField) return;

            // Toggle
            if (boton.classList.contains("activo")) {
                fechaField.value = "";
                fechaField.disabled = false;
                boton.classList.remove("activo");
                boton.textContent = "Actual";
                actualField.value = "false";
            } else {
                fechaField.value = "";
                fechaField.disabled = true;
                boton.classList.add("activo");
                boton.textContent = "Quitar";
                actualField.value = "true";
            }

            // Disparar eventos
            fechaField.dispatchEvent(new Event('change', { bubbles: true }));
            actualField.dispatchEvent(new Event('change', { bubbles: true }));
            
            // Validar inmediatamente
            this.validarPaso();
            this.actualizarEstadoBotones();
            this.updateStepLinks();
        };

        // Inicializar todos los botones actuales
        const inicializar = () => {
            document.querySelectorAll('.btn-actual').forEach(btn => {
                const tieneListener = btn.hasAttribute('data-listener-actual');
                
                if (!tieneListener) {
                    btn.setAttribute('data-listener-actual', 'true');
                    btn.removeEventListener('click', manejarClick);
                    btn.addEventListener('click', manejarClick);
                }
            });
        };

        inicializar();

        // Observer para nuevos botones
        const observer = new MutationObserver((mutations) => {
            let necesitaInicializar = false;
            
            mutations.forEach(mutation => {
                mutation.addedNodes.forEach(node => {
                    if (node.nodeType === Node.ELEMENT_NODE) {
                        if (node.classList && node.classList.contains('btn-actual')) {
                            necesitaInicializar = true;
                        } else if (node.querySelector && node.querySelector('.btn-actual')) {
                            necesitaInicializar = true;
                        }
                    }
                });
            });
            
            if (necesitaInicializar) {
                setTimeout(inicializar, 50);
            }
        });

        observer.observe(document.body, { childList: true, subtree: true });
    }

    // ==================== FORMULARIOS DINÁMICOS ====================
    setupFormulariosDinamicos() {
        // Agregar formación
        const btnAddFormacion = document.getElementById("agregar-formacion");
        if (btnAddFormacion) {
            btnAddFormacion.addEventListener("click", () => {
                if (document.querySelectorAll(".formacion-item").length >= 2) {
                    alert("Solo podés agregar una formación adicional.");
                    return;
                }
                this.agregarFormulario('formacion');
            });
        }

        // Agregar experiencia
        const btnAddExperiencia = document.getElementById("agregar-experiencia");
        if (btnAddExperiencia) {
            btnAddExperiencia.addEventListener("click", () => {
                if (document.querySelectorAll(".experiencia-item").length >= 2) {
                    alert("Solo podés agregar una experiencia adicional.");
                    return;
                }
                this.agregarFormulario('experiencia');
            });
        }
    }

    agregarFormulario(tipo) {
        const esFormacion = tipo === 'formacion';
        const contenedor = document.getElementById(`${tipo}-container`);
        const items = contenedor.querySelectorAll(`.${tipo}-item`);
        const nuevo = items[0].cloneNode(true);

        // Limpiar y renombrar campos
        nuevo.querySelectorAll("input, select, textarea").forEach(input => {
            const name = input.getAttribute("name");
            if (!name) return;

            // Remover el atributo de listener para reasignarlo
            input.removeAttribute('data-listener-attached');

            // Actualizar nombres
            if (esFormacion) {
                if (name.includes("campoActual")) {
                    input.setAttribute("name", "campoActual2");
                } else if (!name.includes("2")) {
                    input.setAttribute("name", name + "2");
                }
            } else {
                if (name.includes("campoActual3")) {
                    input.setAttribute("name", "campoActual4");
                } else if (!name.includes("2")) {
                    input.setAttribute("name", name + "2");
                }
            }

            // Limpiar valores
            if (input.type === "checkbox") {
                input.checked = false;
            } else if (input.type !== "hidden") {
                input.value = "";
            }
            if (input.name.includes("campoActual")) {
                input.value = "false";
            }
            
            // Asegurar que los campos de fecha estén habilitados
            if (esFormacion) {
                if (name === "fin" || name === "fin2") {
                    input.disabled = false;
                }
            } else {
                if (name === "hasta" || name === "hasta2") {
                    input.disabled = false;
                }
            }
        });

        // Actualizar atributos
        nuevo.setAttribute(`data-${tipo}-id`, "2");
        
        // Actualizar título
        const titulo = nuevo.querySelector(".formacion-titulo") || document.createElement("h3");
        titulo.className = "formacion-titulo";
        titulo.textContent = `Segunda ${tipo}`;
        if (!nuevo.querySelector(".formacion-titulo")) {
            nuevo.insertBefore(titulo, nuevo.firstChild);
        }

        // Actualizar botón actual
        const botonActual = nuevo.querySelector(".btn-actual");
        if (botonActual) {
            botonActual.setAttribute(esFormacion ? "data-formacion" : "data-experiencia", "2");
            botonActual.classList.remove("activo");
            botonActual.textContent = "Actual";
            botonActual.removeAttribute('data-listener-actual');
        }

        // Botón eliminar
        const btnEliminar = document.createElement("button");
        btnEliminar.type = "button";
        btnEliminar.className = `btn btn-peligro eliminar-${tipo}`;
        btnEliminar.innerHTML = `<i class="fas fa-trash"></i> Eliminar ${tipo}`;
        btnEliminar.addEventListener("click", () => {
            nuevo.remove();
            setTimeout(() => {
                this.actualizarEstadoBotones();
                this.updateStepLinks();
            }, 100);
        });

        nuevo.appendChild(btnEliminar);
        contenedor.appendChild(nuevo);

        // Forzar la reasignación de listeners inmediatamente
        setTimeout(() => {
            const paso = this.stepNames[this.currentStep];
            nuevo.querySelectorAll("input, select, textarea").forEach(input => {
                if (input.name) {
                    this.camposInteractuados[paso].add(input.name);
                }
                input.removeAttribute('data-listener-attached');
            });

            // Validar inmediatamente y actualizar navegación
            this.actualizarEstadoBotones();
            this.validarPaso();
            this.updateStepLinks();
            
            console.log(`✅ ${tipo} adicional agregado con listeners`);
        }, 100);
    }

    // ==================== SUBMIT ====================
    setupSubmit() {
        this.form.addEventListener("submit", async (e) => {
            e.preventDefault();
            
            const formData = new FormData(this.form);

            try {
                const response = await fetch("/formulario/guardar_datos/", {
                    method: "POST",
                    body: formData,
                    headers: {
                        "X-CSRFToken": document.querySelector("[name=csrfmiddlewaretoken]").value
                    }
                });

                if (response.redirected) {
                    window.location.href = response.url;
                } else {
                    const data = await response.json();
                    alert(data.error || "Ocurrió un error al guardar los datos.");
                }
            } catch (error) {
                console.error("Error:", error);
                alert("Error de conexión. Por favor, intenta nuevamente.");
            }
        });
    }

    // ==================== NAV ====================

    actualizarNavActivo() {
        const pasoActual = this.stepNames[this.currentStep];

        // Mapeo paso → nav
        const mapaNav = {
            preferencia: 'consulata-categoria',
            personales: 'form1',
            formacion: 'form2',
            experiencia: 'form3',
            archivo: 'form4'
        };

        const navActivo = mapaNav[pasoActual];

        document.querySelectorAll('.nav-item').forEach(item => {
            item.classList.remove('active');
            if (item.dataset.form === navActivo) {
                item.classList.add('active');
            }
        });
    }
}

// ==================== INICIALIZACIÓN ====================
document.addEventListener("DOMContentLoaded", () => {
    new FormularioMultipaso();
});