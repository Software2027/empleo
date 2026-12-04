// ============================================
// EDICIÓN DE CV - VALIDACIÓN COMPLETA V2
// Versión que detecta automáticamente el contexto
// ============================================

document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 Iniciando script de validación...');
    
    const form = document.getElementById('editarForm');
    const btnGuardar = document.getElementById('btn-guardar');
    
    if (!form || !btnGuardar) {
        console.error('❌ No se encontró el formulario o botón guardar');
        return;
    }
    
    // 🔍 DETECCIÓN AUTOMÁTICA DE CONTEXTO
    const seccion = detectarSeccion();
    const tieneSegunda = detectarSegundaSeccion();
    
    console.log(`✅ Contexto detectado: sección="${seccion}", tieneSegunda=${tieneSegunda}`);
    
    // Estado
    let segundaSeccionActiva = tieneSegunda;
    let validacionHabilitada = false;
    let tieneErrores = false;
    
    // ==================== DETECCIÓN AUTOMÁTICA ====================
    function detectarSeccion() {
        // Detectar por presencia de campos específicos
        if (document.querySelector('[name="institucion"]')) return 'formacion';
        if (document.querySelector('[name="empresa"]')) return 'experiencia';
        if (document.querySelector('[name="preferencia"]')) return 'preferencia';
        if (document.querySelector('[name="nombre"]')) return 'personales';
        if (document.querySelector('[name="archivos"]')) return 'archivo';
        return '';
    }
    
    function detectarSegundaSeccion() {
        const esFormacion = seccion === 'formacion';
        const campo = esFormacion 
            ? document.querySelector('[name="institucion2"]')
            : document.querySelector('[name="empresa2"]');
        
        // Verificar si existe Y tiene contenido visible
        if (!campo) return false;
        
        const contenedor = esFormacion 
            ? document.getElementById('formacion-container')
            : document.getElementById('experiencia-container');
        
        const esVisible = contenedor && contenedor.style.display !== 'none';
        const tieneValor = campo.value && campo.value.trim() !== '';
        
        return esVisible || tieneValor;
    }
    
    // ==================== INICIALIZACIÓN ====================
    function init() {
        console.log(`🔧 Iniciando validación para: ${seccion}`);
        
        if (seccion === 'formacion' || seccion === 'experiencia') {
            setupValidacionConSegundos();
        } else {
            setupValidacionSimple();
        }
        
        // Habilitar validación después de setup
        setTimeout(() => {
            validacionHabilitada = true;
            validarTodo();
            actualizarEstadoBoton(); // 🔹 NUEVO: Verificar estado inicial
        }, 500);
    }
    
    // ==================== SETUP PARA FORMACIÓN/EXPERIENCIA ====================
    function setupValidacionConSegundos() {
        console.log('⚙️ Configurando validación con segundas secciones...');
        
        // 1. Sincronizar botones "Actual"
        sincronizarBotonesActual();
        
        // 2. Setup listeners
        setupBotonesActual();
        setupCambiosCampos();
        setupBotonesDinamicos();
        
        // 3. Marcar campos requeridos
        marcarRequeridos();
    }
    
    // ==================== SINCRONIZAR BOTONES ACTUAL ====================
    function sincronizarBotonesActual() {
        console.log('🔄 Sincronizando botones "Actual"...');
        
        document.querySelectorAll('.btn-actual').forEach(btn => {
            const numero = btn.getAttribute(`data-${seccion}`);
            const esSegunda = numero === '2';
            
            // Obtener campos
            const campos = obtenerCamposSeccion(esSegunda);
            if (!campos.fechaField || !campos.actualField) return;
            
            const esActual = campos.actualField.value === 'true' || 
                           campos.actualField.value === 'True';
            
            console.log(`  Sección ${numero}: esActual=${esActual}, fechaValue="${campos.fechaField.value}"`);
            
            if (esActual) {
                btn.classList.add('activo');
                btn.textContent = 'Quitar';
                campos.fechaField.disabled = true;
                campos.fechaField.value = '';
                campos.fechaField.removeAttribute('required');
            } else {
                btn.classList.remove('activo');
                btn.textContent = 'Actual';
                campos.fechaField.disabled = false;
                
                // Si es segunda y está activa, requiere fecha
                if (esSegunda && segundaSeccionActiva) {
                    campos.fechaField.setAttribute('required', 'required');
                }
            }
        });
    }
    
    function obtenerCamposSeccion(esSegunda) {
        const esFormacion = seccion === 'formacion';
        
        if (esFormacion) {
            return {
                actualField: document.querySelector(`[name="${esSegunda ? 'campoActual2' : 'campoActual'}"]`),
                fechaField: document.querySelector(`[name="${esSegunda ? 'fin2' : 'fin'}"]`),
                inicioField: document.querySelector(`[name="${esSegunda ? 'inicio2' : 'inicio'}"]`),
                institucion: document.querySelector(`[name="${esSegunda ? 'institucion2' : 'institucion'}"]`),
                especialidad: document.querySelector(`[name="${esSegunda ? 'especialidad2' : 'especialidad'}"]`),
                grado: document.querySelector(`[name="${esSegunda ? 'grado2' : 'grado'}"]`)
            };
        } else {
            return {
                actualField: document.querySelector(`[name="${esSegunda ? 'campoActual4' : 'campoActual3'}"]`),
                fechaField: document.querySelector(`[name="${esSegunda ? 'hasta2' : 'hasta'}"]`),
                inicioField: document.querySelector(`[name="${esSegunda ? 'desde2' : 'desde'}"]`),
                empresa: document.querySelector(`[name="${esSegunda ? 'empresa2' : 'empresa'}"]`),
                descripcion: document.querySelector(`[name="${esSegunda ? 'descripcion2' : 'descripcion'}"]`),
                tareas: document.querySelector(`[name="${esSegunda ? 'tareas2' : 'tareas'}"]`),
                area: document.querySelector(`[name="${esSegunda ? 'area_experiencia2' : 'area_experiencia'}"]`)
            };
        }
    }
    
    // ==================== BOTONES ACTUAL ====================
    function setupBotonesActual() {
        document.querySelectorAll('.btn-actual').forEach(btn => {
            // Remover listeners previos
            const nuevoBtn = btn.cloneNode(true);
            btn.parentNode.replaceChild(nuevoBtn, btn);
            
            nuevoBtn.addEventListener('click', function(e) {
                e.preventDefault();
                e.stopPropagation();
                
                const numero = this.getAttribute(`data-${seccion}`);
                const esSegunda = numero === '2';
                const campos = obtenerCamposSeccion(esSegunda);
                
                if (!campos.fechaField || !campos.actualField) {
                    console.error('❌ No se encontraron campos');
                    return;
                }
                
                const estaActivo = this.classList.contains('activo');
                
                console.log(`🔘 Click botón Actual (sección ${numero}): ${estaActivo ? 'Desactivar' : 'Activar'}`);
                
                if (estaActivo) {
                    // DESACTIVAR "Actual" -> Habilitar fecha
                    this.classList.remove('activo');
                    this.textContent = 'Actual';
                    campos.fechaField.disabled = false;
                    campos.actualField.value = 'false';
                    
                    // Si es segunda activa, fecha es requerida
                    if (esSegunda && segundaSeccionActiva) {
                        campos.fechaField.setAttribute('required', 'required');
                    }
                    
                    limpiarError(campos.fechaField);
                } else {
                    // ACTIVAR "Actual" -> Deshabilitar fecha
                    this.classList.add('activo');
                    this.textContent = 'Quitar';
                    campos.fechaField.disabled = true;
                    campos.fechaField.value = '';
                    campos.actualField.value = 'true';
                    campos.fechaField.removeAttribute('required');
                    
                    limpiarError(campos.fechaField);
                }
                
                // Validar
                setTimeout(() => validarTodo(), 200);
            });
        });
    }
    
    // ==================== LISTENERS DE CAMPOS ====================
    function setupCambiosCampos() {
        console.log('📝 Configurando listeners de campos...');
        
        let timeoutId;
        
        form.querySelectorAll('input, select, textarea').forEach(campo => {
            ['input', 'change', 'blur'].forEach(evento => {
                campo.addEventListener(evento, function() {
                    if (!validacionHabilitada) return;
                    
                    // Debounce
                    clearTimeout(timeoutId);
                    timeoutId = setTimeout(() => {
                        validarTodo();
                        // 🔹 NUEVO: Validar campo individual para DNI/teléfono
                        if (['cuit_dni', 'telefono'].includes(this.name)) {
                            validarCampoIndividual(this);
                        }
                    }, 300);
                });
            });
        });
        
        // 🔹 NUEVO: Validación en tiempo real para DNI y teléfono
        setupValidacionTiempoReal();
    }
    
    // 🔹 NUEVO: Función para validar campos individuales en tiempo real
    function setupValidacionTiempoReal() {
        const dniField = document.querySelector('[name="cuit_dni"]');
        const telefonoField = document.querySelector('[name="telefono"]');
        
        if (dniField) {
            dniField.addEventListener('input', function() {
                validarCampoIndividual(this);
            });
        }
        
        if (telefonoField) {
            telefonoField.addEventListener('input', function() {
                validarCampoIndividual(this);
            });
        }
    }
    
    function validarCampoIndividual(campo) {
        const nombre = campo.name;
        const valor = campo.value.trim();
        
        limpiarError(campo);
        
        // Validación DNI
        if (nombre === 'cuit_dni' && validacionHabilitada) {
            const dniLimpio = valor.replace(/\D/g, '');
            
            if (!dniLimpio) {
                if (campo.hasAttribute('required')) {
                    mostrarError(campo, 'El DNI es obligatorio');
                }
            } else if (dniLimpio.length < 7 || dniLimpio.length > 8) {
                mostrarError(campo, 'El DNI debe tener entre 7 y 8 dígitos');
            } else if (!/^\d+$/.test(dniLimpio)) {
                mostrarError(campo, 'El DNI solo puede contener números');
            }
        }
        
        // Validación teléfono
        if (nombre === 'telefono' && validacionHabilitada) {
            const telefonoLimpio = valor.replace(/\D/g, '');
            
            if (!telefonoLimpio) {
                if (campo.hasAttribute('required')) {
                    mostrarError(campo, 'El teléfono es obligatorio');
                }
            } else if (telefonoLimpio.length < 10 || telefonoLimpio.length > 11) {
                mostrarError(campo, 'El teléfono debe tener 10 u 11 dígitos');
            } else if (!/^\d+$/.test(telefonoLimpio)) {
                mostrarError(campo, 'El teléfono solo puede contener números');
            }
        }
        
        // Actualizar estado del botón después de validar campo individual
        actualizarEstadoBoton();
    }
    
    // ==================== BOTONES DINÁMICOS ====================
    function setupBotonesDinamicos() {
        const btnAgregar = document.getElementById(`agregar-${seccion}`);
        const btnEliminar = document.getElementById('eliminar-segunda');
        
        if (btnAgregar) {
            btnAgregar.addEventListener('click', agregarSegunda);
        }
        
        if (btnEliminar) {
            btnEliminar.addEventListener('click', eliminarSegunda);
        }
    }
    
    function agregarSegunda() {
        console.log('➕ Agregando segunda sección...');
        
        const contenedor = document.getElementById(`${seccion}-container`);
        if (!contenedor) return;
        
        // Mostrar contenedor
        contenedor.style.display = 'block';
        
        // Marcar como activa
        segundaSeccionActiva = true;
        
        // Marcar campos como requeridos
        const campos = obtenerCamposSeccion(true);
        Object.values(campos).forEach(campo => {
            if (campo && campo.type !== 'hidden' && !campo.name.includes('campoActual')) {
                campo.setAttribute('required', 'required');
            }
        });
        
        // Ocultar botón agregar
        document.getElementById(`agregar-${seccion}`).style.display = 'none';
        
        // Re-setup botones actual
        setTimeout(() => {
            setupBotonesActual();
            sincronizarBotonesActual();
            validarTodo();
        }, 200);
    }
    
    function eliminarSegunda() {
        if (!confirm(`¿Estás seguro de eliminar la segunda ${seccion}?`)) return;
        
        console.log('🗑️ Eliminando segunda sección...');
        
        // Limpiar todos los campos de segunda sección
        const campos = obtenerCamposSeccion(true);
        Object.values(campos).forEach(campo => {
            if (campo) {
                campo.value = '';
                campo.removeAttribute('required');
                limpiarError(campo);
            }
        });
        
        // Ocultar contenedor
        const contenedor = document.getElementById(`${seccion}-container`);
        if (contenedor) {
            contenedor.style.display = 'none';
        }
        
        // Mostrar botón agregar
        document.getElementById(`agregar-${seccion}`).style.display = 'block';
        
        // Marcar como inactiva
        segundaSeccionActiva = false;
        
        // Validar
        setTimeout(() => validarTodo(), 200);
    }
    
    // ==================== MARCAR REQUERIDOS ====================
    function marcarRequeridos() {
        console.log('✏️ Marcando campos requeridos...');
        
        // Primera sección SIEMPRE requerida
        const camposPrimera = obtenerCamposSeccion(false);
        Object.entries(camposPrimera).forEach(([key, campo]) => {
            if (campo && key !== 'actualField' && key !== 'fechaField') {
                campo.setAttribute('required', 'required');
            }
        });
        
        // Segunda sección: solo si está activa
        if (segundaSeccionActiva) {
            const camposSegunda = obtenerCamposSeccion(true);
            Object.entries(camposSegunda).forEach(([key, campo]) => {
                if (campo && key !== 'actualField' && key !== 'fechaField') {
                    campo.setAttribute('required', 'required');
                }
            });
        }
    }
    
    // ==================== VALIDACIÓN ====================
    function validarTodo() {
        if (!validacionHabilitada) return true;
        
        console.log('🔍 Validando formulario completo...');
        
        tieneErrores = false; // 🔹 NUEVO: Resetear estado de errores
        
        // Validar primera sección
        if (!validarSeccion(false)) {
            tieneErrores = true;
        }
        
        // Validar segunda solo si está activa
        if (segundaSeccionActiva && !validarSeccion(true)) {
            tieneErrores = true;
        }
        
        // Validar campos generales (para DNI y teléfono)
        validarCamposGenerales();
        
        // 🔹 NUEVO: Actualizar botón basado en errores
        actualizarEstadoBoton();
        
        console.log(`${!tieneErrores ? '✅' : '❌'} Resultado: ${!tieneErrores ? 'VÁLIDO' : 'INVÁLIDO'}`);
        
        return !tieneErrores;
    }
    
    // 🔹 NUEVO: Función para validar campos generales (DNI, teléfono)
    function validarCamposGenerales() {
        const dniField = document.querySelector('[name="cuit_dni"]');
        const telefonoField = document.querySelector('[name="telefono"]');
        
        if (dniField) {
            validarCampoIndividual(dniField);
        }
        
        if (telefonoField) {
            validarCampoIndividual(telefonoField);
        }
    }
    
    function validarSeccion(esSegunda) {
        const campos = obtenerCamposSeccion(esSegunda);
        let seccionValida = true;
        
        console.log(`  📋 Validando ${esSegunda ? 'segunda' : 'primera'} sección...`);
        
        // Validar cada campo principal
        Object.entries(campos).forEach(([key, campo]) => {
            if (!campo || key === 'actualField' || key === 'fechaField') return;
            
            limpiarError(campo);
            
            // Si es requerido y está vacío
            if (campo.hasAttribute('required') && (!campo.value || !campo.value.trim())) {
                mostrarError(campo, 'Este campo es requerido');
                seccionValida = false;
                tieneErrores = true; // 🔹 NUEVO: Marcar error
                console.log(`    ❌ Campo vacío: ${campo.name}`);
            }
            
            // Validación especial para tareas
            if (key === 'tareas' && campo.value.trim().length > 0 && campo.value.trim().length < 10) {
                mostrarError(campo, 'Las tareas deben tener al menos 10 caracteres');
                seccionValida = false;
                tieneErrores = true; // 🔹 NUEVO: Marcar error
                console.log(`    ❌ Tareas muy cortas`);
            }
        });
        
        // Validar lógica actual/fecha
        if (!validarLogicaActualFecha(esSegunda)) {
            seccionValida = false;
            tieneErrores = true; // 🔹 NUEVO: Marcar error
        }
        
        // Validar orden de fechas
        if (!validarOrdenFechas(esSegunda)) {
            seccionValida = false;
            tieneErrores = true; // 🔹 NUEVO: Marcar error
        }
        
        return seccionValida;
    }
    
    function validarLogicaActualFecha(esSegunda) {
        const campos = obtenerCamposSeccion(esSegunda);
        if (!campos.actualField || !campos.fechaField) return true;
        
        const esActual = campos.actualField.value === 'true';
        const tieneFecha = campos.fechaField.value && !campos.fechaField.disabled;
        
        limpiarError(campos.fechaField);
        
        // REGLA: Debe tener FECHA o estar marcado ACTUAL (pero no ambos)
        if (!tieneFecha && !esActual) {
            mostrarError(campos.fechaField, 'Debe ingresar una fecha o marcar como "Actual"');
            console.log(`    ❌ Falta fecha y no está marcado actual`);
            return false;
        }
        
        if (tieneFecha && esActual) {
            mostrarError(campos.fechaField, 'No puede tener fecha si está marcado como "Actual"');
            console.log(`    ❌ Tiene fecha Y está marcado actual`);
            return false;
        }
        
        return true;
    }
    
    function validarOrdenFechas(esSegunda) {
        const campos = obtenerCamposSeccion(esSegunda);
        
        if (!campos.inicioField || !campos.fechaField) return true;
        if (campos.fechaField.disabled || !campos.fechaField.value) return true;
        
        const inicio = new Date(campos.inicioField.value);
        const fin = new Date(campos.fechaField.value);
        
        if (inicio > fin) {
            mostrarError(campos.fechaField, 'La fecha de fin no puede ser anterior al inicio');
            console.log(`    ❌ Fecha fin antes del inicio`);
            return false;
        }
        
        return true;
    }
    
    // ==================== ERRORES ====================
    function mostrarError(campo, mensaje) {
        if (!campo) return;
        
        campo.classList.add('input-error');
        
        const parent = campo.parentNode.classList.contains('input-con-boton') 
            ? campo.parentNode.parentNode 
            : campo.parentNode;
        
        // Remover error previo
        const errorPrevio = parent.querySelector('.error-dinamico');
        if (errorPrevio) errorPrevio.remove();
        
        // Agregar nuevo
        const errorDiv = document.createElement('div');
        errorDiv.className = 'error-message error-dinamico';
        errorDiv.textContent = mensaje;
        errorDiv.style.cssText = 'color: #d32f2f; font-size: 0.875rem; margin-top: 4px;';
        
        parent.appendChild(errorDiv);
        
        tieneErrores = true; // 🔹 NUEVO: Marcar que hay errores
    }
    
    function limpiarError(campo) {
        if (!campo) return;
        
        campo.classList.remove('input-error');
        
        const parent = campo.parentNode.classList.contains('input-con-boton') 
            ? campo.parentNode.parentNode 
            : campo.parentNode;
        
        const error = parent.querySelector('.error-dinamico');
        if (error) error.remove();
    }
    
    // ==================== BOTÓN GUARDAR ====================
    // 🔹 NUEVO: Función actualizada para controlar estado del botón
    function actualizarEstadoBoton() {
        // Verificar si hay campos con clase 'input-error'
        const camposConError = document.querySelectorAll('.input-error').length > 0;
        
        // Verificar campos requeridos vacíos
        let camposRequeridosVacios = false;
        document.querySelectorAll('[required]').forEach(campo => {
            if (!campo.value || !campo.value.trim()) {
                camposRequeridosVacios = true;
            }
        });
        
        const hayErrores = camposConError || camposRequeridosVacios || tieneErrores;
        
        // 🔹 DESHABILITAR BOTÓN SI HAY ERRORES
        btnGuardar.disabled = hayErrores;
        btnGuardar.style.opacity = hayErrores ? '0.6' : '1';
        btnGuardar.style.cursor = hayErrores ? 'not-allowed' : 'pointer';
        btnGuardar.title = hayErrores ? 'Complete todos los campos obligatorios y corrija los errores' : 'Guardar cambios';
        
        mostrarEstado(!hayErrores);
    }
    
    function actualizarBoton(esValido) {
        btnGuardar.disabled = !esValido;
        btnGuardar.style.opacity = esValido ? '1' : '0.6';
        btnGuardar.style.cursor = esValido ? 'pointer' : 'not-allowed';
        btnGuardar.title = esValido ? 'Guardar cambios' : 'Complete todos los campos obligatorios';
        
        mostrarEstado(esValido);
    }
    
    function mostrarEstado(esValido) {
        let estado = document.getElementById('estado-val');
        
        if (!estado) {
            estado = document.createElement('div');
            estado.id = 'estado-val';
            estado.style.cssText = 'margin: 15px 0; padding: 12px; border-radius: 6px;';
            btnGuardar.parentNode.insertBefore(estado, btnGuardar);
        }
        
        if (esValido) {
            estado.innerHTML = '✅ Podés guardar los cambios';
            estado.style.cssText += 'background: #e8f5e9; border: 1px solid #4caf50; color: #2e7d32;';
        } else {
            estado.innerHTML = '❌ Completá los campos marcados en rojo y corregí los errores';
            estado.style.cssText += 'background: #ffebee; border: 1px solid #f44336; color: #c62828;';
        }
    }
    
    // ==================== SUBMIT ====================
    form.addEventListener('submit', function(e) {
        const esValido = validarTodo();
        
        if (!esValido) {
            e.preventDefault();
            
            // 🔹 NUEVO: Mostrar mensaje más específico
            const primerError = document.querySelector('.input-error');
            if (primerError) {
                primerError.scrollIntoView({ behavior: 'smooth', block: 'center' });
                primerError.focus();
            }
            
            // 🔹 NUEVO: Verificar si hay campos requeridos vacíos
            const camposRequeridos = Array.from(document.querySelectorAll('[required]'));
            const camposVacios = camposRequeridos.filter(campo => !campo.value || !campo.value.trim());
            
            if (camposVacios.length > 0) {
                alert('Complete todos los campos obligatorios antes de guardar.');
            } else {
                alert('Corregí los errores antes de guardar');
            }
            
            return false;
        }
        
        // 🔹 NUEVO: Deshabilitar botón durante el envío
        btnGuardar.disabled = true;
        btnGuardar.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Guardando...';
        btnGuardar.style.opacity = '0.6';
        btnGuardar.style.cursor = 'wait';
        
        return true;
    });
    
    // ==================== VALIDACIÓN SIMPLE ====================
    function setupValidacionSimple() {
        console.log('⚙️ Configurando validación simple...');
        setupCambiosCampos();
        
        // 🔹 NUEVO: Para secciones simples, también verificar estado inicial
        setTimeout(() => {
            actualizarEstadoBoton();
        }, 300);
    }
    
    // ==================== INICIAR ====================
    init();
});