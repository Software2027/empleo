// Sistema de Mensajes Mejorado
document.addEventListener('DOMContentLoaded', function() {
    inicializarMensajes();
    
    // También puedes usar esto para mostrar mensajes desde JS
    window.mostrarMensaje = mostrarMensajePersonalizado;
});

function inicializarMensajes() {
    // Configurar auto-cierre después de 5 segundos
    const mensajes = document.querySelectorAll('.mensajes .mensaje');
    
    mensajes.forEach(function(mensaje, index) {
        // Retraso escalonado para animaciones
        mensaje.style.animationDelay = `${index * 0.1}s`;
        
        // 🔹 Asegurar que el z-index sea el más alto
        mensaje.style.zIndex = '10011';
        
        // Configurar auto-cierre
        const duracion = obtenerDuracionPorTipo(mensaje.className);
        let timeoutId;
        
        function iniciarAutoCierre() {
            timeoutId = setTimeout(() => {
                cerrarMensajeElemento(mensaje);
            }, duracion);
        }
        
        function cancelarAutoCierre() {
            if (timeoutId) {
                clearTimeout(timeoutId);
            }
        }
         
        // Pausar auto-cierre cuando el mouse está sobre el mensaje
        mensaje.addEventListener('mouseenter', cancelarAutoCierre);
        mensaje.addEventListener('mouseleave', iniciarAutoCierre);
        
        // Iniciar auto-cierre
        iniciarAutoCierre();
        
        // Configurar botón de cerrar si no tiene
        const btnCerrar = mensaje.querySelector('.mensaje-cerrar');
        if (!btnCerrar) {
            const nuevoBtn = document.createElement('button');
            nuevoBtn.className = 'mensaje-cerrar';
            nuevoBtn.innerHTML = '&times;';
            nuevoBtn.setAttribute('aria-label', 'Cerrar mensaje');
            nuevoBtn.onclick = function() {
                cerrarMensajeElemento(mensaje);
            };
            mensaje.appendChild(nuevoBtn);
        }
    });
    
    // 🔹 Asegurar que el contenedor tenga el z-index más alto
    const contenedor = document.querySelector('.mensajes');
    if (contenedor) {
        contenedor.style.zIndex = '10010';
    }
}

function obtenerDuracionPorTipo(className) {
    if (className.includes('error')) return 8000;    // 8 segundos para errores
    if (className.includes('warning')) return 7000;  // 7 segundos para advertencias
    if (className.includes('success')) return 6000;  // 🔹 Aumentado a 6 segundos para éxito
    if (className.includes('info')) return 5000;     // 5 segundos para info
    return 4000; // 4 segundos por defecto
}

function cerrarMensaje(button) {
    const mensaje = button.closest('.mensaje');
    cerrarMensajeElemento(mensaje);
}

function cerrarMensajeElemento(mensaje) {
    if (!mensaje) return;
    
    // Animación de salida más suave
    mensaje.style.animation = 'slideOut 0.4s cubic-bezier(0.6, -0.28, 0.735, 0.045) forwards';
    
    // Remover después de la animación
    setTimeout(() => {
        if (mensaje.parentNode) {
            mensaje.parentNode.removeChild(mensaje);
            
            // Si no quedan mensajes, remover el contenedor
            const contenedor = document.querySelector('.mensajes');
            if (contenedor && contenedor.children.length === 0) {
                contenedor.remove();
            }
        }
    }, 400);
}

// Función para mostrar mensajes desde JavaScript
function mostrarMensajePersonalizado(texto, tipo = 'info', duracion = null) {
    // Crear contenedor si no existe
    let contenedor = document.querySelector('.mensajes');
    if (!contenedor) {
        contenedor = document.createElement('div');
        contenedor.className = 'mensajes';
        contenedor.style.zIndex = '10010'; // 🔹 Asegurar z-index alto
        document.body.appendChild(contenedor);
    }
    
    // Crear el mensaje
    const mensaje = document.createElement('div');
    mensaje.className = `mensaje ${tipo}`;
    mensaje.style.zIndex = '10011'; // 🔹 Z-index aún más alto para el mensaje individual
    
    // Mapear tipos a iconos
    const iconos = {
        'success': '✓',
        'error': '✗',
        'info': 'ℹ',
        'warning': '⚠',
        'debug': '⚙'
    };
    
    const icono = iconos[tipo] || 'ℹ';
    
    // 🔹 Personalizar icono para success con color principal
    let iconoHTML = icono;
    if (tipo === 'success') {
        iconoHTML = `<span style="color: #338c33; font-weight: bold;">${icono}</span>`;
    }
    
    mensaje.innerHTML = `
        <span class="mensaje-icono">${iconoHTML}</span>
        <span class="mensaje-texto">${texto}</span>
        <button class="mensaje-cerrar" aria-label="Cerrar mensaje">&times;</button>
    `;
    
    // Agregar al contenedor (al principio para que aparezca arriba)
    contenedor.insertBefore(mensaje, contenedor.firstChild);
    
    // Configurar eventos 
    const btnCerrar = mensaje.querySelector('.mensaje-cerrar');
    btnCerrar.onclick = function() {
        cerrarMensajeElemento(mensaje);
    };
    
    // Inicializar (para aplicar animaciones y auto-cierre)
    inicializarMensajes();
    
    // Si se especificó una duración personalizada
    if (duracion) {
        setTimeout(() => {
            cerrarMensajeElemento(mensaje);
        }, duracion);
    }
    
    return mensaje;
}

// API simple para usar desde otras partes
window.Mensaje = {
    success: (texto, duracion) => {
        const mensaje = mostrarMensajePersonalizado(texto, 'success', duracion);
        // 🔹 Agregar efecto especial para mensajes de éxito
        mensaje.classList.add('progreso');
        return mensaje;
    },
    error: (texto, duracion) => mostrarMensajePersonalizado(texto, 'error', duracion),
    info: (texto, duracion) => mostrarMensajePersonalizado(texto, 'info', duracion),
    warning: (texto, duracion) => mostrarMensajePersonalizado(texto, 'warning', duracion),
    cerrarTodos: () => {
        document.querySelectorAll('.mensajes .mensaje').forEach(mensaje => {
            cerrarMensajeElemento(mensaje);
        });
    }
};