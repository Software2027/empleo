// Funciones para manejar archivos
function openFile(filename) {
    window.open('/archivos/' + filename, '_blank');
    console.log('Abriendo archivo:', filename);
}

function downloadFile(filename) {
    const link = document.createElement('a');
    link.href = '/archivos/' + filename;
    link.download = filename;
    link.click();
    console.log('Descargando archivo:', filename);
}

// Sistema de filtros
document.addEventListener('DOMContentLoaded', function() {
    const filterToggle = document.getElementById('filterToggle');
    const filtersPanel = document.getElementById('filtersPanel');
    const closeFilters = document.getElementById('closeFilters');
    const applyFilters = document.getElementById('applyFilters');
    const clearFilters = document.getElementById('clearFilters');

    // Mostrar/ocultar panel de filtros
    filterToggle.addEventListener('click', function() {
        const isVisible = filtersPanel.style.display === 'block';
        filtersPanel.style.display = isVisible ? 'none' : 'block';
    });

    // Cerrar panel
    closeFilters.addEventListener('click', function() {
        filtersPanel.style.display = 'none';
    });

    // Aplicar filtros
    applyFilters.addEventListener('click', function() {
        const edad = document.getElementById('edad').value;
        const empleo = document.getElementById('empleo').value;
        const genero = document.getElementById('genero').value;
        const grado = document.getElementById('grado').value;
        const experiencia = document.getElementById('experiencia').value;

        console.log('Filtros aplicados:', {
            edad,
            empleo,
            genero,
            grado,
            experiencia,
        });

        // Construir URL con parámetros de filtro
        const params = new URLSearchParams();
        
        if (edad) params.append('edad', edad);
        if (empleo) params.append('empleo', empleo);
        if (genero) params.append('genero', genero);
        if (grado) params.append('grado', grado);
        if (experiencia) params.append('experiencia', experiencia);

        // Recargar la página con los filtros aplicados
        const currentUrl = window.location.href.split('?')[0];
        window.location.href = currentUrl + (params.toString() ? '?' + params.toString() : '');
    });

    // Limpiar filtros
    clearFilters.addEventListener('click', function() {
        // Redirigir a la URL sin parámetros de filtro
        const currentUrl = window.location.href.split('?')[0];
        window.location.href = currentUrl;
    });

    // Cerrar panel al hacer clic fuera
    document.addEventListener('click', function(e) {
        if (filtersPanel && !filtersPanel.contains(e.target) && e.target !== filterToggle) {
            filtersPanel.style.display = 'none';
        }
    });

    // Preservar los valores de los filtros actuales
    function preservarFiltros() {
        const urlParams = new URLSearchParams(window.location.search);
        
        if (urlParams.get('edad')) {
            document.getElementById('edad').value = urlParams.get('edad');
        }
        if (urlParams.get('genero')) {
            document.getElementById('genero').value = urlParams.get('genero');
        }
        if (urlParams.get('grado')) {
            document.getElementById('grado').value = urlParams.get('grado');
        }
        if (urlParams.get('experiencia')) {
            document.getElementById('experiencia').value = urlParams.get('experiencia');
        }
    }

    // Ejecutar al cargar la página
    preservarFiltros();
});