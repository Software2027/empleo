document.addEventListener('DOMContentLoaded', function() {
    const inputImagen = document.querySelector('input[name="imagen"]');
    const imagenPreviewWrapper = document.querySelector('.imagen-preview-wrapper');
    const previewImagen = document.getElementById('previewImagen');
    const imagenNombre = document.getElementById('nombreImagenActual');
    const imagenAyuda = document.getElementById('ayudaImagen');
    const imagenInfoContainer = document.querySelector('.imagen-actual-info');
    
    if (!inputImagen) {
        console.log('ℹ️ No hay campo de imagen en este formulario');
        return;
    }
    
    // 📌 GUARDAR INFORMACIÓN ORIGINAL
    let infoOriginal = {
        src: previewImagen ? previewImagen.src : '',
        nombre: imagenNombre ? imagenNombre.textContent.trim() : '',
        existe: previewImagen && previewImagen.src && previewImagen.src !== window.location.href
    };
    
    console.log('📸 Información de imagen original:', infoOriginal);
    
    // 🔹 MOSTRAR CONTENEDOR SI HAY IMAGEN ACTUAL
    if (imagenInfoContainer && infoOriginal.existe) {
        imagenInfoContainer.style.display = 'block';
    }
    
    // 🔹 EVENTO: SELECCIÓN DE NUEVA IMAGEN
    inputImagen.addEventListener('change', function(e) {
        const file = e.target.files[0];
        
        if (file) {
            console.log('📤 Nueva imagen seleccionada:', file.name);
            
            // ✅ VALIDAR TIPO
            if (!file.type.startsWith('image/')) {
                alert('⚠️ Por favor selecciona un archivo de imagen válido');
                restaurarImagenOriginal();
                return;
            }
            
            // ✅ VALIDAR TAMAÑO (2MB)
            const MAX_SIZE = 2 * 1024 * 1024; // 2MB
            if (file.size > MAX_SIZE) {
                const sizeMB = (file.size / (1024 * 1024)).toFixed(1);
                alert(`⚠️ La imagen es demasiado grande (${sizeMB} MB). El tamaño máximo es 2 MB.`);
                restaurarImagenOriginal();
                return;
            }
            
            // ✅ MOSTRAR PREVISUALIZACIÓN
            const reader = new FileReader();
            
            reader.onload = function(event) {
                // Mostrar contenedor si estaba oculto
                if (imagenInfoContainer) {
                    imagenInfoContainer.style.display = 'block';
                }
                
                // Actualizar preview
                if (previewImagen) {
                    previewImagen.src = event.target.result;
                    previewImagen.style.display = 'block';
                }
                
                // Actualizar nombre (truncar si es muy largo)
                if (imagenNombre) {
                    const nombreMostrar = file.name.length > 35 
                        ? file.name.substring(0, 32) + '...' 
                        : file.name;
                    
                    imagenNombre.textContent = nombreMostrar;
                    imagenNombre.style.color = '#17a2b8';
                    imagenNombre.style.fontWeight = '600';
                }
                
                // Actualizar mensaje de ayuda
                if (imagenAyuda) {
                    const tieneAnterior = infoOriginal.existe;
                    imagenAyuda.innerHTML = tieneAnterior 
                        ? '🔄 <strong>Nueva imagen seleccionada</strong> - Reemplazará la anterior al guardar'
                        : '📤 <strong>Imagen seleccionada</strong> - Se guardará al enviar el formulario';
                    imagenAyuda.style.color = '#17a2b8';
                    imagenAyuda.style.fontWeight = '600';
                }
                
                console.log('✅ Previsualización actualizada');
            };
            
            reader.onerror = function() {
                console.error('❌ Error al leer el archivo');
                alert('Error al cargar la imagen. Por favor intenta con otra.');
                restaurarImagenOriginal();
            };
            
            reader.readAsDataURL(file);
            
        } else {
            // 🔹 USUARIO CANCELÓ LA SELECCIÓN
            console.log('🔙 Selección cancelada, restaurando original');
            restaurarImagenOriginal();
        }
    });
    
    // 🔹 FUNCIÓN: RESTAURAR IMAGEN ORIGINAL
    function restaurarImagenOriginal() {
        // Limpiar input
        inputImagen.value = '';
        
        if (infoOriginal.existe) {
            // HAY IMAGEN ORIGINAL - RESTAURAR
            if (previewImagen) {
                previewImagen.src = infoOriginal.src;
                previewImagen.style.display = 'block';
            }
            
            if (imagenNombre) {
                imagenNombre.textContent = infoOriginal.nombre;
                imagenNombre.style.color = '';
                imagenNombre.style.fontWeight = '';
            }
            
            if (imagenAyuda) {
                imagenAyuda.innerHTML = '💡 <strong>Imagen actual</strong> - Si subes una nueva, se reemplazará automáticamente';
                imagenAyuda.style.color = '';
                imagenAyuda.style.fontWeight = '';
            }
            
            if (imagenInfoContainer) {
                imagenInfoContainer.style.display = 'block';
            }
        } else {
            // NO HAY IMAGEN ORIGINAL - OCULTAR
            if (previewImagen) {
                previewImagen.src = '';
                previewImagen.style.display = 'none';
            }
            
            if (imagenNombre) {
                imagenNombre.textContent = 'Ninguna imagen seleccionada';
                imagenNombre.style.color = '';
                imagenNombre.style.fontWeight = '';
            }
            
            if (imagenAyuda) {
                imagenAyuda.innerHTML = '💡 Selecciona una imagen (máx. 2MB, JPG/PNG/GIF)';
                imagenAyuda.style.color = '';
                imagenAyuda.style.fontWeight = '';
            }
            
            if (imagenInfoContainer) {
                imagenInfoContainer.style.display = 'none';
            }
        }
        
        console.log('✅ Imagen restaurada al estado original');
    }
    
    // 🔹 PREVENIR ENVÍO ACCIDENTAL DE FORMULARIO AL PRESIONAR ENTER EN INPUT FILE
    inputImagen.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            e.preventDefault();
            this.click();
        }
    });
    
    console.log('✅ Script de edición de imagen inicializado correctamente');
});