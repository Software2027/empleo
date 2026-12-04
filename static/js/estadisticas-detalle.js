// estadisticas-detalle-fixed.js
document.addEventListener('DOMContentLoaded', function() {
    console.log('Script de estadísticas detalle cargado');
    
    const URL_BASE = '/panel/';
    
    // Crear modal dinámicamente - SOLO HTML
    const modalHTML = `
        <div id="estadisticasModal" class="estadisticas-modal">
            <div class="estadisticas-modal-content">
                <!-- Header con gradiente -->
                <div class="estadisticas-modal-header">
                    <div class="header-top">
                        <h2 id="modalTitulo">
                            <svg viewBox="0 0 24 24">
                                <path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm0 16H5V5h14v14z"/>
                                <path d="M7 12h2v5H7zm8-5h2v10h-2zm-4 7h2v3h-2zm0-4h2v2h-2z"/>
                            </svg>
                            <span>Detalles de CVs</span>
                        </h2>
                        <button class="estadisticas-close" type="button">
                            <svg viewBox="0 0 24 24">
                                <path d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/>
                            </svg>
                        </button>
                    </div>
                    
                    <!-- Resumen estadísticas -->
                    <div class="header-info">
                        <div class="header-info-item">
                            <svg viewBox="0 0 24 24">
                                <path d="M9 11H7v2h2v-2zm4 0h-2v2h2v-2zm4 0h-2v2h2v-2zm2-7h-1V2h-2v2H8V2H6v2H5c-1.11 0-1.99.9-1.99 2L3 20c0 1.1.89 2 2 2h14c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 16H5V9h14v11z"/>
                            </svg>
                            <span id="periodoCVs"></span>
                        </div>
                        <div class="header-info-item">
                            <svg viewBox="0 0 24 24">
                                <path d="M16 11c1.66 0 2.99-1.34 2.99-3S17.66 5 16 5c-1.66 0-3 1.34-3 3s1.34 3 3 3zm-8 0c1.66 0 2.99-1.34 2.99-3S9.66 5 8 5C6.34 5 5 6.34 5 8s1.34 3 3 3zm0 2c-2.33 0-7 1.17-7 3.5V19h14v-2.5c0-2.33-4.67-3.5-7-3.5zm8 0c-.29 0-.62.02-.97.05 1.16.84 1.97 1.97 1.97 3.45V19h6v-2.5c0-2.33-4.67-3.5-7-3.5z"/>
                            </svg>
                            <span id="totalCVs">0 CVs encontrados</span>
                        </div>
                    </div>
                </div>
                
                <!-- Body -->
                <div class="estadisticas-modal-body">
                    <!-- Loading state -->
                    <div class="estadisticas-loading">
                        <div class="spinner"></div>
                        <p>Cargando detalles...</p>
                    </div>
                    
                    <!-- Tabla de resultados -->
                    <div id="estadisticasDetalles">
                        <div class="estadisticas-tabla-container">
                            <table class="estadisticas-tabla">
                                <thead>
                                    <tr>
                                        <th>
                                            <div class="th-content">
                                                <svg viewBox="0 0 24 24">
                                                    <path d="M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z"/>
                                                </svg>
                                                <span>Nombre</span>
                                            </div>
                                        </th>
                                        <th>
                                            <div class="th-content">
                                                <svg viewBox="0 0 24 24">
                                                    <path d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5c-1.38 0-2.5-1.12-2.5-2.5s1.12-2.5 2.5-2.5 2.5 1.12 2.5 2.5-1.12 2.5-2.5 2.5z"/>
                                                </svg>
                                                <span>Categoría</span>
                                            </div>
                                        </th>
                                        <th>
                                            <div class="th-content">
                                                <svg viewBox="0 0 24 24">
                                                    <path d="M11.99 2C6.47 2 2 6.48 2 12s4.47 10 9.99 10C17.52 22 22 17.52 22 12S17.52 2 11.99 2zM12 20c-4.42 0-8-3.58-8-8s3.58-8 8-8 8 3.58 8 8-3.58 8-8 8zm.5-13H11v6l5.25 3.15.75-1.23-4.5-2.67z"/>
                                                </svg>
                                                <span>Fecha de Registro</span>
                                            </div>
                                        </th>
                                    </tr>
                                </thead>
                                <tbody id="tablaDetalles"></tbody>
                            </table>
                        </div>
                    </div>
                    
                    <!-- Estado vacío -->
                    <div id="estadisticasVacio" class="estadisticas-vacio">
                        <svg viewBox="0 0 24 24">
                            <path d="M19 5v14H5V5h14m0-2H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-4.86 8.86l-3 3.87L9 13.14 6 17h12l-3.86-5.14z"/>
                        </svg>
                        <p>No se encontraron CVs para este período</p>
                        <small>Intenta con otro período de tiempo</small>
                    </div>
                    
                    <!-- Estado error -->
                    <div id="estadisticasError" class="estadisticas-error">
                        <svg viewBox="0 0 24 24">
                            <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm1 15h-2v-2h2v2zm0-4h-2V7h2v6z"/>
                        </svg>
                        <p id="errorMensaje"></p>
                    </div>
                </div>
                
                <!-- Footer -->
                <div class="estadisticas-modal-footer">
                    <button type="button" id="modalCerrarBtn">
                        <svg viewBox="0 0 24 24">
                            <path d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/>
                        </svg>
                        Cerrar
                    </button>
                </div>
            </div>
        </div>
    `;
    
    // Verificar si el modal ya existe
    if (!document.getElementById('estadisticasModal')) {
        document.body.insertAdjacentHTML('beforeend', modalHTML);
    }
    
    const modal = document.getElementById('estadisticasModal');
    const closeBtn = modal.querySelector('.estadisticas-close');
    const cerrarBtn = document.getElementById('modalCerrarBtn');
    const errorElement = document.getElementById('estadisticasError');
    const errorMensaje = document.getElementById('errorMensaje');
    
    // Función para abrir modal con detalles
    function abrirModalConDetalles(periodo) {
        console.log('Abriendo modal para periodo:', periodo);
        
        let categoria = null;
        const path = window.location.pathname;
        
        if (path.includes('/categoria/')) {
            const match = path.match(/\/categoria\/([^\/]+)/);
            if (match) {
                categoria = match[1];
            }
        }
        
        let url = `${URL_BASE}detalles-estadisticas/?periodo=${periodo}`;
        if (categoria) {
            url += `&categoria=${encodeURIComponent(categoria)}`;
        }
        
        modal.style.display = 'block';
        document.querySelector('.estadisticas-loading').style.display = 'flex';
        document.getElementById('estadisticasDetalles').style.display = 'none';
        document.getElementById('estadisticasVacio').style.display = 'none';
        errorElement.style.display = 'none';
        
        const titulos = {
            '24hs': 'Últimas 24 horas',
            'semana': 'Última semana',
            'mes': 'Último mes'
        };
        document.getElementById('modalTitulo').querySelector('span').textContent = titulos[periodo] || 'Detalles de CVs';
        document.getElementById('periodoCVs').textContent = titulos[periodo] || periodo;
        
        fetch(url, {
            headers: {
                'X-Requested-With': 'XMLHttpRequest'
            }
        })
        .then(response => {
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            return response.json();
        })
        .then(data => {
            mostrarDatos(data);
        })
        .catch(error => {
            console.error('Error en la petición:', error);
            mostrarError(`Error al cargar los detalles: ${error.message}`);
        });
    }
    
    function mostrarDatos(data) {
        document.querySelector('.estadisticas-loading').style.display = 'none';
        
        if (data.error) {
            mostrarError(data.error);
            return;
        }
        
        const total = data.total || 0;
        document.getElementById('totalCVs').textContent = `${total} CV${total !== 1 ? 's' : ''} encontrado${total !== 1 ? 's' : ''}`;
        
        const tabla = document.getElementById('tablaDetalles');
        tabla.innerHTML = '';
        
        if (total > 0 && data.detalles && data.detalles.length > 0) {
            data.detalles.forEach((item, index) => {
                const fila = document.createElement('tr');
                fila.style.animationDelay = `${index * 0.05}s`;
                
                let fechaFormateada = item.fecha_creacion || 'No especificada';
                
                fila.innerHTML = `
                    <td>${item.nombre_completo || 'No especificado'}</td>
                    <td>${item.categoria || 'No especificada'}</td>
                    <td>${fechaFormateada}</td>
                `;
                tabla.appendChild(fila);
            });
            document.getElementById('estadisticasDetalles').style.display = 'block';
        } else {
            document.getElementById('estadisticasVacio').style.display = 'block';
        }
    }
    
    function mostrarError(mensaje) {
        document.querySelector('.estadisticas-loading').style.display = 'none';
        errorMensaje.textContent = mensaje;
        errorElement.style.display = 'block';
    }
    
    // Hacer clickeables las tarjetas de estadísticas - VERSIÓN SIMPLIFICADA
    function configurarTarjetasEstadisticas() {
        const tarjetas = document.querySelectorAll('.estadistica-card');
        
        tarjetas.forEach((tarjeta) => {
            // Verificar si ya tiene el event listener
            if (tarjeta.dataset.clickable === 'true') return;
            
            const label = tarjeta.querySelector('.estadistica-label');
            if (!label) return;
            
            const texto = label.textContent.toLowerCase();
            let periodo = null;
            
            if (texto.includes('24hs') || texto.includes('24 horas')) periodo = '24hs';
            else if (texto.includes('semana')) periodo = 'semana';
            else if (texto.includes('mes')) periodo = 'mes';
            
            if (periodo) {
                // Marcar como configurada
                tarjeta.dataset.clickable = 'true';
                tarjeta.dataset.periodo = periodo;
                
                // Añadir event listener directamente (sin clonar)
                tarjeta.addEventListener('click', function(e) {
                    e.preventDefault();
                    e.stopPropagation();
                    abrirModalConDetalles(periodo);
                });
                
                // Añadir indicador visual
                tarjeta.style.cursor = 'pointer';
                tarjeta.title = `Ver detalles de ${periodo}`;
            }
        });
    }
    
    // Configurar cierre del modal
    closeBtn.addEventListener('click', () => {
        modal.style.display = 'none';
    });
    
    cerrarBtn.addEventListener('click', () => {
        modal.style.display = 'none';
    });
    
    window.addEventListener('click', (event) => {
        if (event.target === modal) {
            modal.style.display = 'none';
        }
    });
    
    window.addEventListener('keydown', (event) => {
        if (event.key === 'Escape' && modal.style.display === 'block') {
            modal.style.display = 'none';
        }
    });
    
    // Inicializar - múltiples intentos
    function inicializar() {
        console.log('Inicializando tarjetas de estadísticas...');
        configurarTarjetasEstadisticas();
        
        // También intentar después de que se cargue completamente la página
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', configurarTarjetasEstadisticas);
        }
        
        // Verificar periódicamente por contenido dinámico
        setTimeout(configurarTarjetasEstadisticas, 1000);
        setTimeout(configurarTarjetasEstadisticas, 3000);
    }
    
    // Iniciar
    if (document.readyState === 'complete' || document.readyState === 'interactive') {
        inicializar();
    } else {
        document.addEventListener('DOMContentLoaded', inicializar);
    }
    
    // También configurar cuando haya cambios en el DOM
    const observer = new MutationObserver((mutations) => {
        let shouldReconfigure = false;
        mutations.forEach((mutation) => {
            if (mutation.addedNodes.length > 0) {
                shouldReconfigure = true;
            }
        });
        if (shouldReconfigure) {
            setTimeout(configurarTarjetasEstadisticas, 100);
        }
    });
    
    observer.observe(document.body, { 
        childList: true, 
        subtree: true 
    });
});