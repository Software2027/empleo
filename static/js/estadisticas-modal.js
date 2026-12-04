function mostrarPopup(periodo) {
    const tituloCategoria = "{{ estadisticas_titulo }}";  

    document.getElementById("popup-title").textContent = "Detalle del período";
    document.getElementById("popup-desc").textContent =
        `Mostrando estadísticas de ${periodo} para: ${tituloCategoria}`;

    document.getElementById("popupEstadisticas").style.display = "flex";
}

function cerrarPopup() {
    document.getElementById("popupEstadisticas").style.display = "none";
}