// previsualizar_imagen.js
document.addEventListener('DOMContentLoaded', function() {
    const imagenInput = document.querySelector('#id_imagen');
    const imagenPreviewContainer = document.createElement('div');
    imagenPreviewContainer.className = 'imagen-preview-container';
    imagenPreviewContainer.style.display = 'flex';
    imagenPreviewContainer.style.flexDirection = 'column';
    imagenPreviewContainer.style.alignItems = 'center';
    imagenPreviewContainer.style.justifyContent = 'center';
    imagenPreviewContainer.style.marginTop = '10px';
    
    // Insertar el contenedor de previsualización después del input de imagen
    if (imagenInput) {
        imagenInput.parentNode.appendChild(imagenPreviewContainer);
        
        // Crear elemento img para la previsualización
        const previewImg = document.createElement('img');
        previewImg.className = 'imagen-preview';
        previewImg.style.display = 'none';
        previewImg.style.maxWidth = '200px';
        previewImg.style.maxHeight = '200px';
        previewImg.style.borderRadius = '8px';
        previewImg.style.border = '2px solid #ddd';
        previewImg.style.margin = '0 auto';
        
        imagenPreviewContainer.appendChild(previewImg);
        
        // Escuchar cambios en el input de archivo
        imagenInput.addEventListener('change', function(e) {
            const file = e.target.files[0];
            
            if (file) {
                // Verificar que sea una imagen
                if (!file.type.match('image.*')) {
                    alert('Por favor, selecciona un archivo de imagen válido.');
                    imagenInput.value = '';
                    previewImg.style.display = 'none';
                    return;
                }
                
                // Verificar tamaño del archivo (max 5MB)
                if (file.size > 5 * 1024 * 1024) {
                    alert('La imagen es demasiado grande. El tamaño máximo permitido es 5MB.');
                    imagenInput.value = '';
                    previewImg.style.display = 'none';
                    return;
                }
                
                // Crear objeto FileReader para leer la imagen
                const reader = new FileReader();
                
                reader.onload = function(e) {
                    previewImg.src = e.target.result;
                    previewImg.style.display = 'block';
                    
                    // Agregar botón para eliminar la previsualización
                    if (!document.querySelector('.btn-eliminar-imagen')) {
                        const btnEliminar = document.createElement('button');
                        btnEliminar.type = 'button';
                        btnEliminar.className = 'btn-eliminar-imagen';
                        btnEliminar.innerHTML = '✕ Eliminar imagen';
                        btnEliminar.style.marginTop = '10px';
                        btnEliminar.style.padding = '5px 10px';
                        btnEliminar.style.backgroundColor = '#ff4444';
                        btnEliminar.style.color = 'white';
                        btnEliminar.style.border = 'none';
                        btnEliminar.style.borderRadius = '4px';
                        btnEliminar.style.cursor = 'pointer';
                        
                        btnEliminar.addEventListener('click', function() {
                            imagenInput.value = '';
                            previewImg.style.display = 'none';
                            btnEliminar.remove();
                        });
                        
                        imagenPreviewContainer.appendChild(btnEliminar);
                    }
                };
                
                reader.readAsDataURL(file);
            } else {
                previewImg.style.display = 'none';
                const btnEliminar = document.querySelector('.btn-eliminar-imagen');
                if (btnEliminar) {
                    btnEliminar.remove();
                }
            }
        });
        
        // Limpiar previsualización si el formulario se reinicia
        const form = document.querySelector('#formularioPrincipal');
        if (form) {
            form.addEventListener('reset', function() {
                previewImg.style.display = 'none';
                const btnEliminar = document.querySelector('.btn-eliminar-imagen');
                if (btnEliminar) {
                    btnEliminar.remove();
                }
            });
        }
    }
});