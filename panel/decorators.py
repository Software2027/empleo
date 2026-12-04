# panel/decorators.py

from functools import wraps
from django.shortcuts import redirect
from django.urls import reverse
from django.contrib import messages
from django.http import JsonResponse
from .models import Usuario


def login_required_custom(view_func):
    """
    Decorador para requerir autenticación
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.session.get('user_id'):
            # Para peticiones AJAX, devolver JSON
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'message': 'Tu sesión ha expirado. Por favor, recarga la página.'}, status=401)
            messages.warning(
                request,
                'Tu sesión ha expirado. Por favor, inicia sesión nuevamente.'
            )
            return redirect(reverse('login'))
        return view_func(request, *args, **kwargs)
    return wrapper


def role_required(*roles):
    """
    Decorador para requerir roles específicos
    Uso: @role_required('admin', 'empresario')
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.session.get('user_id'):
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'success': False, 'message': 'Sesión expirada'}, status=401)
                messages.warning(request, 'Tu sesión ha expirado. Por favor, inicia sesión nuevamente.')
                return redirect(reverse('login'))
            
            user_role = request.session.get('user_role')
            
            if user_role not in roles:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'success': False, 'message': f'Se requiere rol: {", ".join(roles)}'}, status=403)
                messages.error(
                    request, 
                    f'No tienes permisos para acceder a esta sección. Se requiere rol: {", ".join(roles)}'
                )
                return redirect('portal')
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def admin_required(view_func):
    """
    Decorador específico para administradores
    Maneja correctamente peticiones AJAX
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        # Verificar sesión
        if not request.session.get('user_id'):
            # Para peticiones AJAX
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'message': 'Tu sesión ha expirado. Por favor, recarga la página.'}, status=401)
            messages.warning(request, 'Tu sesión ha expirado. Por favor, inicia sesión nuevamente.')
            return redirect(reverse('login'))
        
        user_role = request.session.get('user_role')
        
        # Verificar que sea admin
        if user_role != 'admin':
            # Para peticiones AJAX
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'message': 'No tienes permisos de administrador.'}, status=403)
            messages.error(request, 'Solo los administradores pueden acceder a esta sección.')
            return redirect('portal')
        
        return view_func(request, *args, **kwargs)
    return wrapper


def empresario_or_admin_required(view_func):
    """
    Decorador para empresarios o administradores
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.session.get('user_id'):
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'message': 'Sesión expirada'}, status=401)
            messages.warning(request, 'Tu sesión ha expirado. Por favor, inicia sesión nuevamente.')
            return redirect(reverse('login'))
        
        user_role = request.session.get('user_role')
        
        if user_role not in ['admin', 'empresario']:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'message': 'No tienes permisos para esta acción.'}, status=403)
            messages.error(
                request, 
                'Solo los administradores y empresarios pueden acceder a esta sección.'
            )
            return redirect('portal')
        
        return view_func(request, *args, **kwargs)
    return wrapper


def check_oferta_ownership(view_func):
    """
    Decorador para verificar que un empresario solo pueda editar/eliminar sus propias ofertas
    Los admins pueden editar/eliminar todas
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        from formulario.models import OfertaLaboral
        from django.shortcuts import get_object_or_404
        
        if not request.session.get('user_id'):
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'message': 'Sesión expirada'}, status=401)
            messages.warning(request, 'Tu sesión ha expirado. Por favor, inicia sesión nuevamente.')
            return redirect(reverse('login'))
        
        user_role = request.session.get('user_role')
        usuario = Usuario.objects.filter(id=request.session.get('user_id')).first()
        
        oferta_pk = kwargs.get('pk')
        oferta = get_object_or_404(OfertaLaboral, pk=oferta_pk)
        
        # Admin puede todo
        if user_role == 'admin':
            return view_func(request, *args, **kwargs)
        
        # Empresario
        if user_role == 'empresario':
            if oferta.creado_por != usuario:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'success': False, 'message': 'No tienes permisos para modificar esta oferta.'}, status=403)
                messages.error(request, 'No tienes permisos para modificar esta oferta.')
                return redirect('gestion_ofertas')
            
            view_name = request.resolver_match.url_name
            if view_name == 'eliminar_oferta':
                if oferta.estado != 'pendiente':
                    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                        return JsonResponse({'success': False, 'message': f'No puedes eliminar una oferta en estado "{oferta.get_estado_display()}".'}, status=403)
                    messages.error(request, f'No puedes eliminar una oferta en estado "{oferta.get_estado_display()}". Solo puedes eliminar ofertas pendientes.')
                    return redirect('gestion_ofertas')
            
            return view_func(request, *args, **kwargs)
        
        # Usuario normal no puede acceder
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'message': 'No tienes permisos para realizar esta acción.'}, status=403)
        messages.error(request, 'No tienes permisos para realizar esta acción.')
        return redirect('portal')
    
    return wrapper


def categoria_permitida_required(view_func):
    """
    Decorador que verifica si el usuario tiene permiso para ver una categoría específica
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        from .models import Usuario
        
        if not request.session.get('user_id'):
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'message': 'Sesión expirada'}, status=401)
            messages.warning(request, 'Tu sesión ha expirado. Por favor, inicia sesión nuevamente.')
            return redirect(reverse('login'))
        
        usuario = Usuario.objects.filter(id=request.session.get('user_id')).first()
        
        if not usuario:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'message': 'Usuario no encontrado'}, status=404)
            messages.error(request, 'Usuario no encontrado.')
            return redirect(reverse('login'))
        
        # Verificar si el usuario está activo
        if not usuario.activo:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'message': 'Tu cuenta ha sido desactivada.'}, status=403)
            messages.error(request, 'Tu cuenta ha sido desactivada. Contacta al administrador.')
            request.session.flush()
            return redirect(reverse('login'))
        
        # LOS ADMINS PUEDEN VER TODAS LAS CATEGORÍAS SIN RESTRICCIÓN
        if usuario.role == 'admin':
            return view_func(request, *args, **kwargs)
        
        # Obtener la categoría de los kwargs
        categoria = kwargs.get('categoria')
        
        if categoria and not usuario.puede_ver_categoria(categoria):
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'message': 'No tienes permiso para acceder a esta categoría.'}, status=403)
            messages.error(
                request, 
                'No tienes permiso para acceder a esta categoría.'
            )
            return redirect('portal')
        
        return view_func(request, *args, **kwargs)
    return wrapper