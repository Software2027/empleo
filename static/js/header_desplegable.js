function initMenuToggle() {
    const menuToggle = document.getElementById('menuToggle');
    const mainMenu = document.getElementById('mainMenu');
    const menuOverlay = document.getElementById('menuOverlay');
    const body = document.body;
    const icon = menuToggle ? menuToggle.querySelector('i') : null;
    
    if (!menuToggle || !mainMenu) return;
    
    // Detectar si es desktop o móvil
    function isMobile() {
        return window.innerWidth <= 992;
    }
    
    // Función para alternar submenús
    function toggleSubmenu(element) {
        const hasSubmenu = element.classList.contains('has-submenu');
        if (hasSubmenu) {
            // Cerrar otros submenús
            document.querySelectorAll('.nav-item.has-submenu').forEach(item => {
                if (item !== element) {
                    item.classList.remove('active');
                }
            });
            
            // Alternar el submenú actual
            element.classList.toggle('active');
            return true; // Indica que se manejó un submenú
        }
        return false; // No era un submenú
    }
    
    // Agregar event listeners para submenús
    function initSubmenuListeners() {
        const menuItems = document.querySelectorAll('.nav-item.has-submenu > a');
        
        menuItems.forEach(item => {
            item.addEventListener('click', function(e) {
                e.preventDefault();
                const parentItem = this.closest('.nav-item.has-submenu');
                if (parentItem) {
                    toggleSubmenu(parentItem);
                }
            });
        });
        
        // Cerrar submenús al hacer clic fuera
        document.addEventListener('click', function(e) {
            if (!e.target.closest('.nav-item.has-submenu')) {
                document.querySelectorAll('.nav-item.has-submenu').forEach(item => {
                    item.classList.remove('active');
                });
            }
        });
    }
    
    // INICIALIZACIÓN: Configurar según el tamaño de pantalla
    function setupForScreenSize() {
        if (isMobile()) {
            // EN MÓVIL: MOSTRAR HEADER COMPLETO, NO BOTÓN TOGGLE
            menuToggle.style.display = 'none'; // Ocultar botón
            menuOverlay.style.display = 'none'; // Ocultar overlay
            mainMenu.classList.add('expanded'); // Mostrar menú expandido siempre
            body.classList.remove('menu-open');
            
            // Mostrar el header completo
            if (document.querySelector('header')) {
                document.querySelector('header').style.display = 'block';
            }
            
            // Cambiar CSS para móvil
            mainMenu.style.position = 'relative';
            mainMenu.style.left = '0';
            mainMenu.style.width = '100%';
            mainMenu.style.height = 'auto';
            mainMenu.style.minHeight = 'auto';
            mainMenu.style.transform = 'none';
            
        } else {
            // En desktop: comportamiento normal
            menuToggle.style.display = 'none';
            menuOverlay.style.display = 'none';
            mainMenu.classList.remove('expanded');
            
            // Resetear estilos
            mainMenu.style.position = '';
            mainMenu.style.left = '';
            mainMenu.style.width = '';
            mainMenu.style.height = '';
            mainMenu.style.minHeight = '';
            mainMenu.style.transform = '';
            
            if (document.querySelector('header')) {
                document.querySelector('header').style.display = 'block';
            }
            
            if (icon) {
                icon.classList.remove('fa-times');
                icon.classList.add('fa-bars');
            }
        }
        
        // Inicializar listeners de submenús
        initSubmenuListeners();
    }
    
    // Detectar cambios de tamaño de ventana
    let resizeTimeout;
    window.addEventListener('resize', function() {
        clearTimeout(resizeTimeout);
        resizeTimeout = setTimeout(() => {
            setupForScreenSize();
        }, 100);
    });
    
    // Inicializar
    setupForScreenSize();
}

// Inicializar cuando el DOM esté listo
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initMenuToggle);
} else {
    initMenuToggle();
}

// También inicializar cuando la página se carga completamente
window.addEventListener('load', initMenuToggle);