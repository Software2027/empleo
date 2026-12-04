// admin_usuario_form.js - Simplificado y funcional

document.addEventListener('DOMContentLoaded', function() {
    console.log('=== INICIANDO FORMULARIO USUARIO ===');
    
    // ============================================
    // 1. MANEJO DE PERMISOS POR CATEGORÍA
    // ============================================
    const todasCheckbox = document.getElementById('check_todas_categorias');
    const categoriasCheckboxes = document.querySelectorAll('.categoria-checkbox');
    const permisosGrid = document.getElementById('permisosGrid');
    const dividerEspecificas = document.getElementById('dividerEspecificas');
    
    // Función para actualizar el estado de los checkboxes de categorías
    function actualizarPermisos() {
        if (!todasCheckbox) return;
        
        const todasMarcadas = todasCheckbox.checked;
        
        categoriasCheckboxes.forEach(checkbox => {
            if (todasMarcadas) {
                // Si "Todas" está marcado, deshabilitar y desmarcar específicas
                checkbox.disabled = true;
                checkbox.checked = false;
                
                // Cambiar estilo visual
                const label = checkbox.closest('.checkbox-label');
                if (label) {
                    label.style.opacity = '0.5';
                    label.style.cursor = 'not-allowed';
                }
            } else {
                // Si "Todas" NO está marcado, habilitar específicas
                checkbox.disabled = false;
                
                const label = checkbox.closest('.checkbox-label');
                if (label) {
                    label.style.opacity = '1';
                    label.style.cursor = 'pointer';
                }
            }
        });
        
        // Mostrar/ocultar el divisor
        if (dividerEspecificas) {
            dividerEspecificas.style.display = todasMarcadas ? 'none' : 'block';
        }
        
        console.log('Permisos actualizados - Todas marcadas:', todasMarcadas);
    }
    
    // Event listener para "Todas las categorías"
    if (todasCheckbox) {
        todasCheckbox.addEventListener('change', actualizarPermisos);
        actualizarPermisos(); // Ejecutar al cargar
    }
    
    // ============================================
    // 2. DEBUG AL ENVIAR FORMULARIO
    // ============================================
    const form = document.getElementById('usuarioForm');
    if (form) {
        form.addEventListener('submit', function(e) {
            console.log('=== ENVIANDO FORMULARIO ===');
            
            if (todasCheckbox) {
                console.log('✓ "Todas las categorías" marcado:', todasCheckbox.checked);
            }
            
            const categoriasSeleccionadas = [];
            categoriasCheckboxes.forEach(cb => {
                if (cb.checked && !cb.disabled) {
                    const slug = cb.getAttribute('data-categoria-slug');
                    const nombre = cb.closest('.checkbox-label')?.querySelector('.checkbox-text')?.textContent || slug;
                    categoriasSeleccionadas.push({slug, nombre});
                    console.log(`✓ Categoría seleccionada: ${slug} - ${nombre}`);
                }
            });
            
            console.log(`✓ Total categorías seleccionadas: ${categoriasSeleccionadas.length}`);
            
            if (!todasCheckbox?.checked && categoriasSeleccionadas.length === 0) {
                console.warn('⚠️ ADVERTENCIA: No se seleccionó ninguna categoría');
                // El servidor mostrará el error
            }
        });
    }
    
    // ============================================
    // 3. TOGGLE DE CONTRASEÑA
    // ============================================
    document.querySelectorAll('.password-toggle').forEach(toggle => {
        toggle.addEventListener('click', function() {
            const input = this.parentElement.querySelector('input');
            if (input) {
                const type = input.type === 'password' ? 'text' : 'password';
                input.type = type;
                this.classList.toggle('fa-eye');
                this.classList.toggle('fa-eye-slash');
            }
        });
    });
    
    // ============================================
    // 4. MANEJO DE IMAGEN DE PERFIL
    // ============================================
    const fileInput = document.getElementById('imagen_personalizada');
    const previewDiv = document.getElementById('perfil-preview');
    const removeBtn = document.getElementById('removeImageBtn');
    const eliminarImagenInput = document.getElementById('eliminar_imagen');
    const imagenOriginal = document.querySelector('input[name="imagen"]');
    
    // Vista previa al seleccionar archivo
    if (fileInput) {
        fileInput.addEventListener('change', function(e) {
            const file = e.target.files[0];
            if (file && previewDiv) {
                const reader = new FileReader();
                reader.onload = function(event) {
                    previewDiv.innerHTML = `
                        <div class="image-preview-container">
                            <img src="${event.target.result}" alt="Vista previa" class="preview-image">
                            <div class="file-info">
                                <div class="file-name">${file.name}</div>
                                <div class="file-size">${(file.size / 1024).toFixed(2)} KB</div>
                                <button type="button" class="remove-image-btn" id="removeImageBtn">
                                    <i class="fas fa-trash-alt"></i> Eliminar imagen
                                </button>
                            </div>
                        </div>
                    `;
                    
                    // Re-asignar evento al nuevo botón
                    const newRemoveBtn = document.getElementById('removeImageBtn');
                    if (newRemoveBtn) {
                        newRemoveBtn.addEventListener('click', function() {
                            fileInput.value = '';
                            if (imagenOriginal) imagenOriginal.value = '';
                            if (eliminarImagenInput) eliminarImagenInput.value = 'true';
                            
                            previewDiv.innerHTML = `
                                <i class="fas fa-user-circle"></i>
                                <span class="file-text">Subir imagen</span>
                                <span class="file-help">PNG, JPG, GIF, WEBP (max. 5MB)</span>
                            `;
                        });
                    }
                };
                reader.readAsDataURL(file);
            }
        });
    }
    
    // Botón eliminar imagen existente
    if (removeBtn) {
        removeBtn.addEventListener('click', function() {
            if (fileInput) fileInput.value = '';
            if (imagenOriginal) imagenOriginal.value = '';
            if (eliminarImagenInput) eliminarImagenInput.value = 'true';
            
            if (previewDiv) {
                previewDiv.innerHTML = `
                    <i class="fas fa-user-circle"></i>
                    <span class="file-text">Subir imagen</span>
                    <span class="file-help">PNG, JPG, GIF, WEBP (max. 5MB)</span>
                `;
            }
        });
    }
    
    console.log('✓ Inicialización completada');
    console.log(`✓ Checkboxes de categorías encontrados: ${categoriasCheckboxes.length}`);
});