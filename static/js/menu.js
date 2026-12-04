// menu.js - Control del menú hamburguesa

document.addEventListener('DOMContentLoaded', function() {
    const menuToggle = document.getElementById('menu-toggle');
    const navbar = document.getElementById('navbar');
    const body = document.body;

    if (menuToggle && navbar) {
        // Función para abrir/cerrar el menú
        function toggleMenu() {
            const isOpen = navbar.classList.contains('active');
            
            if (isOpen) {
                closeMenu();
            } else {
                openMenu();
            }
        }

        function openMenu() {
            navbar.classList.add('active');
            menuToggle.classList.add('active');
            menuToggle.innerHTML = '&#10005;'; // Icono X
            body.classList.add('menu-open');
        }

        function closeMenu() {
            navbar.classList.remove('active');
            menuToggle.classList.remove('active');
            menuToggle.innerHTML = '&#9776;'; // Icono hamburguesa
            body.classList.remove('menu-open');
        }

        // Evento click en el botón hamburguesa
        menuToggle.addEventListener('click', function(e) {
            e.stopPropagation();
            toggleMenu();
        });

        // Cerrar menú al hacer click fuera
        document.addEventListener('click', function(e) {
            if (navbar.classList.contains('active') && 
                !navbar.contains(e.target) && 
                !menuToggle.contains(e.target)) {
                closeMenu();
            }
        });

        // Cerrar menú al hacer click en un enlace (para navegación)
        const navLinks = navbar.querySelectorAll('a');
        navLinks.forEach(link => {
            link.addEventListener('click', function() {
                closeMenu();
            });
        });

        // Cerrar menú con tecla Escape
        document.addEventListener('keydown', function(e) {
            if (e.key === 'Escape' && navbar.classList.contains('active')) {
                closeMenu();
            }
        });

        // Ajustar en resize de ventana
        window.addEventListener('resize', function() {
            if (window.innerWidth > 768 && navbar.classList.contains('active')) {
                closeMenu();
            }
        });
    }
});