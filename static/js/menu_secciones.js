// sincronizar_menu.js
// Sincroniza automáticamente el menú lateral con la sección activa del formulario

document.addEventListener('DOMContentLoaded', function() {
    // 1. Obtener todos los elementos del menú
    const navItems = document.querySelectorAll('.nav-item');
    
    // 2. Mapear secciones a elementos del menú
    const mapeoSecciones = {
        'step-1': 'consulata-categoria',  // Preferencia -> Categoría
        'step-2': 'form1',                // Datos Personales -> D. Personales
        'step-3': 'form2',                // Formación -> Educación
        'step-4': 'form3',                // Experiencia -> Experiencia
        'step-5': 'form4',                // Archivo -> Archivos
    };
    
    // 3. Función para encontrar la sección activa
    function encontrarSeccionActiva() {
        // Buscar entre todas las secciones con ID
        const secciones = document.querySelectorAll('section[id]');
        
        for (let seccion of secciones) {
            const estilo = window.getComputedStyle(seccion);
            
            // Si la sección es visible
            if (estilo.display !== 'none' && estilo.visibility !== 'hidden') {
                return seccion.id;
            }
        }
        
        return null;
    }
    
    // 4. Función para actualizar el menú
    function actualizarMenu() {
        const seccionId = encontrarSeccionActiva();
        
        if (!seccionId) {
            console.log('No se encontró sección activa');
            return;
        }
        
        console.log(`Sección activa detectada: ${seccionId}`);
        
        // Obtener el data-form correspondiente
        const menuForm = mapeoSecciones[seccionId];
        
        if (!menuForm) {
            console.log(`No hay mapeo para sección: ${seccionId}`);
            return;
        }
        
        // Quitar 'active' de todos los elementos
        navItems.forEach(item => {
            item.classList.remove('active');
        });
        
        // Agregar 'active' al elemento correspondiente
        const itemActivo = document.querySelector(`[data-form="${menuForm}"]`);
        if (itemActivo) {
            itemActivo.classList.add('active');
            console.log(`Menú actualizado: ${menuForm} activo`);
        }
    }
    
    // 5. Configurar observador para cambios en botones de navegación
    function configurarObservadores() {
        // Observar clicks en botones Next
        document.querySelectorAll('[id^="next-"]').forEach(boton => {
            boton.addEventListener('click', function() {
                // Esperar un poco para que se complete el cambio de sección
                setTimeout(actualizarMenu, 50);
            });
        });
        
        // Observar clicks en botones Back
        document.querySelectorAll('[id^="back-"]').forEach(boton => {
            boton.addEventListener('click', function() {
                setTimeout(actualizarMenu, 50);
            });
        });
        
        // También observar cambios directos en las secciones
        const observer = new MutationObserver(function(mutations) {
            mutations.forEach(function(mutation) {
                if (mutation.type === 'attributes' && 
                    (mutation.attributeName === 'style' || mutation.attributeName === 'class')) {
                    
                    // Esperar un poco y actualizar
                    setTimeout(actualizarMenu, 100);
                }
            });
        });
        
        // Observar todas las secciones con ID
        document.querySelectorAll('section[id]').forEach(seccion => {
            observer.observe(seccion, {
                attributes: true,
                attributeFilter: ['style', 'class']
            });
        });
    }
    
    // 6. Función para navegar desde el menú
    function configurarClicksMenu() {
        navItems.forEach(item => {
            item.addEventListener('click', function(e) {
                e.preventDefault();
                
                const menuForm = this.getAttribute('data-form');
                
                // Encontrar qué sección corresponde a este menú
                let seccionId = null;
                for (const [id, form] of Object.entries(mapeoSecciones)) {
                    if (form === menuForm) {
                        seccionId = id;
                        break;
                    }
                }
                
                if (seccionId && document.getElementById(seccionId)) {
                    // Ocultar todas las secciones
                    document.querySelectorAll('section[id]').forEach(sec => {
                        sec.style.display = 'none';
                    });
                    
                    // Mostrar la sección seleccionada
                    const seccion = document.getElementById(seccionId);
                    seccion.style.display = 'block';
                    
                    // Actualizar menú
                    actualizarMenu();
                    
                    // Scroll al inicio
                    window.scrollTo(0, 0);
                }
            });
        });
    }
    
    // 7. Inicializar todo
    function inicializar() {
        // Primera actualización
        actualizarMenu();
        
        // Configurar observadores
        configurarObservadores();
        
        // Configurar clicks en menú
        configurarClicksMenu();
        
        // También actualizar periódicamente por si acaso
        setInterval(actualizarMenu, 1000);
        
        console.log('✅ Sincronización menú-sección inicializada');
    }
    
    // 8. Ejecutar inicialización
    inicializar();
    
    // 9. Exponer funciones para uso externo si es necesario
    window.sincronizarMenu = {
        actualizar: actualizarMenu,
        irASeccion: function(seccionId) {
            // Ocultar todas
            document.querySelectorAll('section[id]').forEach(sec => {
                sec.style.display = 'none';
            });
            
            // Mostrar la indicada
            const seccion = document.getElementById(seccionId);
            if (seccion) {
                seccion.style.display = 'block';
                actualizarMenu();
            }
        }
    };
});