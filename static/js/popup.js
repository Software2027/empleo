// popup.js - Control mejorado del popup

document.addEventListener('DOMContentLoaded', function() {
    const roundButton = document.querySelector('.round-button');
    const popup = document.getElementById('popup');
    const popupOverlay = document.createElement('div');
    
    // Crear overlay para cerrar al hacer click fuera
    popupOverlay.className = 'popup-overlay';
    document.body.appendChild(popupOverlay);

    // Función para abrir el popup
    function openPopup() {
        popup.classList.add('activo');
        popupOverlay.classList.add('activo');
        document.body.style.overflow = 'hidden'; // Prevenir scroll
    }

    // Función para cerrar el popup
    function closePopup() {
        popup.classList.remove('activo');
        popupOverlay.classList.remove('activo');
        document.body.style.overflow = ''; // Restaurar scroll
    }

    // Evento click en el botón redondo
    roundButton.addEventListener('click', function(e) {
        e.stopPropagation();
        if (popup.classList.contains('activo')) {
            closePopup();
        } else {
            openPopup();
        }
    });

    // Cerrar popup al hacer click en el overlay o en cualquier parte de la pantalla
    popupOverlay.addEventListener('click', closePopup);
    
    // También cerrar al hacer click en cualquier parte del documento
    document.addEventListener('click', function(e) {
        if (popup.classList.contains('activo') && 
            !popup.contains(e.target) && 
            !roundButton.contains(e.target)) {
            closePopup();
        }
    });

    // Prevenir que el click dentro del popup lo cierre
    popup.addEventListener('click', function(e) {
        e.stopPropagation();
    });

    // Cerrar popup con la tecla Escape
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape' && popup.classList.contains('activo')) {
            closePopup();
        }
    });

    // Efecto de vibración al hacer hover en el botón
    roundButton.addEventListener('mouseenter', function() {
        this.style.animation = 'vibrate 0.3s ease';
    });

    roundButton.addEventListener('animationend', function() {
        this.style.animation = '';
    });
});

// Agregar animación de vibración
const style = document.createElement('style');
style.textContent = `
    @keyframes vibrate {
        0%, 100% { transform: translateX(0) scale(1.1); }
        25% { transform: translateX(-2px) scale(1.1); }
        50% { transform: translateX(2px) scale(1.1); }
        75% { transform: translateX(-2px) scale(1.1); }
    }
    
    @keyframes popupBounce {
        0% {
            transform: scale(0.8) translateY(20px);
            opacity: 0;
        }
        50% {
            transform: scale(1.05);
        }
        100% {
            transform: scale(1) translateY(0);
            opacity: 1;
        }
    }
`;
document.head.appendChild(style);