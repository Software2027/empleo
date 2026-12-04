import base64
import os
from datetime import datetime
from django.utils.text import slugify

def normalizar_nombre_archivo(instance, filename, subcarpeta):
    """
    Función unificada para normalizar nombres de archivos
    Siempre devuelve ruta completa: 'subcarpeta/nombre_archivo.ext'
    """
    import os
    from datetime import datetime
    from django.utils.text import slugify
    
    # 🔹 REMOVIDO: No mantener imagen anterior automáticamente
    # Se eliminó el bloque que verificaba instance.pk y retornaba la ruta antigua
    
    base, ext = os.path.splitext(filename)
    ext = ext.lower()
    
    # Si el objeto todavía no tiene ID, usar timestamp temporal
    if not getattr(instance, 'id', None):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        id_part = timestamp
    else:
        id_part = instance.id
    
    # Generar nombre específico
    if hasattr(instance, 'nombre') and hasattr(instance, 'apellido'):
        nombre_normalizado = f"{slugify(instance.nombre)}_{slugify(instance.apellido)}_{id_part}"
    elif hasattr(instance, 'nombre'):
        nombre_normalizado = f"{slugify(instance.nombre)}_{id_part}"
    elif hasattr(instance, 'empresa'):
        nombre_normalizado = f"{slugify(instance.empresa)}_{id_part}"
    else:
        nombre_normalizado = f"archivo_{id_part}"
    
    # Limpiar nombre
    nombre_normalizado = slugify(nombre_normalizado.replace('__', '_').replace('_.', '.'))
    
    filename_normalizado = f"{nombre_normalizado}{ext}"
    
    # 🔹 SIEMPRE retornar con subcarpeta
    return os.path.join(subcarpeta, filename_normalizado)

def ruta_imagen_perfil(instance, filename):
    """
    Ruta para imágenes de perfil - siempre devuelve ruta completa con subcarpeta 'imagenes/'
    """
    import os
    from django.utils.text import slugify
    from datetime import datetime
    
    # 🔹 CAMBIO CRÍTICO: NO mantener imagen anterior cuando se sube una nueva
    # Removemos este bloque que causaba el problema:
    # if instance and instance.pk and hasattr(instance, 'imagen') and instance.imagen:
    #     return instance.imagen.name
    
    # Extraer extensión
    base, ext = os.path.splitext(filename)
    ext = ext.lower()
    
    # Generar nombre único
    if instance.pk:
        id_part = str(instance.pk)
    else:
        id_part = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Nombre basado en datos personales
    if hasattr(instance, 'nombre') and hasattr(instance, 'apellido'):
        # Limpiar nombres
        nombre_limpio = slugify(instance.nombre) if instance.nombre else ''
        apellido_limpio = slugify(instance.apellido) if instance.apellido else ''
        
        if nombre_limpio and apellido_limpio:
            nombre_base = f"{nombre_limpio}_{apellido_limpio}_{id_part}"
        elif nombre_limpio:
            nombre_base = f"{nombre_limpio}_{id_part}"
        else:
            nombre_base = f"perfil_{id_part}"
    else:
        nombre_base = f"perfil_{id_part}"
    
    # Limpiar nombre final
    nombre_final = f"{slugify(nombre_base)}{ext}"
    
    # 🔹 SIEMPRE devolver con subcarpeta 'imagenes/'
    return os.path.join('imagenes', nombre_final)

def ruta_archivo_curriculum(instance, filename):
    """Para archivos de curriculum subidos por usuarios - mantener nombre original normalizado"""
    base, ext = os.path.splitext(filename)
    ext = ext.lower()
    nombre_normalizado = slugify(base)  # Solo normalizar el nombre original
    filename_normalizado = f"{nombre_normalizado}{ext}"
    return os.path.join('archivos', filename_normalizado)

def ruta_pdf_curriculum(instance, filename):
    """Para PDFs generados automáticamente - con formato específico"""
    return normalizar_nombre_archivo(instance, filename, 'curriculums')

def ruta_logo_empresa(instance, filename):
    """Ruta para logos de empresas"""
    return normalizar_nombre_archivo(instance, filename, 'logos_empresas')

def ruta_portada_oferta(instance, filename):
    """Ruta para portadas de ofertas"""
    return normalizar_nombre_archivo(instance, filename, 'portadas_ofertas')

# Función legacy para compatibilidad
def normalizar_nombre_curriculum(instance, filename):
    return ruta_pdf_curriculum(instance, filename)

def convertir_imagen_a_base64(ruta_imagen):
    """
    Convierte una imagen a base64 para usar en plantillas HTML de xhtml2pdf
    """
    if not ruta_imagen or not os.path.exists(ruta_imagen):
        return None
    
    try:
        with open(ruta_imagen, "rb") as image_file:
            imagen_base64 = base64.b64encode(image_file.read()).decode('utf-8')
        return imagen_base64
    except Exception as e:
        print(f"Error convirtiendo imagen a base64: {e}")
        return None
 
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