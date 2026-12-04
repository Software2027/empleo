document.addEventListener('DOMContentLoaded', function() {
    // Hover en tarjetas
    document.querySelectorAll('.offer-card-modern').forEach(card => {
        card.addEventListener('mouseenter', () => card.style.transform = 'translateY(-8px)');
        card.addEventListener('mouseleave', () => card.style.transform = 'translateY(0)');
    });

    // Animación de filtros
    document.querySelectorAll('.filter-chip').forEach(chip => {
        chip.addEventListener('click', function() {
            if (!this.classList.contains('filter-active')) {
                this.style.transform = 'scale(0.98)';
                setTimeout(() => this.style.transform = '', 150);
            }
        });
    });

    // Cerrar modal al hacer clic en el overlay
    document.getElementById('modalPostulacion').addEventListener('click', function(e) {
        if (e.target === this) cerrarModal();
    });

    // Cerrar con Escape
    document.addEventListener('keydown', e => { if (e.key === 'Escape') cerrarModal(); });
});

function abrirModal(btn) {
    document.getElementById('modalTitulo').textContent = btn.dataset.titulo;
    document.getElementById('modalEmpresa').textContent = btn.dataset.empresa;
    document.getElementById('modalMeta').textContent =
        btn.dataset.categoria + ' · ' + btn.dataset.contrato + ' · ' + btn.dataset.modalidad;
    document.getElementById('formPostulacion').action = btn.dataset.url;
    document.getElementById('modalMensaje').value = '';
    document.getElementById('contadorChars').textContent = '0';

    const modal = document.getElementById('modalPostulacion');
    modal.style.display = 'flex';
    document.body.style.overflow = 'hidden';
    setTimeout(() => document.getElementById('modalMensaje').focus(), 100);
}

function cerrarModal() {
    document.getElementById('modalPostulacion').style.display = 'none';
    document.body.style.overflow = '';
}