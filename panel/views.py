from datetime import date, timedelta
import json
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.urls import reverse
from .models import Usuario
from functools import wraps
from formulario.models import *
from django.db.models import Q, Count
from .utils import *
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib import messages 
from django.contrib.auth.hashers import check_password
from formulario.models import OfertaLaboral
from .forms_ofertas import *
from .forms_admin import *
from django.shortcuts import get_object_or_404 
from .decorators import *


# ==================== FUNCIONES AUXILIARES ====================
def obtener_ranking_categorias():
    """
    Obtiene las 3 categorías con más registros y las imágenes de sus usuarios
    """
    try:
        categorias_count = Curriculum.objects.values(
            'datos_preferencia__preferencia'
        ).annotate(
            total=Count('id')
        ).order_by('-total')[:3]

        ranking = []
        
        for i, cat_data in enumerate(categorias_count, 1):
            categoria_id = cat_data['datos_preferencia__preferencia']
            total_cvs = cat_data['total']
            
            preferencia_obj = DatosPreferencia.objects.filter(
                preferencia=categoria_id
            ).first()
            
            if preferencia_obj:
                categoria_nombre = preferencia_obj.get_preferencia_display()
                
                personas_con_imagen = DatosPersonales.objects.filter(
                    curriculum__datos_preferencia__preferencia=categoria_id
                ).exclude(
                    imagen=''
                ).distinct()[:4]
                
                imagenes_usuarios = []
                for persona in personas_con_imagen:
                    if persona.imagen:
                        try:
                            imagenes_usuarios.append(persona.imagen.url)
                        except:
                            continue
                
                ranking.append({
                    'puesto': i,
                    'categoria_nombre': categoria_nombre,
                    'categoria_slug': categoria_id,  # 🔹 AGREGAR ESTO
                    'total_ofertas': total_cvs,
                    'imagenes_usuarios': imagenes_usuarios
                })
        
        return ranking
        
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error en obtener_ranking_categorias: {str(e)}")
        return []


def obtener_estadisticas_cvs():
    """
    Obtiene estadísticas generales de CVs con periodos exclusivos
    """
    try:
        ahora = timezone.now()
        hace_24h = ahora - timedelta(hours=24)
        hace_7d = ahora - timedelta(days=7)
        hace_30d = ahora - timedelta(days=30)
        
        total_cvs = Curriculum.objects.count()
        
        cv_24hs = Curriculum.objects.filter(
            fecha_creacion__gte=hace_24h,
            fecha_creacion__lt=ahora
        ).count()
        
        cv_semana = Curriculum.objects.filter(
            fecha_creacion__gte=hace_7d,
            fecha_creacion__lt=hace_24h
        ).count()
        
        cv_mes = Curriculum.objects.filter(
            fecha_creacion__gte=hace_30d,
            fecha_creacion__lt=hace_7d
        ).count()
        
        return {
            'cv_24hs': cv_24hs,
            'cv_semana': cv_semana,
            'cv_mes': cv_mes,
            'cv_total': total_cvs, 
        }
        
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error en obtener_estadisticas_cvs: {str(e)}")
        
        return {
            'cv_24hs': 0,
            'cv_semana': 0,
            'cv_mes': 0,
            'cv_total': 0,
        }


def obtener_estadisticas_categoria(categoria):
    """
    Obtiene estadísticas específicas para una categoría
    """
    try:
        preferencias = DatosPreferencia.objects.filter(preferencia=categoria)
        
        if not preferencias.exists():
            return {
                'total': 0,
                'ultimas_24hs': 0,
                'ultima_semana': 0,
                'ultimo_mes': 0,
            }
        
        ahora = timezone.now()
        hace_24h = ahora - timedelta(hours=24)
        hace_7d = ahora - timedelta(days=7)
        hace_30d = ahora - timedelta(days=30)
        
        cvs_categoria = Curriculum.objects.filter(
            datos_preferencia__in=preferencias
        )
        
        total = cvs_categoria.count()
        
        ultimas_24hs = cvs_categoria.filter(
            fecha_creacion__gte=hace_24h,
            fecha_creacion__lt=ahora
        ).count()
        
        ultima_semana = cvs_categoria.filter(
            fecha_creacion__gte=hace_7d,
            fecha_creacion__lt=hace_24h
        ).count()
        
        ultimo_mes = cvs_categoria.filter(
            fecha_creacion__gte=hace_30d,
            fecha_creacion__lt=hace_7d
        ).count()
        
        return {
            'total': total,
            'ultimas_24hs': ultimas_24hs,
            'ultima_semana': ultima_semana,
            'ultimo_mes': ultimo_mes,
        }
        
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error en obtener_estadisticas_categoria: {str(e)}")
        
        return {
            'total': 0,
            'ultimas_24hs': 0,
            'ultima_semana': 0,
            'ultimo_mes': 0,
        }


def obtener_detalles_cvs_por_periodo(periodo, categoria_id=None):
    """
    Obtiene los CVs filtrados por periodo y opcionalmente por categoría
    """
    try:
        ahora = timezone.now()
        
        if periodo == '24hs':
            fecha_inicio = ahora - timedelta(hours=24)
            fecha_fin = ahora
        elif periodo == 'semana':
            fecha_inicio = ahora - timedelta(days=7)
            fecha_fin = ahora - timedelta(hours=24)
        elif periodo == 'mes':
            fecha_inicio = ahora - timedelta(days=30)
            fecha_fin = ahora - timedelta(days=7)
        else:
            return []
        
        cvs = Curriculum.objects.filter(
            fecha_creacion__gte=fecha_inicio,
            fecha_creacion__lt=fecha_fin
        ).select_related(
            'datos_personales', 'datos_preferencia'
        )
        
        if categoria_id:
            preferencias = DatosPreferencia.objects.filter(preferencia=categoria_id)
            cvs = cvs.filter(datos_preferencia__in=preferencias)
        
        detalles = []
        for cv in cvs[:50]:
            categoria_nombre = "No especificada"
            if cv.datos_preferencia:
                categoria_nombre = cv.datos_preferencia.get_preferencia_display()
            
            detalles.append({
                'nombre_completo': f"{cv.datos_personales.nombre} {cv.datos_personales.apellido}" if cv.datos_personales else "Sin nombre",
                'categoria': categoria_nombre,
                'fecha_creacion': cv.fecha_creacion.strftime("%d/%m/%Y %H:%M"),
                'edad': calcular_edad(cv.datos_personales.nacimiento) if cv.datos_personales and cv.datos_personales.nacimiento else "No especificada",
                'genero': cv.datos_personales.genero if cv.datos_personales else "No especificado",
            })
        
        return detalles
        
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error en obtener_detalles_cvs_por_periodo: {str(e)}")
        return []


def obtener_estadisticas_ofertas(usuario=None):
    """
    Obtiene estadísticas de ofertas laborales según el rol del usuario
    """
    try:
        ahora = timezone.now()
        hace_24h = ahora - timedelta(hours=24)
        hace_7d = ahora - timedelta(days=7)
        hace_30d = ahora - timedelta(days=30)
        
        # 🔹 FILTRAR OFERTAS SEGÚN EL ROL
        if usuario and usuario.role == 'empresario':
            # Empresario solo ve sus propias ofertas
            ofertas = OfertaLaboral.objects.filter(creado_por=usuario)
        else:
            # Admin ve todas las ofertas
            ofertas = OfertaLaboral.objects.all()
        
        total_ofertas = ofertas.count()
        
        ofertas_24hs = ofertas.filter(
            fecha_publicacion__gte=hace_24h,
            fecha_publicacion__lt=ahora
        ).count()
        
        ofertas_semana = ofertas.filter(
            fecha_publicacion__gte=hace_7d,
            fecha_publicacion__lt=hace_24h
        ).count()
        
        ofertas_mes = ofertas.filter(
            fecha_publicacion__gte=hace_30d,
            fecha_publicacion__lt=hace_7d
        ).count()
        
        ofertas_activas = ofertas.filter(estado='activa').count()
        
        return {
            'ofertas_24hs': ofertas_24hs,
            'ofertas_semana': ofertas_semana,
            'ofertas_mes': ofertas_mes,
            'ofertas_total': total_ofertas,
            'ofertas_activas': ofertas_activas,
        }
        
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error en obtener_estadisticas_ofertas: {str(e)}")
        
        return {
            'ofertas_24hs': 0,
            'ofertas_semana': 0,
            'ofertas_mes': 0,
            'ofertas_total': 0,
            'ofertas_activas': 0,
        }


def calcular_edad(fecha_nacimiento):
    """Calcula la edad a partir de la fecha de nacimiento"""
    if not fecha_nacimiento:
        return "No especificada"
    
    hoy = date.today()
    return hoy.year - fecha_nacimiento.year - ((hoy.month, hoy.day) < (fecha_nacimiento.month, fecha_nacimiento.day))


# ==================== VISTAS DE AUTENTICACIÓN ====================
def login(request):
    """Vista de login"""
    context = {'nav': True}
    
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')

        usuario = Usuario.objects.filter(email=email).first()

        if usuario and check_password(password, usuario.password):
            # 🔹 VERIFICAR SI EL USUARIO ESTÁ ACTIVO
            if not usuario.activo:
                messages.error(request, 'Tu cuenta ha sido desactivada. Contacta al administrador.')
                return render(request, 'login.html', context)
            
            request.session.flush()
            request.session.cycle_key()

            request.session['user_id'] = usuario.id
            request.session['user_role'] = usuario.role
            request.session['user_name'] = usuario.username
            
            # Actualizar último acceso
            usuario.ultimo_acceso = timezone.now()
            usuario.save(update_fields=['ultimo_acceso'])

            return redirect('portal')
        else:
            messages.error(request, 'Correo electrónico o contraseña incorrectos.')

    return render(request, 'login.html', context)



def logout_view(request):
    """Cierra la sesión y redirige al login"""
    messages.info(request, 'Has cerrado sesión correctamente.')
    request.session.flush()
    return redirect(reverse('login'))


# ==================== VISTAS GENERALES ====================
@login_required_custom
def detalles_estadisticas(request):
    """Vista para obtener detalles de CVs por periodo"""
    if request.method == 'GET':
        periodo = request.GET.get('periodo')
        categoria = request.GET.get('categoria')
        
        if periodo not in ['24hs', 'semana', 'mes']:
            return JsonResponse({'error': 'Periodo no válido'}, status=400)
        
        detalles = obtener_detalles_cvs_por_periodo(periodo, categoria)
        
        if categoria:
            try:
                preferencia = DatosPreferencia.objects.filter(preferencia=categoria).first()
                titulo = f"CVs de {preferencia.get_preferencia_display() if preferencia else categoria} - Último {periodo}"
            except:
                titulo = f"CVs - Último {periodo}"
        else:
            titulo = f"Todos los CVs - Último {periodo}"
        
        return JsonResponse({
            'titulo': titulo,
            'periodo': periodo,
            'total': len(detalles),
            'detalles': detalles,
        })
    
    return JsonResponse({'error': 'Método no permitido'}, status=405)


@login_required_custom
def portal(request):
    """
    Vista principal del portal - Accesible por todos los usuarios autenticados
    """
    from .utils import obtener_todas_categorias
    
    user_id = request.session.get('user_id')
    if not user_id:
        messages.warning(request, 'Por favor, inicia sesión para acceder al portal.')
        return redirect(reverse('login'))

    usuario = Usuario.objects.filter(id=user_id).first()
    
    # 🔹 VERIFICAR SI EL USUARIO ESTÁ ACTIVO
    if usuario and not usuario.activo:
        messages.error(request, 'Tu cuenta ha sido desactivada. Contacta al administrador.')
        request.session.flush()
        return redirect(reverse('login'))
    
    # Actualizar último acceso
    usuario.ultimo_acceso = timezone.now()
    usuario.save(update_fields=['ultimo_acceso'])
    
    # 🔹 SI ES EMPRESARIO, REDIRIGIR A GESTIÓN DE OFERTAS
    if usuario and usuario.role == 'empresario':
        return redirect('gestion_ofertas')

    # 🔹 OBTENER TODAS LAS CATEGORÍAS DISPONIBLES
    todas_categorias = obtener_todas_categorias()
    
    # 🔹 OBTENER RANKING DE CATEGORÍAS FILTRADO POR PERMISOS
    ranking_categorias = obtener_ranking_categorias()
    
    # Si el usuario tiene restricciones de categorías, filtrar el ranking
    if usuario.role == 'usuario':
        categorias_permitidas = usuario.get_categorias_permitidas()
        if categorias_permitidas is not None:
            # Filtrar solo las categorías permitidas
            ranking_categorias = [
                cat for cat in ranking_categorias 
                if cat.get('categoria_slug', '').lower() in categorias_permitidas
            ]

    # Estadísticas generales
    estadisticas = obtener_estadisticas_cvs()

    context = {
        'usuario': usuario,
        'menu_list': True,
        'conteiner_estadisticas': True,
        'conteiner_volver_portal': True,
        'estadisticas_footer': True,
        'usuario_footer': True,
        'todas_categorias': todas_categorias,  # 🔹 NUEVO
        'ranking_categorias': ranking_categorias,
        'cv_24hs': estadisticas.get('cv_24hs', 0),
        'cv_semana': estadisticas.get('cv_semana', 0),
        'cv_mes': estadisticas.get('cv_mes', 0),
        'cv_total': estadisticas.get('cv_total', 0),
        'estadisticas_titulo': "Estadísticas Generales de CVs",
        **estadisticas,
    }

    return render(request, 'portal.html', context)


@login_required_custom
@categoria_permitida_required  
def categoria(request, categoria):
    """
    Muestra los CVs filtrados por categoría - Accesible por todos los usuarios autenticados
    """
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect(reverse('login'))
    
    usuario = Usuario.objects.filter(id=user_id).first()
    
    # 🔹 VERIFICAR SI EL USUARIO ESTÁ ACTIVO
    if usuario and not usuario.activo:
        messages.error(request, 'Tu cuenta ha sido desactivada. Contacta al administrador.')
        request.session.flush()
        return redirect(reverse('login'))
    
    # 🔹 BLOQUEAR EMPRESARIOS - NO PUEDEN VER CVs
    if usuario and usuario.role == 'empresario':
        messages.error(request, 'No tienes permisos para ver los CVs. Solo puedes gestionar tus ofertas laborales.')
        return redirect('gestion_ofertas')
    
    # 🔹 VERIFICACIÓN ADICIONAL DE PERMISO DE CATEGORÍA (el decorador ya lo hace, pero por seguridad)
    if not usuario.puede_ver_categoria(categoria):
        messages.error(request, 'No tienes permiso para acceder a esta categoría.')
        return redirect('portal')

    # Buscar las preferencias según la categoría
    preferencias = DatosPreferencia.objects.filter(preferencia=categoria)

    if not preferencias.exists():
        return render(request, 'categoria.html', {
            'usuario': usuario,
            'categoria_nombre': 'Categoría no encontrada',
            'cvs': [],
            'paginator': None,
            'page_obj': None,
            'page_range': [],
            'menu_list': True,
            'conteiner_estadisticas': True,
            'filtros_aplicados': False,
            'parametros_filtros': {},
            'conteiner_volver_portal': True,
            'estadisticas_footer': True,
            'usuario_footer': True,
            'cv_24hs': 0,
            'cv_semana': 0,
            'cv_mes': 0,
            'cv_total': 0,
            'estadisticas_titulo': "Estadísticas de Categoría no encontrada",
            'categoria_slug': categoria,
            'get_params': request.GET.copy(),
        })

    # CVs base
    cvs = Curriculum.objects.filter(
        datos_preferencia__in=preferencias
    ).select_related(
        'datos_personales', 'datos_formacion', 'datos_experiencia'
    ).order_by('-fecha_creacion').distinct()

    # Obtener estadísticas específicas de la categoría
    estadisticas_categoria = obtener_estadisticas_categoria(categoria)

    filtros_aplicados = False
    get_params = request.GET.copy()

    if request.method == 'GET':
        # FILTRO POR EDAD
        edad = request.GET.get('edad')
        if edad:
            filtros_aplicados = True
            hoy = date.today()

            if edad == '18-25':
                fecha_min = hoy.replace(year=hoy.year - 25)
                fecha_max = hoy.replace(year=hoy.year - 18)
                cvs = cvs.filter(datos_personales__nacimiento__range=(fecha_min, fecha_max))
            elif edad == '26-35':
                fecha_min = hoy.replace(year=hoy.year - 35)
                fecha_max = hoy.replace(year=hoy.year - 26)
                cvs = cvs.filter(datos_personales__nacimiento__range=(fecha_min, fecha_max))
            elif edad == '36-45':
                fecha_min = hoy.replace(year=hoy.year - 45)
                fecha_max = hoy.replace(year=hoy.year - 36)
                cvs = cvs.filter(datos_personales__nacimiento__range=(fecha_min, fecha_max))
            elif edad == '46-55':
                fecha_min = hoy.replace(year=hoy.year - 55)
                fecha_max = hoy.replace(year=hoy.year - 46)
                cvs = cvs.filter(datos_personales__nacimiento__range=(fecha_min, fecha_max))
            elif edad == '56+':
                fecha_max = hoy.replace(year=hoy.year - 56)
                cvs = cvs.filter(datos_personales__nacimiento__lte=fecha_max)

        # FILTRO POR GÉNERO
        genero = request.GET.get('genero')
        if genero:
            filtros_aplicados = True
            genero_map = {
                'masculino': 'Masculino',
                'femenino': 'Femenino',
                'otro': 'No Binario'
            }
            if genero in genero_map:
                cvs = cvs.filter(datos_personales__genero=genero_map[genero])

        # FILTRO POR NIVEL EDUCATIVO
        grado = request.GET.get('grado')
        if grado:
            filtros_aplicados = True
            cvs = cvs.filter(
                Q(datos_formacion__grado=grado) |
                Q(datos_formacion__grado2=grado)
            )

        # FILTRO POR SITUACIÓN LABORAL
        empleo = request.GET.get('empleo')
        if empleo:
            filtros_aplicados = True
            cvs = cvs.filter(datos_preferencia__situacion_laboral=empleo)

        # FILTRO POR EXPERIENCIA
        experiencia = request.GET.get('experiencia')
        if experiencia:
            filtros_aplicados = True
            hoy = date.today()

            cvs_filtrados = []
            for cv in cvs:
                exp = cv.datos_experiencia
                total_dias = 0

                if exp.area_experiencia == categoria and exp.desde:
                    hasta = exp.hasta or hoy
                    total_dias += (hasta - exp.desde).days

                if exp.area_experiencia2 == categoria and exp.desde2:
                    hasta2 = exp.hasta2 or hoy
                    total_dias += (hasta2 - exp.desde2).days

                total_anios = total_dias / 365

                if experiencia == '0-1' and total_anios <= 1:
                    cvs_filtrados.append(cv.id)
                elif experiencia == '1-3' and 1 < total_anios <= 3:
                    cvs_filtrados.append(cv.id)
                elif experiencia == '3-5' and 3 < total_anios <= 5:
                    cvs_filtrados.append(cv.id)
                elif experiencia == '5-10' and 5 < total_anios <= 10:
                    cvs_filtrados.append(cv.id)
                elif experiencia == '10+' and total_anios > 10:
                    cvs_filtrados.append(cv.id)

            cvs = cvs.filter(id__in=cvs_filtrados)

    # PAGINACIÓN
    elementos_por_pagina = 10
    page = request.GET.get('page', 1)
    
    paginator = Paginator(cvs, elementos_por_pagina)
    
    try:
        cvs_paginados = paginator.page(page)
    except PageNotAnInteger:
        cvs_paginados = paginator.page(1)
    except EmptyPage:
        cvs_paginados = paginator.page(paginator.num_pages)

    page_range = paginator.get_elided_page_range(number=page)

    context = {
        'usuario': usuario,
        'categoria_nombre': preferencias.first().get_preferencia_display(),
        'categoria_slug': categoria,
        'cvs': cvs_paginados,
        'paginator': paginator,
        'page_obj': cvs_paginados,
        'page_range': page_range,
        'menu_list': True,
        'conteiner_estadisticas': True,
        'filtros_aplicados': filtros_aplicados,
        'parametros_filtros': request.GET,
        'conteiner_volver_portal': True,
        'estadisticas_footer': True,
        'usuario_footer': True,
        'cv_24hs': estadisticas_categoria['ultimas_24hs'],
        'cv_semana': estadisticas_categoria['ultima_semana'],
        'cv_mes': estadisticas_categoria['ultimo_mes'],
        'cv_total': estadisticas_categoria['total'],
        'estadisticas_titulo': f"Estadísticas de {preferencias.first().get_preferencia_display()}",
        'get_params': get_params,
    }
    return render(request, 'categoria.html', context)


# ==================== GESTIÓN DE OFERTAS ====================
@empresario_or_admin_required
def gestion_ofertas(request):
    """
    Vista principal para gestionar ofertas laborales
    - Admin: ve todas las ofertas
    - Empresario: solo ve sus ofertas
    """
    usuario = Usuario.objects.filter(id=request.session.get('user_id')).first()
    
    # 🔹 FILTRAR OFERTAS SEGÚN EL ROL
    if usuario.role == 'empresario':
        ofertas = OfertaLaboral.objects.filter(creado_por=usuario)
    else:  # admin
        ofertas = OfertaLaboral.objects.all()
    
    # APLICAR FILTROS (si los hay)
    filtros_aplicados = False
    estado_filtro = request.GET.get('estado')
    categoria_filtro = request.GET.get('categoria')
    
    if estado_filtro and estado_filtro != 'todos':
        filtros_aplicados = True
        ofertas = ofertas.filter(estado=estado_filtro)
    
    if categoria_filtro and categoria_filtro != 'todos':
        filtros_aplicados = True
        ofertas = ofertas.filter(categoria=categoria_filtro)
    
    # ORDENAR POR FECHA DE PUBLICACIÓN (más recientes primero)
    ofertas = ofertas.order_by('-fecha_publicacion')
    
    # IMPLEMENTAR PAGINACIÓN
    page = request.GET.get('page', 1)
    items_per_page = 10
    
    paginator = Paginator(ofertas, items_per_page)
    
    try:
        ofertas_paginadas = paginator.page(page)
    except PageNotAnInteger:
        ofertas_paginadas = paginator.page(1)
    except EmptyPage:
        ofertas_paginadas = paginator.page(paginator.num_pages)
    
    # OBTENER ESTADÍSTICAS DE OFERTAS (según el rol)
    estadisticas_ofertas = obtener_estadisticas_ofertas(usuario)
    
    # OBTENER CATEGORÍAS DISPONIBLES PARA FILTROS
    categorias_disponibles = DatosPreferencia.OPCIONES_PREFERENCIA
    
    context = {
        'usuario': usuario,
        'ofertas': ofertas_paginadas,
        'paginator': paginator,
        'page_obj': ofertas_paginadas,
        'menu_list': True,
        'conteiner_estadisticas': True,
        'conteiner_volver_portal': True,
        'estadisticas_footer': True,
        'usuario_footer': True,
        # ESTADÍSTICAS PARA EL FOOTER (Ofertas)
        'cv_24hs': estadisticas_ofertas.get('ofertas_24hs', 0),
        'cv_semana': estadisticas_ofertas.get('ofertas_semana', 0),
        'cv_mes': estadisticas_ofertas.get('ofertas_mes', 0),
        'cv_total': estadisticas_ofertas.get('ofertas_total', 0),
        'estadisticas_titulo': f"Estadísticas de Ofertas - {usuario.username}",
        # FILTROS
        'filtros_aplicados': filtros_aplicados,
        'estado_filtro': estado_filtro,
        'categoria_filtro': categoria_filtro,
        'categorias_disponibles': categorias_disponibles,
        'get_params': request.GET.copy(),
    }
    
    return render(request, 'gestion_ofertas.html', context)

@empresario_or_admin_required
def crear_oferta(request):
    """
    Crear una nueva oferta laboral
    - Admin: la oferta se crea ACTIVA directamente
    - Empresario: la oferta se crea PENDIENTE (espera aprobación)
    """
    usuario = Usuario.objects.filter(id=request.session.get('user_id')).first()
    
    if request.method == 'POST':
        form = OfertaLaboralForm(request.POST, request.FILES)
        
        if not form.is_valid():
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
        else:
            oferta = form.save(commit=False)
            oferta.creado_por = usuario
            
            # 🔹 LÓGICA DE ESTADO SEGÚN ROL
            if usuario.role == 'admin':
                oferta.estado = 'activa'
                messages.success(request, '✅ Oferta laboral creada y publicada exitosamente.')
            else:
                oferta.estado = 'pendiente'
                messages.success(request, '📋 Oferta laboral creada exitosamente. Quedará visible luego de ser aprobada por un administrador.')
            
            oferta.save()
            return redirect('gestion_ofertas')
    else:
        form = OfertaLaboralForm()
    
    # OBTENER ESTADÍSTICAS DE OFERTAS (según el rol)
    estadisticas_ofertas = obtener_estadisticas_ofertas(usuario)
    
    context = {
        'usuario': usuario,
        'form': form,
        'titulo': 'Crear Nueva Oferta Laboral',
        'menu_list': True,
        'accion': 'crear',
        'conteiner_estadisticas': True,
        'conteiner_volver_portal': True,
        'estadisticas_footer': True,
        'usuario_footer': True,
        'cv_24hs': estadisticas_ofertas.get('ofertas_24hs', 0),
        'cv_semana': estadisticas_ofertas.get('ofertas_semana', 0),
        'cv_mes': estadisticas_ofertas.get('ofertas_mes', 0),
        'cv_total': estadisticas_ofertas.get('ofertas_total', 0),
        'estadisticas_titulo': f"Estadísticas de Ofertas - {usuario.username}",
    }
    
    return render(request, 'form_oferta.html', context)


@empresario_or_admin_required
@check_oferta_ownership
def editar_oferta(request, pk):
    """
    Editar una oferta laboral existente
    - Admin: puede editar todas las ofertas
    - Empresario: solo puede editar sus propias ofertas
    """
    usuario = Usuario.objects.filter(id=request.session.get('user_id')).first()
    oferta = get_object_or_404(OfertaLaboral, pk=pk)
    
    if request.method == 'POST':
        form = OfertaLaboralForm(request.POST, request.FILES, instance=oferta)
        if form.is_valid():
            form.save()
            messages.success(request, '✅ Oferta actualizada exitosamente.')
            return redirect('gestion_ofertas')
    else:
        form = OfertaLaboralForm(instance=oferta)
    
    # OBTENER ESTADÍSTICAS DE OFERTAS (según el rol)
    estadisticas_ofertas = obtener_estadisticas_ofertas(usuario)
    
    # OBTENER URLs DE LAS IMÁGENES ACTUALES
    logo_url = oferta.logo_empresa.url if oferta.logo_empresa else None
    portada_url = oferta.imagen_portada.url if oferta.imagen_portada else None
    
    context = {
        'usuario': usuario,
        'form': form,
        'oferta': oferta,
        'titulo': f'Editar Oferta: {oferta.titulo}',
        'menu_list': True,
        'accion': 'editar',
        'logo_url': logo_url,
        'portada_url': portada_url,
        'conteiner_estadisticas': True,
        'conteiner_volver_portal': True,
        'estadisticas_footer': True,
        'usuario_footer': True,
        'cv_24hs': estadisticas_ofertas.get('ofertas_24hs', 0),
        'cv_semana': estadisticas_ofertas.get('ofertas_semana', 0),
        'cv_mes': estadisticas_ofertas.get('ofertas_mes', 0),
        'cv_total': estadisticas_ofertas.get('ofertas_total', 0),
        'estadisticas_titulo': f"Estadísticas de Ofertas - {usuario.username}",
    }
    
    return render(request, 'form_oferta.html', context)

@empresario_or_admin_required
@check_oferta_ownership
def eliminar_oferta(request, pk):
    """
    Eliminar una oferta laboral y sus imágenes asociadas
    - Admin: puede eliminar cualquier oferta
    - Empresario: solo puede eliminar ofertas en estado 'pendiente'
    """
    import logging
    import os
    from django.conf import settings
    
    logger = logging.getLogger(__name__)
    
    # Solo aceptar POST
    if request.method != 'POST':
        return JsonResponse({
            'success': False,
            'message': 'Método no permitido'
        }, status=405)
    
    try:
        oferta = get_object_or_404(OfertaLaboral, pk=pk)
        usuario = Usuario.objects.filter(id=request.session.get('user_id')).first()
        titulo_oferta = oferta.titulo
        empresa = oferta.empresa
        
        # 🔹 VERIFICACIÓN ADICIONAL PARA EMPRESARIOS (doble seguridad)
        if usuario.role == 'empresario':
            if oferta.estado != 'pendiente':
                return JsonResponse({
                    'success': False,
                    'message': f'No puedes eliminar una oferta en estado "{oferta.get_estado_display()}". Solo puedes eliminar ofertas pendientes.'
                }, status=403)
        
        # 🔥 ELIMINAR IMÁGENES FÍSICAMENTE
        imagenes_eliminadas = []
        
        # Eliminar logo
        if oferta.logo_empresa:
            try:
                logo_path = oferta.logo_empresa.path
                if os.path.isfile(logo_path):
                    os.remove(logo_path)
                    imagenes_eliminadas.append('logo')
                    logger.info(f"Logo eliminado: {logo_path}")
            except Exception as e:
                logger.error(f"Error al eliminar logo: {e}")
        
        # Eliminar portada
        if oferta.imagen_portada:
            try:
                portada_path = oferta.imagen_portada.path
                if os.path.isfile(portada_path):
                    os.remove(portada_path)
                    imagenes_eliminadas.append('portada')
                    logger.info(f"Portada eliminada: {portada_path}")
            except Exception as e:
                logger.error(f"Error al eliminar portada: {e}")
        
        # Eliminar el registro de la base de datos
        oferta.delete()
        logger.info(f"Oferta eliminada: {titulo_oferta}")
        
        # Preparar mensaje
        mensaje = f'✅ Oferta "{titulo_oferta}" de {empresa} eliminada'
        
        return JsonResponse({
            'success': True,
            'message': mensaje,
            'oferta_id': pk,
            'imagenes_eliminadas': imagenes_eliminadas
        })
        
    except Exception as e:
        logger.error(f"Error al eliminar oferta {pk}: {str(e)}")
        return JsonResponse({
            'success': False,
            'message': f'Error al eliminar: {str(e)}'
        }, status=500)

@empresario_or_admin_required
@check_oferta_ownership
def cambiar_estado_oferta(request, pk, estado): 
    """
    Cambiar el estado de una oferta
    - Admin: puede cambiar el estado de todas las ofertas
    - Empresario: solo puede cambiar el estado de sus propias ofertas
    """
    usuario = Usuario.objects.filter(id=request.session.get('user_id')).first()
    oferta = get_object_or_404(OfertaLaboral, pk=pk)
    
    if estado in ['activa', 'inactiva', 'finalizada']:
        oferta.estado = estado
        oferta.save()
        
        estado_display = dict(OfertaLaboral.ESTADOS)[estado]
        messages.success(request, f'✅ Oferta {estado_display.lower()} exitosamente.')
    
    return redirect('gestion_ofertas')

@admin_required
def aprobar_oferta(request, pk):
    """
    Vista para que el administrador apruebe o rechace una oferta pendiente
    """
    oferta = get_object_or_404(OfertaLaboral, pk=pk)
    
    if request.method == 'POST':
        accion = request.POST.get('accion')
        
        if accion == 'aprobar':
            oferta.estado = 'activa'
            messages.success(request, f'✅ Oferta "{oferta.titulo}" aprobada y publicada.')
        elif accion == 'rechazar':
            oferta.estado = 'rechazada'
            messages.warning(request, f'❌ Oferta "{oferta.titulo}" rechazada.')
            # Opcional: enviar notificación al empresario
        else:
            messages.error(request, 'Acción no válida.')
            return redirect('gestion_ofertas')
        
        oferta.save()
        return redirect('gestion_ofertas')
    
    return redirect('gestion_ofertas')

# Postulaciones

@empresario_or_admin_required
def ver_postulaciones_oferta(request, oferta_id):
    usuario = Usuario.objects.filter(id=request.session.get('user_id')).first()
    oferta = get_object_or_404(OfertaLaboral, pk=oferta_id)

    if usuario.role == 'empresario' and oferta.creado_por != usuario:
        messages.error(request, '❌ No tenés permiso para ver esta oferta.')
        return redirect('gestion_ofertas')

    estado_filtro = request.GET.get('estado', '')
    
    # 🔹 MOSTRAR TODAS LAS POSTULACIONES EXISTENTES (archivadas incluidas)
    # Solo se excluyen cuando el usuario las elimina definitivamente (DELETE)
    postulaciones_qs = Postulacion.objects.filter(
        oferta=oferta
    ).select_related(
        'curriculum__datos_personales',
        'curriculum__datos_preferencia',
        'curriculum__datos_formacion',
        'curriculum__datos_experiencia',
    )

    if estado_filtro:
        postulaciones_qs = postulaciones_qs.filter(estado=estado_filtro)

    paginator = Paginator(postulaciones_qs, 10)
    page = request.GET.get('page', 1)
    try:
        postulaciones = paginator.page(page)
    except (EmptyPage, PageNotAnInteger):
        postulaciones = paginator.page(1)

    # Estadísticas (incluye archivadas)
    stats = {
        'total': Postulacion.objects.filter(oferta=oferta).count(),
        'pendiente': Postulacion.objects.filter(oferta=oferta, estado='pendiente').count(),
        'en_revision': Postulacion.objects.filter(oferta=oferta, estado='en_revision').count(),
        'preseleccionado': Postulacion.objects.filter(oferta=oferta, estado='preseleccionado').count(),
        'no_avanza': Postulacion.objects.filter(oferta=oferta, estado='no_avanza').count(),
        'contratado': Postulacion.objects.filter(oferta=oferta, estado='contratado').count(),
    }

    # Estadísticas para el footer
    estadisticas_ofertas = obtener_estadisticas_ofertas(usuario)

    context = {
        'usuario': usuario,
        'oferta': oferta,
        'postulaciones': postulaciones,
        'paginator': paginator,
        'page_obj': postulaciones,
        'stats': stats,
        'estado_filtro': estado_filtro,
        'estados': Postulacion.ESTADOS,
        'menu_list': True,
        'conteiner_estadisticas': True,
        'usuario_footer': True,
        'conteiner_volver_portal': True,
        'cv_24hs': estadisticas_ofertas.get('ofertas_24hs', 0),
        'cv_semana': estadisticas_ofertas.get('ofertas_semana', 0),
        'cv_mes': estadisticas_ofertas.get('ofertas_mes', 0),
        'cv_total': estadisticas_ofertas.get('ofertas_total', 0),
        'estadisticas_titulo': 'Estadísticas de Ofertas',
    }
    return render(request, 'postulaciones_oferta.html', context)
 

@empresario_or_admin_required
def cambiar_estado_postulacion(request, postulacion_id):
    """
    Cambia el estado de una postulación (AJAX o POST normal).
    """
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Método no permitido'}, status=405)

    usuario = Usuario.objects.filter(id=request.session.get('user_id')).first()
    postulacion = get_object_or_404(Postulacion, pk=postulacion_id)

    # Control de acceso
    if usuario.role == 'empresario' and postulacion.oferta.creado_por != usuario:
        return JsonResponse({'success': False, 'message': 'Sin permiso'}, status=403)

    nuevo_estado = request.POST.get('estado', '')
    estados_validos = [e[0] for e in Postulacion.ESTADOS]

    if nuevo_estado not in estados_validos:
        return JsonResponse({'success': False, 'message': 'Estado inválido'}, status=400)

    postulacion.estado = nuevo_estado
    # Guardar notas internas si se enviaron
    notas = request.POST.get('notas_internas', None)
    if notas is not None:
        postulacion.notas_internas = notas
    postulacion.save()

    estado_display = dict(Postulacion.ESTADOS)[nuevo_estado]
    
    # Mensaje personalizado para "no_avanza"
    mensaje_amigable = estado_display
    if nuevo_estado == 'no_avanza':
        mensaje_amigable = 'No continúa en el proceso'
    
    return JsonResponse({
        'success': True,
        'message': f'Estado actualizado a "{mensaje_amigable}"',
        'nuevo_estado': nuevo_estado,
        'nuevo_estado_display': estado_display,
    })


# ==================== ADMINISTRACIÓN DE USUARIOS ====================

@admin_required
def admin_usuarios(request):
    
    usuario_actual = Usuario.objects.filter(id=request.session.get('user_id')).first()
    
    if not usuario_actual:
        messages.error(request, 'Usuario no encontrado.')
        return redirect('login')
    
    # Obtener todos los usuarios excepto el admin actual
    usuarios_list = Usuario.objects.exclude(id=request.session.get('user_id')).order_by('-fecha_registro')
    
    # Filtros
    rol_filtro = request.GET.get('rol', '')
    estado_filtro = request.GET.get('estado', '')
    busqueda = request.GET.get('busqueda', '')
    
    if rol_filtro:
        usuarios_list = usuarios_list.filter(role=rol_filtro)
    
    if estado_filtro == 'activo':
        usuarios_list = usuarios_list.filter(activo=True)
    elif estado_filtro == 'inactivo':
        usuarios_list = usuarios_list.filter(activo=False)
    
    if busqueda:
        usuarios_list = usuarios_list.filter(
            Q(username__icontains=busqueda) | Q(email__icontains=busqueda)
        )
    
    # Paginación - CORREGIDA
    paginator = Paginator(usuarios_list, 10)  # 10 por página
    page = request.GET.get('page', 1)
    
    try:
        usuarios = paginator.page(page)
    except PageNotAnInteger:
        usuarios = paginator.page(1)
    except EmptyPage:
        usuarios = paginator.page(paginator.num_pages)
    
    # Estadísticas
    stats = {
        'total': Usuario.objects.count(),
        'admins': Usuario.objects.filter(role='admin').count(),
        'empresarios': Usuario.objects.filter(role='empresario').count(),
        'usuarios': Usuario.objects.filter(role='usuario').count(),
        'activos': Usuario.objects.filter(activo=True).count(),
        'inactivos': Usuario.objects.filter(activo=False).count(),
    }
    
    context = {
        'usuario': usuario_actual,
        'usuarios': usuarios,
        'paginator': paginator,
        'page_obj': usuarios,
        'stats': stats,
        'rol_filtro': rol_filtro,
        'estado_filtro': estado_filtro,
        'busqueda': busqueda,
        'menu_list': True,
        'conteiner_estadisticas': True,
        'usuario_footer': True,
        'conteiner_volver_portal': True,
        'cv_24hs': 0,
        'cv_semana': 0,
        'cv_mes': 0,
        'cv_total': 0,
        'estadisticas_titulo': 'Administración de Usuarios',
    }
    
    return render(request, 'admin_usuarios.html', context)


@admin_required
def admin_usuario_editar(request, user_id):
    """
    Editar un usuario existente
    """
    from .forms_admin import UserAdminForm, UserPermissionsForm
    from .utils import eliminar_imagen_usuario
    
    usuario_actual = Usuario.objects.filter(id=request.session.get('user_id')).first()
    usuario_editar = get_object_or_404(Usuario, pk=user_id)
    
    # No permitir editar a otro admin
    if usuario_editar.role == 'admin':
        messages.error(request, 'No puedes editar a otro administrador.')
        return redirect('admin_usuarios')
    
    # No permitir editarse a sí mismo
    if usuario_editar.id == request.session.get('user_id'):
        messages.error(request, 'No puedes editarte a ti mismo desde aquí.')
        return redirect('admin_usuarios')
    
    if request.method == 'POST':
        form = UserAdminForm(request.POST, request.FILES, instance=usuario_editar)
        
        # Determinar si mostrar formulario de permisos
        perm_form = None
        if usuario_editar.role == 'usuario':
            perm_form = UserPermissionsForm(request.POST, user=usuario_editar)
        
        # Procesar imagen
        nueva_imagen = request.FILES.get('imagen_personalizada')
        eliminar_imagen_flag = request.POST.get('eliminar_imagen') == 'true'
        
        if nueva_imagen and usuario_editar.imagen:
            eliminar_imagen_usuario(usuario_editar)
        
        # Validar formularios
        form_valid = form.is_valid()
        perm_valid = True if not perm_form else perm_form.is_valid()
        
        if form_valid and perm_valid:
            usuario = form.save(commit=False)
            
            # Manejar eliminación de imagen
            if eliminar_imagen_flag:
                if usuario_editar.imagen:
                    eliminar_imagen_usuario(usuario_editar)
                usuario.imagen = None
            
            # PROCESAR PERMISOS (SOLO PARA USUARIOS)
            if usuario.role == 'usuario' and perm_form:
                todas_categorias = perm_form.cleaned_data.get('todas_categorias', False)
                categorias_seleccionadas = perm_form.cleaned_data.get('categorias_seleccionadas', [])
                
                print(f"DEBUG - todas_categorias: {todas_categorias}")
                print(f"DEBUG - categorias_seleccionadas: {categorias_seleccionadas}")
                
                if todas_categorias:
                    # None = todas las categorías
                    usuario.categorias_permitidas = None
                    print(f"✅ Usuario {usuario.username}: ACCESO A TODAS las categorías")
                else:
                    if categorias_seleccionadas:
                        usuario.set_categorias_permitidas(categorias_seleccionadas)
                        print(f"✅ Usuario {usuario.username}: Permisos restringidos a: {categorias_seleccionadas}")
                    else:
                        # No seleccionó ninguna categoría
                        messages.error(request, 'Debes seleccionar al menos una categoría o marcar "Todas las categorías"')
                        context = {
                            'usuario': usuario_actual,
                            'usuario_editar': usuario_editar,
                            'form': form,
                            'perm_form': perm_form,
                            'es_admin': False,
                            'titulo': f'Editar Usuario: {usuario_editar.username}',
                            'menu_list': True,
                            'conteiner_estadisticas': True,
                            'usuario_footer': True,
                            'conteiner_volver_portal': True,
                            'cv_24hs': 0,
                            'cv_semana': 0,
                            'cv_mes': 0,
                            'cv_total': 0,
                            'estadisticas_titulo': 'Administración de Usuarios',
                            'es_creacion': False,
                        }
                        return render(request, 'admin_usuario_form.html', context)
            
            elif usuario.role == 'empresario':
                # Empresarios no ven CVs
                usuario.categorias_permitidas = None
            elif usuario.role == 'admin':
                # Admins ven todo
                usuario.categorias_permitidas = None
            
            usuario.save()
            messages.success(request, f'✅ Usuario "{usuario.username}" actualizado correctamente.')
            return redirect('admin_usuarios')
        else:
            # Mostrar errores
            if form.errors:
                for field, errors in form.errors.items():
                    for error in errors:
                        messages.error(request, f'Error en {field}: {error}')
            if perm_form and perm_form.errors:
                for error in perm_form.non_field_errors():
                    messages.error(request, error)
    else:
        form = UserAdminForm(instance=usuario_editar)
        perm_form = None
        if usuario_editar.role == 'usuario':
            perm_form = UserPermissionsForm(user=usuario_editar)
    
    context = {
        'usuario': usuario_actual,
        'usuario_editar': usuario_editar,
        'form': form,
        'perm_form': perm_form,
        'es_admin': usuario_editar.role == 'admin',
        'titulo': f'Editar Usuario: {usuario_editar.username}',
        'menu_list': True,
        'conteiner_estadisticas': True,
        'usuario_footer': True,
        'conteiner_volver_portal': True,
        'cv_24hs': 0,
        'cv_semana': 0,
        'cv_mes': 0,
        'cv_total': 0,
        'estadisticas_titulo': 'Administración de Usuarios',
        'es_creacion': False,
    }
    
    return render(request, 'admin_usuario_form.html', context)

@admin_required
def admin_usuario_crear(request):
    """
    Crear un nuevo usuario - Con permisos completos por defecto (None = todas las categorías)
    """
    
    usuario_actual = Usuario.objects.filter(id=request.session.get('user_id')).first()
    
    if request.method == 'POST':
        form = UserAdminForm(request.POST, request.FILES)
        
        if form.is_valid():
            usuario = form.save(commit=False)
            
            password = form.cleaned_data.get('password')
            if not password:
                messages.error(request, 'Debes ingresar una contraseña.')
                context = {
                    'usuario': usuario_actual,
                    'form': form,
                    'perm_form': None,
                    'titulo': 'Crear Nuevo Usuario',
                    'menu_list': True,
                    'conteiner_estadisticas': True,
                    'usuario_footer': True,
                    'conteiner_volver_portal': True,
                    'cv_24hs': 0,
                    'cv_semana': 0,
                    'cv_mes': 0,
                    'cv_total': 0,
                    'estadisticas_titulo': 'Administración de Usuarios',
                    'es_creacion': True,
                }
                return render(request, 'admin_usuario_form.html', context)
            
            # 🔹 IMPORTANTE: Asignar permisos según el rol
            if usuario.role == 'usuario':
                # None = todas las categorías permitidas
                usuario.categorias_permitidas = None
            elif usuario.role == 'empresario':
                usuario.categorias_permitidas = None
            else:  # admin
                usuario.categorias_permitidas = None
            
            usuario.save()
            
            messages.success(request, f'✅ Usuario "{usuario.username}" creado correctamente.')
            
            # 🔹 Mostrar mensaje informativo sobre los permisos
            if usuario.role == 'usuario':
                messages.info(request, f'📝 El usuario tiene acceso a TODAS las categorías. Puedes restringir sus permisos editándolo.')
            
            return redirect('admin_usuarios')
        else:
            # Mostrar errores
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'Error en {field}: {error}')
    else:
        form = UserAdminForm()
    
    context = {
        'usuario': usuario_actual,
        'form': form,
        'perm_form': None,
        'titulo': 'Crear Nuevo Usuario',
        'menu_list': True,
        'conteiner_estadisticas': True,
        'usuario_footer': True,
        'conteiner_volver_portal': True,
        'cv_24hs': 0,
        'cv_semana': 0,
        'cv_mes': 0,
        'cv_total': 0,
        'estadisticas_titulo': 'Administración de Usuarios',
        'es_creacion': True,
    }
    
    return render(request, 'admin_usuario_form.html', context)


@admin_required
def admin_usuario_toggle_activo(request, user_id):
    if request.method != 'POST':
        messages.error(request, 'Método no permitido')
        return redirect('admin_usuarios')
    
    try:
        usuario = get_object_or_404(Usuario, pk=user_id)
        
        # 🔹 NO PERMITIR CAMBIAR ESTADO A OTRO ADMIN
        if usuario.role == 'admin':
            messages.error(request, 'No puedes cambiar el estado de otro administrador.')
            return redirect('admin_usuarios')
        
        # No permitir desactivar al propio admin
        if usuario.id == request.session.get('user_id'):
            messages.error(request, 'No puedes desactivarte a ti mismo.')
            return redirect('admin_usuarios')
        
        # Cambiar estado
        usuario.activo = not usuario.activo
        usuario.save()
        
        estado = "activado" if usuario.activo else "desactivado"
        messages.success(request, f'✅ Usuario "{usuario.username}" {estado} correctamente.')
        
    except Exception as e:
        messages.error(request, f'Error al procesar: {str(e)}')
    
    return redirect('admin_usuarios')


@admin_required
def admin_usuario_eliminar(request, user_id):
    if request.method != 'POST':
        messages.error(request, 'Método no permitido')
        return redirect('admin_usuarios')
    
    try:
        usuario_eliminar = get_object_or_404(Usuario, pk=user_id)
        
        # 🔹 NO PERMITIR ELIMINAR A OTRO ADMIN
        if usuario_eliminar.role == 'admin':
            messages.error(request, 'No puedes eliminar a otro administrador.')
            return redirect('admin_usuarios')
        
        # No permitir eliminar al propio admin
        if usuario_eliminar.id == request.session.get('user_id'):
            messages.error(request, 'No puedes eliminarte a ti mismo.')
            return redirect('admin_usuarios')
        
        usuario_nombre = usuario_eliminar.username
        
        # Eliminar la imagen de perfil si existe
        eliminar_imagen_usuario(usuario_eliminar)
        
        usuario_eliminar.delete()
        
        messages.success(request, f'✅ Usuario "{usuario_nombre}" eliminado correctamente.')
        
    except Exception as e:
        messages.error(request, f'Error al eliminar: {str(e)}')
    
    return redirect('admin_usuarios')