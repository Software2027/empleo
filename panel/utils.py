import os

from django.utils import timezone
from datetime import timedelta, datetime
from formulario.models import Curriculum, DatosPreferencia
import logging

logger = logging.getLogger(__name__)

def obtener_estadisticas_cvs():
    """
    Función para obtener estadísticas de CVs del sistema
    Retorna un diccionario con todas las estadísticas
    """
    # Obtener la fecha actual
    ahora = timezone.now() if hasattr(timezone, 'now') else datetime.now()
    hoy = ahora.date()
    
    # Crear objetos datetime completos para las comparaciones
    fecha_24hs_completa = ahora - timedelta(days=1)
    fecha_semana_completa = ahora - timedelta(days=7)
    fecha_mes_completa = ahora - timedelta(days=30)
    
    # SOLUCIÓN: Usar objetos datetime completos
    cv_24hs = Curriculum.objects.filter(
        fecha_creacion__gte=fecha_24hs_completa
    ).count()
    
    cv_semana = Curriculum.objects.filter(
        fecha_creacion__gte=fecha_semana_completa
    ).count()
    
    cv_mes = Curriculum.objects.filter(
        fecha_creacion__gte=fecha_mes_completa
    ).count()
    
    total_cvs = Curriculum.objects.count()
    
    # Estadísticas por categoría
    categorias_stats = []
    for codigo, nombre in DatosPreferencia.OPCIONES_PREFERENCIA:
        count = Curriculum.objects.filter(
            datos_preferencia__preferencia=codigo
        ).count()
        categorias_stats.append({
            'nombre': nombre,
            'cantidad': count,
            'codigo': codigo
        })
    
    # Ordenar por cantidad descendente
    categorias_stats = sorted(categorias_stats, key=lambda x: x['cantidad'], reverse=True)
    
    return {
        'cv_24hs': cv_24hs,
        'cv_semana': cv_semana,
        'cv_mes': cv_mes,
        'total_cvs': total_cvs,
        'categorias_stats': categorias_stats[:5],  # Top 5 categorías
    }

def obtener_estadisticas_categoria(categoria):
    """
    Función para obtener estadísticas de una categoría específica
    """
    ahora = timezone.now() if hasattr(timezone, 'now') else datetime.now()
    fecha_mes_completa = ahora - timedelta(days=30)
    
    preferencias = DatosPreferencia.objects.filter(preferencia=categoria)
    cvs_categoria = Curriculum.objects.filter(datos_preferencia__in=preferencias)
    
    total_categoria = cvs_categoria.count()
    cv_mes_categoria = cvs_categoria.filter(
        fecha_creacion__gte=fecha_mes_completa
    ).count()
    
    return {
        'total_categoria': total_categoria,
        'cv_mes_categoria': cv_mes_categoria,
    }
    
def formatear_fecha_para_mysql(fecha):
    """
    Asegura que las fechas tengan el formato correcto para MySQL.
    """
    if not fecha:
        return None
    
    if isinstance(fecha, str):
        try:
            # Intentar parsear la fecha
            from datetime import datetime
            fecha_obj = datetime.strptime(fecha, '%Y-%m-%d')
            return fecha_obj.date()
        except ValueError:
            try:
                fecha_obj = datetime.strptime(fecha, '%d/%m/%Y')
                return fecha_obj.date()
            except ValueError:
                return None
    return fecha

def obtener_clase_categoria(slug):
    """
    Retorna la clase CSS para cada categoría
    """
    clases = {
        'administracion': 'div1',
        'mantenimiento_y_reparacion_tecnica': 'div2',
        'construccion_y_obras': 'div3',
        'contabilidad_finanzas': 'div4',
        'informatica_telecomunicaciones': 'div5',
        'operario_empleado': 'div6',
        'atencion_al_cliente': 'div7',
        'diseno_artes_graficas': 'div8',
        'hosteleria_turismo': 'div9',
        'salud': 'div10',
    }
    return clases.get(slug, 'div1')

def obtener_imagen_categoria(slug):
    """
    Retorna la ruta de la imagen para cada categoría
    """
    imagenes = {
        'administracion': 'IMG/admin.jpg',
        'mantenimiento_y_reparacion_tecnica': 'IMG/mantenimiento.jpg',
        'construccion_y_obras': 'IMG/obras.webp',
        'contabilidad_finanzas': 'IMG/contabilidad_negocio.jpg',
        'informatica_telecomunicaciones': 'IMG/compu.jpg',
        'operario_empleado': 'IMG/operario.webp',
        'atencion_al_cliente': 'IMG/atencion-al-cliente.png',
        'diseno_artes_graficas': 'IMG/arte.jpg',
        'hosteleria_turismo': 'IMG/turismo.jpg',
        'salud': 'IMG/salud.jpg',
    }
    return imagenes.get(slug, 'IMG/default.jpg')

def obtener_todas_categorias():
    """
    Retorna la lista de todas las categorías disponibles con sus datos
    """
    from formulario.models import DatosPreferencia
    
    categorias = []
    for slug, nombre in DatosPreferencia.OPCIONES_PREFERENCIA:
        categorias.append({
            'slug': slug,
            'nombre': nombre,
            'clase': obtener_clase_categoria(slug),
            'imagen': obtener_imagen_categoria(slug)
        })
    return categorias

def eliminar_imagen_usuario(usuario, nueva_imagen=None):
    """
    Elimina la imagen anterior del usuario si existe.
    
    Args:
        usuario: Objeto Usuario que tiene la imagen
        nueva_imagen: Si se proporciona, solo elimina si es diferente a la nueva
    
    Returns:
        bool: True si se eliminó, False si no
    """
    if not usuario.imagen:
        return False
    
    try:
        # Obtener la ruta completa del archivo
        ruta_imagen_anterior = usuario.imagen.path
        
        # Verificar que el archivo existe
        if os.path.isfile(ruta_imagen_anterior):
            os.remove(ruta_imagen_anterior)
            logger.info(f"Imagen de perfil eliminada: {ruta_imagen_anterior}")
            return True
        else:
            logger.warning(f"Archivo no encontrado: {ruta_imagen_anterior}")
            
    except Exception as e:
        logger.error(f"Error al eliminar imagen de usuario {usuario.id}: {str(e)}")
    
    return False


def eliminar_imagen_por_ruta(ruta_imagen):
    """
    Elimina una imagen por su ruta física
    
    Args:
        ruta_imagen: Ruta completa del archivo a eliminar
    
    Returns:
        bool: True si se eliminó, False si no
    """
    if not ruta_imagen:
        return False
    
    try:
        if os.path.isfile(ruta_imagen):
            os.remove(ruta_imagen)
            logger.info(f"Imagen eliminada: {ruta_imagen}")
            return True
    except Exception as e:
        logger.error(f"Error al eliminar imagen {ruta_imagen}: {str(e)}")
    
    return False


def validar_imagen_subida(imagen, max_size_mb=5):
    """
    Valida que la imagen subida sea válida
    
    Args:
        imagen: Archivo de imagen subido
        max_size_mb: Tamaño máximo en MB
    
    Returns:
        tuple: (es_valido, mensaje_error)
    """
    if not imagen:
        return True, None
    
    # Validar tamaño
    if imagen.size > max_size_mb * 1024 * 1024:
        return False, f'La imagen no puede superar los {max_size_mb}MB.'
    
    # Validar extensión
    extensiones_validas = ['jpg', 'jpeg', 'png', 'gif', 'webp']
    extension = imagen.name.split('.')[-1].lower()
    if extension not in extensiones_validas:
        return False, f'Formato no válido. Extensiones permitidas: {", ".join(extensiones_validas)}'
    
    return True, None