// admin_usuarios.js - Versión simplificada
document.addEventListener('DOMContentLoaded', function() {
    
    // Confirmación para eliminar usuario
    window.confirmDelete = function(username) {
        return confirm(`⚠️ ¿Estás seguro de que quieres eliminar al usuario "${username}"?\n\nEsta acción no se puede deshacer.`);
    };
    
    // Confirmación opcional para toggle de estado
    const toggleForms = document.querySelectorAll('.toggle-status-form');
    toggleForms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const button = this.querySelector('button');
            const isActive = button.querySelector('.fa-check-circle') !== null;
            const action = isActive ? 'desactivar' : 'activar';
            if (!confirm(`¿Estás seguro de que quieres ${action} a este usuario?`)) {
                e.preventDefault();
            }
        });
    });
    
    // Auto-submit del formulario de búsqueda
    const searchInput = document.getElementById('searchInput');
    if (searchInput) {
        let timeout = null;
        searchInput.addEventListener('input', function() {
            clearTimeout(timeout);
            timeout = setTimeout(() => {
                document.getElementById('filterForm').submit();
            }, 500);
        });
    } 
    
    // Animación para estadísticas
    const statCards = document.querySelectorAll('.stat-card');
    statCards.forEach((card, index) => {
        card.style.animation = `fadeInUp 0.3s ease forwards ${index * 0.05}s`;
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
    });
});

// Estilos CSS
const toastStyles = document.createElement('style');
toastStyles.textContent = `
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
`;
document.head.appendChild(toastStyles);