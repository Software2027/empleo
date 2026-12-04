document.addEventListener('DOMContentLoaded', function() {
    const dniInput = document.getElementById('dni');
    const clearBtn = document.getElementById('clearBtn');
    const form = document.getElementById('buscarCvForm');
    
    // Formatear DNI mientras escribe (solo 7-8 dígitos)
    dniInput.addEventListener('input', function(e) {
        let value = e.target.value.replace(/\D/g, '');
        
        // Solo permitir hasta 8 dígitos para DNI
        if (value.length > 8) {
            value = value.substring(0, 8);
        }
        
        e.target.value = value;
    });
    
    // Limpiar campo
    clearBtn.addEventListener('click', function() {
        dniInput.value = '';
        dniInput.focus();
    });
    
    // Validación del formulario de DNI
    form.addEventListener('submit', function(event) {
        if (!form.checkValidity()) {
            event.preventDefault();
            event.stopPropagation();
        }
        
        // Validación personalizada del DNI
        const value = dniInput.value.replace(/\D/g, '');
        if (value.length < 7 || value.length > 8) {
            dniInput.setCustomValidity('El DNI debe tener entre 7 y 8 dígitos');
            event.preventDefault();
        } else {
            dniInput.setCustomValidity('');
        }
        
        form.classList.add('was-validated');
    });
    
    // Validación del formulario de correo (si existe)
    const buscarCorreoForm = document.getElementById('buscarCorreoForm');
    if (buscarCorreoForm) {
        buscarCorreoForm.addEventListener('submit', function(event) {
            const correoInput = buscarCorreoForm.querySelector('input[name="correo"]');
            const fechaInput = buscarCorreoForm.querySelector('input[name="fecha_nacimiento"]');
            
            // Validar correo
            const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
            if (!emailRegex.test(correoInput.value)) {
                correoInput.setCustomValidity('Por favor ingresa un correo electrónico válido');
                event.preventDefault();
            } else {
                correoInput.setCustomValidity('');
            }
            
            // Validar fecha (no futura)
            if (fechaInput.value) {
                const fecha = new Date(fechaInput.value);
                const hoy = new Date();
                if (fecha > hoy) {
                    fechaInput.setCustomValidity('La fecha de nacimiento no puede ser futura');
                    event.preventDefault();
                } else {
                    fechaInput.setCustomValidity('');
                }
            }
        });
    }
    
    // Autofocus en el campo al cargar
    dniInput.focus();
    
    // Si hay modal de correo, enfocar el primer campo
    const modalCorreo = document.getElementById('modalCorreo');
    if (modalCorreo && modalCorreo.classList.contains('show')) {
        const correoInput = modalCorreo.querySelector('input[name="correo"]');
        if (correoInput) {
            setTimeout(() => {
                correoInput.focus();
            }, 300);
        }
    }
    
    // Cerrar modal con Escape
    document.addEventListener('keydown', function(event) {
        if (event.key === 'Escape') {
            cerrarModalCorreo();
        }
    });
});