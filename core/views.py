from django.shortcuts import render
from formulario.models import OfertaLaboral
from datetime import date

def index(request):
    """
    Vista principal del portal
    """
    hoy = date.today()
    
    # Ofertas para la card destacada (solo 3)
    ofertas_destacadas = OfertaLaboral.objects.filter(
        estado='activa',
        fecha_limite__gte=hoy
    ).order_by('-fecha_publicacion')[:3]
    
    # Ofertas para la sección específica (todas, o más)
    ofertas_recientes = OfertaLaboral.objects.filter(
        estado='activa',
        fecha_limite__gte=hoy
    ).order_by('-fecha_publicacion')[:6]  # Mostramos 6 en la sección específica
    
    # Totales
    total_ofertas = OfertaLaboral.objects.filter(
        estado='activa',
        fecha_limite__gte=hoy
    ).count()
    
    # Contar ofertas por categoría para mostrar badges
    categorias_conteo = {}
    for oferta in OfertaLaboral.objects.filter(estado='activa', fecha_limite__gte=hoy):
        cat = oferta.categoria
        categorias_conteo[cat] = categorias_conteo.get(cat, 0) + 1
    
    context = {
        'ofertas_destacadas': ofertas_destacadas,
        'ofertas_recientes': ofertas_recientes,
        'total_ofertas': total_ofertas,
        'categorias_conteo': categorias_conteo,
    }
    return render(request, 'index.html', context)