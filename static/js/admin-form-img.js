document.addEventListener('DOMContentLoaded', function() {
    // ========================================
    // MANEJO DE IMAGEN PERSONALIZADA
    // ========================================
    
    const imagenPersonalizada = document.getElementById('imagen_personalizada');
    const imagenDjango = document.querySelector('input[type="file"][name="imagen"]');
    const previewContainer = document.getElementById('perfil-preview');
    const eliminarImagenInput = document.getElementById('eliminar_imagen');
    const removeImageBtn = document.getElementById('removeImageBtn');
    
    // Función para formatear tamaño de archivo
    function formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }
    
    // Función para mostrar previsualización
    function showPreview(file) {
        if (!file) return;
        
        // Verificar que sea una imagen
        if (!file.type.match('image.*')) {
            alert('Por favor, selecciona una imagen (PNG, JPG, JPEG, GIF, WEBP)');
            imagenPersonalizada.value = '';
            return;
        }
        
        // Verificar tamaño máximo (5MB)
        const maxSize = 5 * 1024 * 1024;
        if (file.size > maxSize) {
            alert(`El archivo es demasiado grande. Tamaño máximo: 5MB`);
            imagenPersonalizada.value = '';
            return;
        }
        
        const reader = new FileReader();
        reader.onload = function(e) {
            previewContainer.innerHTML = `
                <div class="image-preview-container">
                    <img src="${e.target.result}" alt="Vista previa" class="preview-image">
                    <div class="file-info">
                        <div class="file-name">${file.name}</div>
                        <div class="file-size">${formatFileSize(file.size)}</div>
                        <button type="button" class="remove-image-btn" id="newRemoveImageBtn">
                            <i class="fas fa-trash-alt"></i> Eliminar
                        </button>
                    </div>
                </div>
            `;
            
            // Agregar evento al nuevo botón eliminar
            const newRemoveBtn = document.getElementById('newRemoveImageBtn');
            if (newRemoveBtn) {
                newRemoveBtn.addEventListener('click', function() {
                    resetImageInputs();
                });
            }
        };
        reader.readAsDataURL(file);
    }
    
    // Función para resetear los inputs de imagen
    function resetImageInputs() {
        // Limpiar el input personalizado
        imagenPersonalizada.value = '';
        
        // Limpiar el input de Django
        if (imagenDjango) {
            imagenDjango.value = '';
        }
        
        // Marcar que se debe eliminar la imagen actual
        if (eliminarImagenInput) {
            eliminarImagenInput.value = 'true';
        }
        
        // Restaurar la previsualización a su estado original
        const tieneImagenActual = previewContainer.querySelector('img[src*="/media/"]');
        if (tieneImagenActual) {
            // Si había una imagen actual, mostrar mensaje de que se eliminará
            previewContainer.innerHTML = `
                <div class="image-preview-container">
                    <div class="file-info" style="text-align: center;">
                        <i class="fas fa-trash-alt" style="font-size: 32px; color: #dc3545; margin-bottom: 8px;"></i>
                        <div class="file-name" style="color: #dc3545;">Imagen marcada para eliminar</div>
                        <div class="file-size">La imagen se eliminará al guardar</div>
                        <button type="button" class="remove-image-btn" id="undoRemoveBtn" style="background: #28a745; color: white;">
                            <i class="fas fa-undo-alt"></i> Deshacer
                        </button>
                    </div>
                </div>
            `;
            
            const undoBtn = document.getElementById('undoRemoveBtn');
            if (undoBtn) {
                undoBtn.addEventListener('click', function() {
                    eliminarImagenInput.value = '';
                    // Recargar la imagen original
                    location.reload();
                });
            }
        } else {
            // Si no había imagen, mostrar estado vacío
            previewContainer.innerHTML = `
                <i class="fas fa-user-circle"></i>
                <span class="file-text">Subir imagen</span>
                <span class="file-help">PNG, JPG, GIF, WEBP (max. 5MB)</span>
            `;
        }
    }
    
    // Evento cuando se selecciona una nueva imagen
    if (imagenPersonalizada) {
        imagenPersonalizada.addEventListener('change', function(e) {
            const file = e.target.files[0];
            if (file) {
                // Copiar el archivo al input de Django
                if (imagenDjango) {
                    const dataTransfer = new DataTransfer();
                    dataTransfer.items.add(file);
                    imagenDjango.files = dataTransfer.files;
                }
                
                // Limpiar el flag de eliminar imagen
                if (eliminarImagenInput) {
                    eliminarImagenInput.value = '';
                }
                
                // Mostrar previsualización
                showPreview(file);
            }
        });
    }
    
    // Evento para el botón eliminar existente (si hay imagen actual)
    if (removeImageBtn) {
        removeImageBtn.addEventListener('click', function() {
            resetImageInputs();
        });
    }
    
    // ========================================
    // VALIDACIÓN ANTES DE ENVIAR
    // ========================================
    
    const form = document.getElementById('usuarioForm');
    const submitBtn = document.getElementById('submitBtn');
    
    if (form) {
        form.addEventListener('submit', function(e) {
            // Si hay una imagen seleccionada en el input personalizado pero no en Django
            if (imagenPersonalizada && imagenPersonalizada.files.length > 0 && imagenDjango && imagenDjango.files.length === 0) {
                const file = imagenPersonalizada.files[0];
                const dataTransfer = new DataTransfer();
                dataTransfer.items.add(file);
                imagenDjango.files = dataTransfer.files;
            }
        });
    }
    
    // ========================================
    // LÓGICA PARA EL CHECKBOX DE "TODAS LAS CATEGORÍAS"
    // ========================================
    
    const todasCategoriasCheckbox = document.getElementById('{{ perm_form.todas_categorias.id_for_label|default:"todas-categorias" }}');
    const categoriasEspecificas = document.querySelectorAll('.specific-category');
    
    if (todasCategoriasCheckbox) {
        function toggleCategoriasEspecificas() {
            const isChecked = todasCategoriasCheckbox.checked;
            categoriasEspecificas.forEach(checkbox => {
                checkbox.disabled = isChecked;
                const parent = checkbox.closest('.checkbox-label');
                if (parent) {
                    if (isChecked) {
                        parent.classList.add('disabled');
                    } else {
                        parent.classList.remove('disabled');
                    }
                }
            });
        }
        
        todasCategoriasCheckbox.addEventListener('change', toggleCategoriasEspecificas);
        toggleCategoriasEspecificas();
    }
});