# En un archivo decorators.py
from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from .models import Curriculum

def verificar_propiedad_cv(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        # Obtener el pk de los kwargs si existe
        pk = kwargs.get('pk')
        
        # Verificar que haya una sesión activa
        curriculum_id_sesion = request.session.get('curriculum_id')
        
        if not curriculum_id_sesion:
            messages.warning(request, 'Debes buscar tu CV primero.')
            return redirect('buscar_cv')
        
        # Si hay pk en la URL, verificar que coincida con la sesión
        if pk and str(pk) != str(curriculum_id_sesion):
            messages.error(request, 'No tienes permiso para acceder a este CV.')
            return redirect('buscar_cv')
        
        # Verificar que el CV existe
        try:
            # Usar el ID de sesión para verificar (más seguro)
            curriculum = Curriculum.objects.get(pk=curriculum_id_sesion)
            
            # Verificación adicional de que el CV corresponde al DNI de sesión
            dni_sesion = request.session.get('dni_buscado')
            if dni_sesion and curriculum.datos_personales.cuit_dni != dni_sesion:
                messages.error(request, 'Sesión inválida. Por favor, busca tu CV nuevamente.')
                request.session.flush()
                return redirect('buscar_cv')
                
        except Curriculum.DoesNotExist:
            messages.error(request, 'El CV no existe. Por favor, busca tu CV nuevamente.')
            request.session.flush()
            return redirect('buscar_cv')
        
        return view_func(request, *args, **kwargs)
    
    return wrapper