document.addEventListener('DOMContentLoaded', function() {
    // Vista previa para el logo de empresa
    const logoInput = document.querySelector('input[name="logo_empresa"]');
    const logoPreview = document.getElementById('logo-preview');
    
    if (logoInput && logoPreview) {
        logoInput.addEventListener('change', function(e) {
            previewImage(this, logoPreview);
        });
        
        // Si ya hay una imagen cargada (en modo edición), mostrarla
        if (logoInput.files && logoInput.files[0]) {
            previewImage(logoInput, logoPreview);
        }
    }
    
    // Vista previa para la imagen de portada
    const portadaInput = document.querySelector('input[name="imagen_portada"]');
    const portadaPreview = document.getElementById('portada-preview');
    
    if (portadaInput && portadaPreview) {
        portadaInput.addEventListener('change', function(e) {
            previewImage(this, portadaPreview);
        });
        
        // Si ya hay una imagen cargada (en modo edición), mostrarla
        if (portadaInput.files && portadaInput.files[0]) {
            previewImage(portadaInput, portadaPreview);
        }
    }
    
    // Función para mostrar vista previa de la imagen
    function previewImage(input, previewContainer) {
        const file = input.files[0];
        
        if (file) {
            // Verificar que sea una imagen
            if (!file.type.match('image.*')) {
                alert('Por favor, selecciona una imagen (PNG, JPG, JPEG)');
                input.value = '';
                resetPreview(previewContainer);
                return;
            }
            
            // Verificar tamaño máximo (2MB para logo, 5MB para portada)
            const maxSize = previewContainer.id === 'logo-preview' ? 2 * 1024 * 1024 : 5 * 1024 * 1024;
            if (file.size > maxSize) {
                alert(`El archivo es demasiado grande. Tamaño máximo: ${maxSize / (1024 * 1024)}MB`);
                input.value = '';
                resetPreview(previewContainer);
                return;
            }
            
            const reader = new FileReader();
            
            reader.onload = function(e) {
                // Crear elemento de imagen
                const img = document.createElement('img');
                img.src = e.target.result;
                img.classList.add('preview-image');
                
                // Limpiar el contenedor de preview
                previewContainer.innerHTML = '';
                
                // Crear contenedor para la imagen
                const imageContainer = document.createElement('div');
                imageContainer.classList.add('image-preview-container');
                
                // Agregar la imagen
                imageContainer.appendChild(img);
                
                // Agregar información del archivo
                const fileInfo = document.createElement('div');
                fileInfo.classList.add('file-info');
                
                const fileName = document.createElement('div');
                fileName.classList.add('file-name');
                fileName.textContent = file.name;
                
                const fileSize = document.createElement('div');
                fileSize.classList.add('file-size');
                fileSize.textContent = formatFileSize(file.size);
                
                fileInfo.appendChild(fileName);
                fileInfo.appendChild(fileSize);
                imageContainer.appendChild(fileInfo);
                
                // Agregar todo al preview container
                previewContainer.appendChild(imageContainer);
                previewContainer.classList.add('has-preview');
            };
            
            reader.readAsDataURL(file);
        } else {
            resetPreview(previewContainer);
        }
    }
    
    // Función para restablecer la vista previa
    function resetPreview(previewContainer) {
        previewContainer.innerHTML = '';
        previewContainer.classList.remove('has-preview');
        
        const defaultContent = document.createElement('div');
        const isLogo = previewContainer.id === 'logo-preview';
        
        defaultContent.innerHTML = `
            <i class="${isLogo ? 'fas fa-upload' : 'fas fa-image'}"></i>
            <span class="file-text">Subir ${isLogo ? 'logo' : 'portada'}</span>
            <span class="file-help">PNG, JPG (max. ${isLogo ? '2' : '5'}MB)</span>
        `;
        
        previewContainer.appendChild(defaultContent);
    }
    
    // Función para formatear tamaño de archivo
    function formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }
    
    // Contador de caracteres para textareas
    const descripcionTextarea = document.querySelector('textarea[name="descripcion"]');
    const charCountElement = document.querySelector('.char-count');
    
    if (descripcionTextarea && charCountElement) {
        function updateCharCount() {
            const count = descripcionTextarea.value.length;
            charCountElement.textContent = `Caracteres: ${count}/5000`;
            
            if (count > 5000) {
                charCountElement.style.color = '#dc3545';
            } else if (count > 4000) {
                charCountElement.style.color = '#ffc107';
            } else {
                charCountElement.style.color = '#999999';
            }
        }
        
        descripcionTextarea.addEventListener('input', updateCharCount);
        updateCharCount(); // Inicializar contador
    }
});