// static/js/loading-handler.js
document.addEventListener('DOMContentLoaded', function() {
    
    // Crear el loader si no existe
    if (!document.getElementById('simpleLoader')) {
        const loader = document.createElement('div');
        loader.id = 'simpleLoader';
        loader.innerHTML = `
            <div style="
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background: white;
                z-index: 9999;
                display: none;
                justify-content: center;
                align-items: center;
                flex-direction: column;
            ">
                <div style="
                    width: 50px;
                    height: 50px;
                    border: 4px solid #f3f3f3;
                    border-top: 4px solid #3498db;
                    border-radius: 50%;
                    animation: spin 1s linear infinite;
                "></div>
                <p style="margin-top: 15px; color: #333; font-size: 16px;">
                    Generando tu CV, por favor espera...
                </p>
            </div>
            <style>
                @keyframes spin {
                    0% { transform: rotate(0deg); }
                    100% { transform: rotate(360deg); }
                }
            </style>
        `;
        document.body.appendChild(loader);
    }
    
    // Configurar el formulario
    const form = document.getElementById('formularioPrincipal');
    if (form) {
        form.addEventListener('submit', function() {
            // Mostrar loader
            document.getElementById('simpleLoader').style.display = 'flex';
            document.body.style.overflow = 'hidden';
            
            // Deshabilitar botón para evitar doble clic
            const submitBtn = document.getElementById('finalizar');
            if (submitBtn) {
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Procesando...';
            }
        });
    }
});