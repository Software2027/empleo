function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

const csrftoken = getCookie('csrftoken');

document.addEventListener('DOMContentLoaded', function() {
    // ==================== MODAL DE ELIMINACIÓN ====================
    const modal = document.getElementById('deleteModal');
    const confirmBtn = document.getElementById('confirmDelete');
    const cancelBtn = document.getElementById('cancelDelete');
    let ofertaIdToDelete = null;
    let deleteUrlToUse = null;

    // Cerrar alertas automáticamente
    setTimeout(function() {
        const alerts = document.querySelectorAll('.alert');
        alerts.forEach(function(alert) {
            alert.style.opacity = '0';
            alert.style.transition = 'opacity 0.5s';
            setTimeout(function() {
                alert.remove();
            }, 500);
        });
    }, 5000);
    
    // Cerrar alertas al hacer clic en la X
    document.querySelectorAll('.btn-close').forEach(function(btn) {
        btn.addEventListener('click', function() {
            this.parentElement.remove();
        });
    });
    
    // Manejador de eliminación
    document.querySelectorAll('.btn-delete').forEach(function(btn) {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            ofertaIdToDelete = this.dataset.ofertaId;
            deleteUrlToUse = this.dataset.url;  // ← URL generada por Django
            const ofertaTitulo = this.dataset.ofertaTitulo;
            const ofertaEmpresa = this.dataset.ofertaEmpresa;
            
            document.getElementById('modalOfertaTitulo').textContent = ofertaTitulo;
            document.getElementById('modalOfertaEmpresa').textContent = ofertaEmpresa;
            modal.classList.add('active');
        });
    });
    
    // Cerrar modal
    cancelBtn.addEventListener('click', function() {
        modal.classList.remove('active');
        ofertaIdToDelete = null;
        deleteUrlToUse = null;
    });
    
    modal.addEventListener('click', function(e) {
        if (e.target === modal) {
            modal.classList.remove('active');
            ofertaIdToDelete = null;
            deleteUrlToUse = null;
        }
    });
    
    // Confirmar eliminación
    confirmBtn.addEventListener('click', function() {
        if (!ofertaIdToDelete || !deleteUrlToUse) return;
        
        confirmBtn.disabled = true;
        confirmBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Eliminando...';
        
        console.log('Eliminando oferta ID:', ofertaIdToDelete);
        console.log('URL:', deleteUrlToUse);
        
        fetch(deleteUrlToUse, {
            method: 'POST',
            headers: {
                'X-CSRFToken': csrftoken,
                'Content-Type': 'application/json',
                'X-Requested-With': 'XMLHttpRequest',
            },
            credentials: 'same-origin'
        })
        .then(response => response.json())
        .then(data => {
            modal.classList.remove('active');
            
            if (data.success) {
                showToast(data.message, 'success');
                const row = document.querySelector(`tr[data-oferta-id="${ofertaIdToDelete}"]`);
                if (row) row.remove();
            } else {
                showToast(data.message, 'error');
            }
            
            confirmBtn.disabled = false;
            confirmBtn.innerHTML = '<i class="fas fa-trash me-2"></i>Eliminar Oferta';
            ofertaIdToDelete = null;
            deleteUrlToUse = null;
        })
        .catch(error => {
            console.error('Error:', error);
            modal.classList.remove('active');
            showToast('❌ Error al eliminar la oferta', 'error');
            confirmBtn.disabled = false;
            confirmBtn.innerHTML = '<i class="fas fa-trash me-2"></i>Eliminar Oferta';
            ofertaIdToDelete = null;
            deleteUrlToUse = null;
        });
    });
    
    // ==================== APROBAR / RECHAZAR OFERTA ====================
    document.querySelectorAll('.btn-approve, .btn-reject').forEach(function(btn) {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            
            const url = this.dataset.url;
            const accion = this.dataset.accion;
            const accionDisplay = accion === 'aprobar' ? 'aprobar' : 'rechazar';
            
            if (confirm(`¿Estás seguro de ${accionDisplay} esta oferta?`)) {
                const originalHtml = btn.innerHTML;
                btn.disabled = true;
                btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
                
                fetch(url, {
                    method: 'POST',
                    headers: {
                        'X-CSRFToken': csrftoken,
                        'Content-Type': 'application/x-www-form-urlencoded',
                        'X-Requested-With': 'XMLHttpRequest',
                    },
                    body: `accion=${accion}`,
                    credentials: 'same-origin'
                })
                .then(response => {
                    if (response.redirected) {
                        window.location.href = response.url;
                        return;
                    }
                    window.location.reload();
                })
                .catch(error => {
                    console.error('Error:', error);
                    showToast(`❌ Error al ${accionDisplay} la oferta`, 'error');
                    btn.disabled = false;
                    btn.innerHTML = originalHtml;
                });
            }
        });
    });
    
    // ==================== TOAST MESSAGES ====================
    function showToast(message, type) {
        const toast = document.createElement('div');
        toast.className = `toast-message ${type}`;
        toast.innerHTML = `
            <div class="toast-icon">
                <i class="fas fa-${type === 'success' ? 'check' : 'times'}"></i>
            </div>
            <div class="toast-content">
                <p>${message}</p>
            </div>
        `;
        
        document.body.appendChild(toast);
        
        setTimeout(() => {
            toast.style.opacity = '0';
            toast.style.transform = 'translateX(100px)';
            setTimeout(() => toast.remove(), 400);
        }, 4000);
    }
    
    // ==================== CONFIRMACIÓN PARA CAMBIO DE ESTADO ====================
    document.querySelectorAll('.btn-activate, .btn-deactivate').forEach(function(btn) {
        btn.addEventListener('click', function(e) {
            const action = this.classList.contains('btn-activate') ? 'activar' : 'desactivar';
            if (!confirm(`¿Estás seguro de que deseas ${action} esta oferta?`)) {
                e.preventDefault();
            }
        });
    });
});