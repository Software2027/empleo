import os
from venv import logger
from django.shortcuts import render, redirect
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from core import settings
from .forms import *
from .models import *
from .utils import *
from .decorators import *
from django.shortcuts import render, get_object_or_404, redirect
from django.template.loader import get_template
from xhtml2pdf import pisa
from django.contrib import messages
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger




# =====================================================
# 🔹 Vista principal del formulario
# =====================================================
def formulario_view(request):
    """
    Muestra la plantilla principal del formulario multipaso.
    """
    # Obtener DNI de la URL si existe
    dni_precargado = request.GET.get('dni', '')
    
    # Preparar datos iniciales
    initial_data = {}
    if dni_precargado:
        initial_data['cuit_dni'] = dni_precargado
        
        # Buscar si ya existe este DNI en la base de datos
        try:
            datos_existentes = DatosPersonales.objects.get(cuit_dni=dni_precargado)
            # Si existe, precargar todos los datos personales
            initial_data.update({
                'nombre': datos_existentes.nombre,
                'apellido': datos_existentes.apellido,
                'nacimiento': datos_existentes.nacimiento,
                'genero': datos_existentes.genero,
                'correo': datos_existentes.correo,
                'barrio_ciudad': datos_existentes.barrio_ciudad,
                'calle': datos_existentes.calle,
                'numero': datos_existentes.numero,
                'telefono': datos_existentes.telefono,
                'idioma': datos_existentes.idioma,
            })
            
            # Precargar aptitudes
            if datos_existentes.aptitudes:
                aptitudes_lista = [
                    apt.strip()
                    for apt in datos_existentes.aptitudes.split(',')
                    if apt.strip()
                ]
                initial_data['aptitudes'] = aptitudes_lista
                
            messages.info(
                request,
                f'¡Hola {datos_existentes.nombre}! '
                f'Tus datos personales fueron precargados desde el DNI {dni_precargado}.'
            )
        except DatosPersonales.DoesNotExist:
            # No existe, solo usar el DNI
            messages.info(
                request,
                f'DNI {dni_precargado} precargado. '
                'Por favor, completa el resto del formulario.'
            )
    
    # 🔹 CREAR EL FORMULARIO CON LOS DATOS INICIALES
    personales_form = DatosPersonalesForm(initial=initial_data)
    
    # 🔹 IMPORTANTE: Si hay DNI precargado, hacer el campo readonly
    if dni_precargado:
        personales_form.fields['cuit_dni'].widget.attrs['readonly'] = True
        personales_form.fields['cuit_dni'].widget.attrs['class'] = personales_form.fields['cuit_dni'].widget.attrs.get('class', '') + ' readonly-field'
    
    context = {
        'preferencia_form': PreferenciaForm(),
        'personales_form': personales_form,
        'formacion_form': DatosFormacionForm(),
        'experiencia_form': DatosExperienciaForm(),
        'archivo_form': ArchivoForm(),
        'dni_precargado': dni_precargado,
    }
    return render(request, 'formulario.html', context)

# =====================================================
# 🔹 Validación parcial por AJAX (por paso)
# =====================================================
@csrf_exempt
def validar_parcial(request):
    """
    Valida los datos del paso actual vía AJAX sin guardar todavía.
    """
    step = request.GET.get('step')

    form_map = {
        'preferencia': PreferenciaForm,
        'personales': DatosPersonalesForm,
        'formacion': DatosFormacionForm,
        'experiencia': DatosExperienciaForm,
        'archivo': ArchivoForm,
    }

    form_class = form_map.get(step)
    if not form_class:
        return JsonResponse({'error': 'Paso inválido'}, status=400)

    # Para formularios con archivos, usar request.FILES
    if step in ['personales', 'archivo']:
        form = form_class(request.POST, request.FILES)
    else:
        form = form_class(request.POST)
    
    if form.is_valid():
        return JsonResponse({'valid': True})
    else:
        # Convertimos los errores en formato legible para JS
        errores = {}
        for campo, errores_campo in form.errors.items():
            # Para campos de archivo, mostrar mensajes específicos
            if campo in ['imagen', 'archivos']:
                errores[campo] = [str(e) for e in errores_campo]
            else:
                errores[campo] = [str(e) for e in errores_campo]
        
        return JsonResponse({'valid': False, 'errors': errores})

# =====================================================
# 🔹 Guardar datos finales (cuando el usuario confirma)
# =====================================================
def guardar_datos(request):
    """
    Guarda los datos de todos los pasos y genera el Curriculum PDF automáticamente.
    Luego redirige directamente a la vista de descarga.
    """
    if request.method == 'POST':
        pref_form = PreferenciaForm(request.POST)
        per_form = DatosPersonalesForm(request.POST, request.FILES)
        form_form = DatosFormacionForm(request.POST)
        exp_form = DatosExperienciaForm(request.POST)
        arch_form = ArchivoForm(request.POST, request.FILES)

        if all([pref_form.is_valid(), per_form.is_valid(), form_form.is_valid(), exp_form.is_valid(), arch_form.is_valid()]):
            # Guardar formularios
            preferencia = pref_form.save()
            personales = per_form.save()
            formacion = form_form.save()
            experiencia = exp_form.save()

            # Crear objeto Curriculum
            curriculum = Curriculum.objects.create(
                nombre=personales.nombre,
                apellido=personales.apellido,
                datos_personales=personales,
                datos_formacion=formacion,
                datos_experiencia=experiencia,
                datos_preferencia=preferencia,
            )

            # 🔹 Archivo subido por usuario
            archivo_usuario = arch_form.cleaned_data.get('archivos')
            if archivo_usuario:
                curriculum.archivos = archivo_usuario
                curriculum.save(update_fields=['archivos'])

            # 🔹 GENERAR PDF AUTOMÁTICAMENTE
            # Usamos la misma lógica de descargar_cv_pdf pero sin devolver la respuesta HTTP
            # Solo generamos el archivo y guardamos la referencia
            
            template_path = 'plantilla_cv.html'
            
            # Preparar contexto
            context = {'curriculum': curriculum}
            
            # Convertir imagen de perfil a base64 si existe
            if curriculum.datos_personales.imagen:
                imagen_base64 = convertir_imagen_a_base64(curriculum.datos_personales.imagen.path)
                if imagen_base64:
                    context['imagen_base64'] = imagen_base64
            
            # Convertir logos a base64
            logo1_path = os.path.join('static', 'IMG', 'logo_mm.png')
            logo2_path = os.path.join('static','IMG', 'logo_iso_municipalidad.png')

            if os.path.exists(logo1_path):
                context['logo1_base64'] = convertir_imagen_a_base64(logo1_path)
            else:
                logger.warning(f"No se encontró logo1 en: {logo1_path}")

            if os.path.exists(logo2_path):
                context['logo2_base64'] = convertir_imagen_a_base64(logo2_path)

            # Renderizamos la plantilla HTML
            template = get_template(template_path)
            html = template.render(context)

            # Usar la función unificada para generar el nombre
            filename = ruta_pdf_curriculum(curriculum, "curriculo.pdf")
            
            # Ruta física completa para guardar
            file_path = os.path.join(settings.MEDIA_ROOT, filename)

            # Crear carpeta si no existe
            os.makedirs(os.path.dirname(file_path), exist_ok=True)

            # Callback para recursos estáticos
            def link_callback(uri, rel):
                if uri.startswith(settings.MEDIA_URL):
                    path = os.path.join(str(settings.MEDIA_ROOT), uri.replace(settings.MEDIA_URL, ""))
                elif uri.startswith(settings.STATIC_URL):
                    path = os.path.join(str(settings.STATIC_ROOT), uri.replace(settings.STATIC_URL, ""))
                elif uri.startswith('data:image'):
                    return uri  # Las imágenes base64 ya están incluidas
                else:
                    return uri

                if not os.path.isfile(path):
                    raise Exception(f"No se encontró el archivo: {path}")
                return path

            # Generar y GUARDAR el PDF en el servidor
            with open(file_path, "wb") as pdf_file:
                pisa_status = pisa.CreatePDF(html, dest=pdf_file, link_callback=link_callback)

            if pisa_status.err:
                logger.error(f"Error al generar PDF para curriculum ID {curriculum.id}")
                # Si falla, igual redirigimos pero el PDF no estará disponible
            else:
                # 🔹 Guardar la referencia del PDF en la base de datos
                curriculum.curriculo = filename
                curriculum.save(update_fields=['curriculo'])
                logger.info(f"PDF generado exitosamente: {file_path}")

            messages.success(
                    request,
                    '¡Formulario enviado correctamente! Tu CV fue generado con éxito.'
                )
            
            regenerar_pdf_curriculum(curriculum)

            # 🔹 REDIRIGIR A LA VISTA DE DESCARGA
            return redirect('descargar_cv', pk=curriculum.id)

        else:
            errores = {
                "preferencia": pref_form.errors,
                "personales": per_form.errors,
                "formacion": form_form.errors,
                "experiencia": exp_form.errors,
                "archivo": arch_form.errors
            }
            return JsonResponse({'error': 'Datos inválidos', 'detalles': errores}, status=400)

    return redirect('formulario')

# =====================================================
# 🔹 Vista: muestra la página con el botón de descarga
# =====================================================
def descargar_cv(request, pk):
    curriculum = get_object_or_404(Curriculum, pk=pk)

    if curriculum.curriculo:
        messages.success(
            request,
            'Tu currículum está listo para descargar.'
        )
    else:
        messages.warning(
            request,
            'El currículum fue guardado, pero aún no se pudo generar el PDF.'
        )

    return render(request, 'descargar_cv.html', {
        'curriculum': curriculum,
        'pdf_generado': bool(curriculum.curriculo)
    })

def descargar_cv_pdf(request, pk):
    """
    Descarga el PDF que ya fue generado previamente.
    Si no existe, lo genera en este momento.
    """
    curriculum = get_object_or_404(Curriculum, pk=pk)
    
    # Si el PDF ya fue generado, servirlo directamente
    if curriculum.curriculo:
        file_path = os.path.join(settings.MEDIA_ROOT, curriculum.curriculo)
        
        if os.path.exists(file_path):
            with open(file_path, "rb") as pdf_file:
                response = HttpResponse(pdf_file.read(), content_type='application/pdf')
                response['Content-Disposition'] = f'attachment; filename="{os.path.basename(curriculum.curriculo)}"'
                return response
        else:
            # El archivo no existe físicamente, regenerarlo
            logger.warning(f"PDF no encontrado en {file_path}, regenerando...")
    
    # Si llegamos aquí, hay que generar el PDF ahora
    template_path = 'plantilla_cv.html'
    
    # Preparar contexto con imágenes en base64
    context = {'curriculum': curriculum}
    
    # Convertir imagen de perfil a base64 si existe
    if curriculum.datos_personales.imagen:
        imagen_base64 = convertir_imagen_a_base64(curriculum.datos_personales.imagen.path)
        if imagen_base64:
            context['imagen_base64'] = imagen_base64
    
    # Convertir logos a base64
    logo1_path = os.path.join('static', 'IMG', 'logo_mm.png')
    logo2_path = os.path.join('static','IMG', 'logo_iso_municipalidad.png')

    if os.path.exists(logo1_path):
        context['logo1_base64'] = convertir_imagen_a_base64(logo1_path)
    else:
        logger.warning(f"No se encontró logo1 en: {logo1_path}")

    if os.path.exists(logo2_path):
        context['logo2_base64'] = convertir_imagen_a_base64(logo2_path)

    # Renderizamos la plantilla HTML
    template = get_template(template_path)
    html = template.render(context)

    # Usar la función unificada para generar el nombre
    filename = ruta_pdf_curriculum(curriculum, "curriculo.pdf")
    
    # Ruta física completa para guardar
    file_path = os.path.join(settings.MEDIA_ROOT, filename)

    # Crear carpeta si no existe
    os.makedirs(os.path.dirname(file_path), exist_ok=True)

    # Callback para recursos estáticos
    def link_callback(uri, rel):
        if uri.startswith(settings.MEDIA_URL):
            path = os.path.join(str(settings.MEDIA_ROOT), uri.replace(settings.MEDIA_URL, ""))
        elif uri.startswith(settings.STATIC_URL):
            path = os.path.join(str(settings.STATIC_ROOT), uri.replace(settings.STATIC_URL, ""))
        elif uri.startswith('data:image'):
            return uri  # Las imágenes base64 ya están incluidas
        else:
            return uri

        if not os.path.isfile(path):
            raise Exception(f"No se encontró el archivo: {path}")
        return path

    # Generar el PDF
    with open(file_path, "wb") as pdf_file:
        pisa_status = pisa.CreatePDF(html, dest=pdf_file, link_callback=link_callback)

    if pisa_status.err:
        return HttpResponse("Error al generar el PDF", status=500)

    # Guardar referencia en la base de datos
    curriculum.curriculo = filename
    curriculum.save(update_fields=['curriculo'])

    # Devolver el PDF
    with open(file_path, "rb") as pdf_file:
        response = HttpResponse(pdf_file.read(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{os.path.basename(filename)}"'
        return response

# =====================================================
# 🔹 Buscar CV por DNI
# =====================================================

def buscar_cv(request):
    """
    Permite al usuario buscar su CV ingresando DNI o Correo.
    Implementa medidas de seguridad para proteger el acceso a los CVs.
    """
    # Inicializar variables para el template
    mostrar_modal_correo = False
    dni_para_template = ''
    
    if request.method == 'POST':
        # Determinar qué tipo de búsqueda se está realizando
        busqueda_tipo = request.POST.get('busqueda_tipo', 'dni')
        
        if busqueda_tipo == 'dni':
            # Búsqueda por DNI (paso 1)
            dni = request.POST.get('dni', '').strip()
            
            if not dni:
                messages.error(request, 'Por favor ingresa tu DNI')
                return render(request, 'buscar_cv.html', {
                    'mostrar_modal_correo': False,
                    'dni_buscado': ''
                })
            
            # Limpiar el DNI
            dni_limpio = dni.replace('-', '').replace('.', '').replace(' ', '')
            
            if not dni_limpio.isdigit():
                messages.error(request, 'El DNI solo debe contener números')
                return render(request, 'buscar_cv.html', {
                    'mostrar_modal_correo': False,
                    'dni_buscado': ''
                })
            
            if len(dni_limpio) < 7 or len(dni_limpio) > 8:
                messages.error(request, 'El DNI debe tener entre 7 y 8 dígitos')
                return render(request, 'buscar_cv.html', {
                    'mostrar_modal_correo': False,
                    'dni_buscado': ''
                })
            
            # Buscar por DNI
            try:
                datos_personales = DatosPersonales.objects.get(cuit_dni=dni_limpio)
                
                # Buscar CV asociado
                curriculum = Curriculum.objects.filter(datos_personales=datos_personales).first()
                
                # Generar token de seguridad único
                import secrets
                auth_token = secrets.token_urlsafe(32)
                
                if curriculum:
                    # Guardar información completa en sesión
                    request.session.flush()  # Limpiar sesión anterior
                    request.session['curriculum_id'] = curriculum.pk
                    request.session['dni_buscado'] = dni_limpio
                    request.session['nombre_usuario'] = f"{datos_personales.nombre} {datos_personales.apellido}"
                    request.session['auth_token'] = auth_token
                    request.session.set_expiry(3600)  # 1 hora de sesión
                    
                    messages.success(
                        request,
                        f'¡Bienvenido/a {datos_personales.nombre} {datos_personales.apellido}! '
                        'Encontramos tu CV usando tu DNI.'
                    )
                    return redirect('editar_cv_menu', pk=curriculum.pk)
                else:
                    # Si no existe un CV asociado, guardar DNI en sesión
                    request.session.flush()
                    request.session['dni_buscado'] = dni_limpio
                    request.session['auth_token'] = auth_token
                    request.session.set_expiry(3600)
                    
                    messages.info(
                        request,
                        f'Encontramos tus datos personales con DNI {dni_limpio}, '
                        f'pero no tienes un CV creado aún. '
                        'Puedes crear uno nuevo ahora.'
                    )
                    return redirect(f'/formulario/crear/?dni={dni_limpio}')
                    
            except DatosPersonales.DoesNotExist:
                # Si no existe por DNI, mostrar opción para buscar por correo
                messages.warning(
                    request,
                    f'No encontramos un CV con DNI {dni_limpio}. '
                    'Si ya tienes un CV, puedes buscarlo con tu correo electrónico y fecha de nacimiento.'
                )
                
                # Guardar DNI en sesión para usarlo después
                request.session['dni_buscado'] = dni_limpio
                
                # 🔹 IMPORTANTE: Pasar las variables al template
                return render(request, 'buscar_cv.html', {
                    'mostrar_modal_correo': True,
                    'dni_buscado': dni_limpio  # Pasar directamente al template
                })
                
        elif busqueda_tipo == 'correo':
            # Búsqueda por correo (paso 2 - desde modal)
            correo = request.POST.get('correo', '').strip()
            fecha_nacimiento = request.POST.get('fecha_nacimiento', '').strip()
            
            # Obtener DNI del POST (viene del campo oculto en el modal)
            dni_del_modal = request.POST.get('dni_buscado', '').strip()
            
            if not correo:
                messages.error(request, 'Por favor ingresa tu correo electrónico')
                return render(request, 'buscar_cv.html', {
                    'mostrar_modal_correo': True,
                    'dni_buscado': dni_del_modal
                })
            
            if not fecha_nacimiento:
                messages.error(request, 'Por favor ingresa tu fecha de nacimiento')
                return render(request, 'buscar_cv.html', {
                    'mostrar_modal_correo': True,
                    'dni_buscado': dni_del_modal
                })
            
            # Validar formato correo
            import re
            if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', correo):
                messages.error(request, 'Por favor ingresa un correo electrónico válido')
                return render(request, 'buscar_cv.html', {
                    'mostrar_modal_correo': True,
                    'dni_buscado': dni_del_modal
                })
            
            try:
                # Convertir fecha de string a objeto date
                from datetime import datetime
                fecha_obj = datetime.strptime(fecha_nacimiento, '%Y-%m-%d').date()
                
                # Buscar por correo y fecha de nacimiento
                datos_personales = DatosPersonales.objects.get(
                    correo=correo,
                    nacimiento=fecha_obj
                )
                
                # Actualizar el DNI en la base de datos si no lo tiene
                if dni_del_modal and not datos_personales.cuit_dni:
                    datos_personales.cuit_dni = dni_del_modal
                    datos_personales.save(update_fields=['cuit_dni'])
                    messages.info(
                        request,
                        f'Se ha guardado tu DNI {dni_del_modal} en tu perfil para futuras búsquedas.'
                    )
                
                # Buscar CV asociado
                curriculum = Curriculum.objects.filter(datos_personales=datos_personales).first()
                
                # Generar token de seguridad único
                import secrets
                auth_token = secrets.token_urlsafe(32)
                
                if curriculum:
                    # Guardar información completa en sesión
                    request.session.flush()
                    request.session['curriculum_id'] = curriculum.pk
                    request.session['dni_buscado'] = datos_personales.cuit_dni or dni_del_modal
                    request.session['nombre_usuario'] = f"{datos_personales.nombre} {datos_personales.apellido}"
                    request.session['auth_token'] = auth_token
                    request.session.set_expiry(3600)
                    
                    messages.success(
                        request,
                        f'¡Bienvenido/a {datos_personales.nombre} {datos_personales.apellido}! '
                        'Encontramos tu CV usando tu correo electrónico.'
                    )
                    return redirect('editar_cv_menu', pk=curriculum.pk)
                else:
                    # Si no existe un CV asociado
                    request.session.flush()
                    request.session['dni_buscado'] = datos_personales.cuit_dni or dni_del_modal
                    request.session['correo_buscado'] = correo
                    request.session['auth_token'] = auth_token
                    request.session.set_expiry(3600)
                    
                    messages.info(
                        request,
                        f'Encontramos tus datos personales con correo {correo}, '
                        f'pero no tienes un CV creado aún. '
                        'Puedes crear uno nuevo ahora.'
                    )
                    return redirect(f'/formulario/crear/?correo={correo}')
                    
            except DatosPersonales.DoesNotExist:
                # Si no existe o fecha inválida
                messages.error(
                    request,
                    'No encontramos un CV con ese correo y fecha de nacimiento. '
                    'Verifica los datos o crea un nuevo CV.'
                )
                return render(request, 'buscar_cv.html', {
                    'mostrar_modal_correo': True,
                    'dni_buscado': dni_del_modal
                })
            
            except ValueError:
                messages.error(request, 'Formato de fecha inválido')
                return render(request, 'buscar_cv.html', {
                    'mostrar_modal_correo': True,
                    'dni_buscado': dni_del_modal
                })
    
    # Si es GET, limpiar sesión
    request.session.flush()
    
    return render(request, 'buscar_cv.html', {
        'mostrar_modal_correo': False,
        'dni_buscado': ''
    })

@csrf_exempt
def cerrar_sesion(request):
    """
    Cierra la sesión del usuario y redirige a la página de búsqueda
    """
    if request.method == 'POST':
        # Limpiar todas las variables de sesión
        request.session.flush()
        messages.success(request, 'Sesión cerrada correctamente. ¡Hasta pronto!')
    return redirect('buscar_cv')

# =====================================================
# 🔹 Menú de edición (seleccionar qué modificar)
# =====================================================
def calcular_progreso_cv(curriculum):
    """
    Calcula el porcentaje de completitud para cada sección del CV.
    Retorna un diccionario con los porcentajes y estado.
    """
    progreso = {
        'preferencia': {'porcentaje': 0, 'completo': False, 'campos_total': 2},
        'personales': {'porcentaje': 0, 'completo': False, 'campos_total': 13},  # Sin imagen
        'formacion': {'porcentaje': 0, 'completo': False, 'campos_total': 10},  # 🔹 CAMBIADO: 10 (5+5)
        'experiencia': {'porcentaje': 0, 'completo': False, 'campos_total': 12},  # 🔹 CAMBIADO: 12 (6+6)
        'archivo': {'porcentaje': 0, 'completo': False, 'campos_total': 1},
        'total': 0
    }
    
    # ============================================
    # 1. PREFERENCIA LABORAL (2 campos)
    # ============================================
    if curriculum.datos_preferencia:
        campos_completos = 0
        
        if curriculum.datos_preferencia.preferencia:
            campos_completos += 1
        if curriculum.datos_preferencia.situacion_laboral:
            campos_completos += 1
        
        progreso['preferencia']['porcentaje'] = int((campos_completos / 2) * 100)
        progreso['preferencia']['completo'] = campos_completos == 2
        progreso['preferencia']['campos_completos'] = campos_completos
    
    # ============================================
    # 2. DATOS PERSONALES (13 campos - sin imagen)
    # ============================================
    if curriculum.datos_personales:
        campos_completos = 0
        campos_personales = [
            'nombre', 'apellido', 'cuit_dni', 'nacimiento', 
            'genero', 'correo', 'barrio_ciudad', 'calle', 
            'numero', 'telefono', 'idioma'
        ]
        
        for campo in campos_personales:
            valor = getattr(curriculum.datos_personales, campo, None)
            if valor and str(valor).strip():
                campos_completos += 1
        
        # Aptitudes (1 campo - opcional pero cuenta si existe)
        if curriculum.datos_personales.aptitudes and curriculum.datos_personales.aptitudes.strip():
            campos_completos += 1
        
        # Calcular porcentaje (11 campos obligatorios + 1 aptitudes = 12)
        progreso['personales']['porcentaje'] = min(100, int((campos_completos / 12) * 100))
        progreso['personales']['completo'] = campos_completos >= 11  # Al menos los 11 obligatorios
        progreso['personales']['campos_completos'] = campos_completos
    
    # ============================================
    # 3. FORMACIÓN ACADÉMICA (10 campos - 5 por formación)
    # ============================================
    if curriculum.datos_formacion:
        campos_completos = 0
        
        # Primera formación (5 campos por formación completa)
        campos_formacion1 = ['institucion', 'especialidad', 'inicio', 'grado']
        for campo in campos_formacion1:
            valor = getattr(curriculum.datos_formacion, campo, None)
            if valor and str(valor).strip():
                campos_completos += 1
        
        # 🔹 Campo actual O fecha fin (uno de los dos debe estar)
        if curriculum.datos_formacion.campoActual or curriculum.datos_formacion.fin:
            campos_completos += 1
        
        # Segunda formación (opcional - max 5 campos adicionales)
        segunda_completa = False
        if curriculum.datos_formacion.institucion2 and curriculum.datos_formacion.institucion2.strip():
            campos_formacion2 = ['especialidad2', 'inicio2', 'grado2']
            campos_segunda = 0
            
            for campo in campos_formacion2:
                valor = getattr(curriculum.datos_formacion, campo, None)
                if valor and str(valor).strip():
                    campos_segunda += 1
            
            # 🔹 Campo actual2 O fecha fin2 (uno de los dos)
            if curriculum.datos_formacion.campoActual2 or curriculum.datos_formacion.fin2:
                campos_segunda += 1
            
            # Si tenemos al menos 4 de 5 campos, consideramos segunda formación completa
            if campos_segunda >= 4:
                segunda_completa = True
                campos_completos += 5  # Segunda formación completa (5 campos)
            elif campos_segunda > 0:
                campos_completos += campos_segunda  # Contar los campos que sí tiene
        
        # Calcular porcentaje (máximo 10 campos)
        progreso['formacion']['porcentaje'] = int((campos_completos / 10) * 100)
        progreso['formacion']['completo'] = campos_completos >= 5  # Al menos primera formación completa
        progreso['formacion']['campos_completos'] = campos_completos
        progreso['formacion']['segunda_completa'] = segunda_completa
    
    # ============================================
    # 4. EXPERIENCIA LABORAL (12 campos - 6 por experiencia)
    # ============================================
    if curriculum.datos_experiencia:
        campos_completos = 0
        
        # Primera experiencia (6 campos por experiencia completa)
        campos_experiencia1 = ['empresa', 'descripcion', 'tareas', 'desde', 'area_experiencia']
        for campo in campos_experiencia1:
            valor = getattr(curriculum.datos_experiencia, campo, None)
            if valor and str(valor).strip():
                campos_completos += 1
        
        # 🔹 Campo actual O fecha hasta (uno de los dos debe estar)
        if curriculum.datos_experiencia.campoActual3 or curriculum.datos_experiencia.hasta:
            campos_completos += 1
        
        # Segunda experiencia (opcional - max 6 campos adicionales)
        segunda_completa = False
        if curriculum.datos_experiencia.empresa2 and curriculum.datos_experiencia.empresa2.strip():
            campos_experiencia2 = ['descripcion2', 'desde2', 'area_experiencia2']
            campos_segunda = 0
            
            for campo in campos_experiencia2:
                valor = getattr(curriculum.datos_experiencia, campo, None)
                if valor and str(valor).strip():
                    campos_segunda += 1
            
            # 🔹 Campo actual4 O fecha hasta2 (uno de los dos)
            if curriculum.datos_experiencia.campoActual4 or curriculum.datos_experiencia.hasta2:
                campos_segunda += 1
            
            # Tareas2 es opcional, pero si existe suma
            if curriculum.datos_experiencia.tareas2 and curriculum.datos_experiencia.tareas2.strip():
                campos_segunda += 1
            
            # Si tenemos al menos 5 de 6 campos, consideramos segunda experiencia completa
            if campos_segunda >= 5:
                segunda_completa = True
                campos_completos += 6  # Segunda experiencia completa (6 campos)
            elif campos_segunda > 0:
                campos_completos += campos_segunda  # Contar los campos que sí tiene
        
        # Calcular porcentaje (máximo 12 campos)
        progreso['experiencia']['porcentaje'] = int((campos_completos / 12) * 100)
        progreso['experiencia']['completo'] = campos_completos >= 6  # Al menos primera experiencia completa
        progreso['experiencia']['campos_completos'] = campos_completos
        progreso['experiencia']['segunda_completa'] = segunda_completa
    
    # ============================================
    # 5. ARCHIVO CV (1 campo) - Opcional
    # ============================================
    if curriculum.archivos:
        progreso['archivo']['porcentaje'] = 100
        progreso['archivo']['completo'] = True
        progreso['archivo']['campos_completos'] = 1
    else:
        progreso['archivo']['porcentaje'] = 0
        progreso['archivo']['completo'] = False
        progreso['archivo']['campos_completos'] = 0
    
    # ============================================
    # CALCULAR TOTAL GENERAL
    # ============================================
    porcentajes = [
        progreso['preferencia']['porcentaje'],
        progreso['personales']['porcentaje'],
        progreso['formacion']['porcentaje'],
        progreso['experiencia']['porcentaje'],
        progreso['archivo']['porcentaje']
    ]
    
    # Ponderación: personales 30%, formación 25%, experiencia 25%, preferencia 15%, archivo 5%
    ponderaciones = [0.15, 0.30, 0.25, 0.25, 0.05]
    
    total_ponderado = sum(p * w for p, w in zip(porcentajes, ponderaciones))
    progreso['total'] = int(total_ponderado)
    
    return progreso

@verificar_propiedad_cv
def editar_cv_menu(request, pk):
    """
    Muestra un menú con las secciones del CV que se pueden editar
    """
    # Guardar curriculum ID en sesión si no está
    if 'curriculum_id' not in request.session or request.session['curriculum_id'] != pk:
        request.session['curriculum_id'] = pk
        request.session.set_expiry(604800)
    
    curriculum = get_object_or_404(Curriculum, pk=pk)
    
    # 🔹 CALCULAR PROGRESO DE CADA SECCIÓN
    progreso = calcular_progreso_cv(curriculum)
    
    # Verificar si el archivo PDF existe físicamente
    pdf_existe = False
    pdf_url = None
    
    if curriculum.curriculo:
        file_path = os.path.join(settings.MEDIA_ROOT, str(curriculum.curriculo))
        if os.path.exists(file_path):
            pdf_existe = True
            pdf_url = os.path.join(settings.MEDIA_URL, str(curriculum.curriculo))
    
    return render(request, 'editar_cv_menu.html', {
        'curriculum': curriculum,
        'progreso': progreso,  # 🔹 NUEVO: pasar el progreso al template
        'pdf_existe': pdf_existe,
        'pdf_url': pdf_url,
        'MEDIA_URL': settings.MEDIA_URL
    })
    
@csrf_exempt
def validar_parcial_edicion(request, pk):
    """
    Valida los datos del formulario de edición vía AJAX sin guardar.
    Similar a validar_parcial pero adaptado para edición.
    """
    seccion = request.GET.get('seccion')
    curriculum = get_object_or_404(Curriculum, pk=pk)

    form_map = {
        'preferencia': (PreferenciaForm, curriculum.datos_preferencia),
        'personales': (DatosPersonalesForm, curriculum.datos_personales),
        'formacion': (DatosFormacionForm, curriculum.datos_formacion),
        'experiencia': (DatosExperienciaForm, curriculum.datos_experiencia),
        'archivo': (ArchivoForm, curriculum),
    }

    if seccion not in form_map:
        return JsonResponse({'error': 'Sección inválida'}, status=400)

    form_class, instance = form_map[seccion]
    
    # Para datos personales, manejar caso especial de imagen
    if seccion == 'personales':
        # Crear copia mutable de POST
        post_data = request.POST.copy()
        files_data = request.FILES.copy()
        
        # Si se marca eliminar_imagen, eliminar la imagen actual
        if post_data.get('eliminar_imagen') == 'on' and instance.imagen:
            # Marcar imagen para eliminación
            instance.imagen.delete(save=False)
            # Remover cualquier archivo de imagen subido
            if 'imagen' in files_data:
                del files_data['imagen']
        
        form = form_class(post_data, files_data, instance=instance)
    elif seccion in ['personales', 'archivo']:
        form = form_class(request.POST, request.FILES, instance=instance)
    else:
        form = form_class(request.POST, instance=instance)
    
    if form.is_valid():
        return JsonResponse({'valid': True})
    else:
        errores = {}
        for campo, errores_campo in form.errors.items():
            errores[campo] = [str(e) for e in errores_campo]
        
        return JsonResponse({'valid': False, 'errors': errores})

@verificar_propiedad_cv
def editar_preferencia(request, pk):
    curriculum = get_object_or_404(Curriculum, pk=pk)
    preferencia = curriculum.datos_preferencia
    
    if request.method == 'POST':
        form = PreferenciaForm(request.POST, instance=preferencia)
        if form.is_valid():
            form.save()
            
            # 🔹 REGENERAR PDF
            regenerar_pdf_curriculum(curriculum, request) 
            
            messages.success(request, ' Preferencia actualizada correctamente')
            return redirect('editar_cv_menu', pk=pk)
    else:
        form = PreferenciaForm(instance=preferencia)
    
    return render(request, 'editar_seccion.html', {
        'form': form,
        'titulo': 'Editar Preferencia Laboral',
        'curriculum_id': pk
    })

@verificar_propiedad_cv
def editar_personales(request, pk):
    curriculum = get_object_or_404(Curriculum, pk=pk)
    personales = curriculum.datos_personales

    if request.method == 'POST':
        # 🔹 GUARDAR RUTA DE IMAGEN ANTERIOR ANTES DE PROCESAR EL FORM
        imagen_anterior_path = None
        if personales.imagen:
            imagen_anterior_path = personales.imagen.path  # Ruta física completa
            print(f"📌 Imagen anterior detectada: {imagen_anterior_path}")

        form = DatosPersonalesForm(
            request.POST,
            request.FILES,
            instance=personales
        )

        if form.is_valid():
            # 🔹 VERIFICAR SI HAY NUEVA IMAGEN
            nueva_imagen = request.FILES.get('imagen')

            # 💾 GUARDAR PRIMERO → Django aplica upload_to acá
            datos_personales = form.save()

            # 🔹 SI HUBO NUEVA IMAGEN Y HABÍA UNA ANTERIOR, ELIMINAR LA ANTERIOR
            if nueva_imagen and imagen_anterior_path:
                # Verificar que la ruta anterior existe físicamente
                if os.path.exists(imagen_anterior_path):
                    try:
                        os.remove(imagen_anterior_path)
                        print(f"🗑️ Imagen anterior eliminada: {imagen_anterior_path}")
                    except Exception as e:
                        print(f" Error al eliminar imagen anterior: {e}")
                else:
                    print(f" La imagen anterior ya no existe: {imagen_anterior_path}")

            # Verificar la nueva ruta guardada
            if datos_personales.imagen:
                print(f" Nueva imagen guardada en BD: {datos_personales.imagen.name}")
                print(f" Ruta física: {datos_personales.imagen.path}")
            else:
                print(f"ℹ No hay imagen (se mantuvo sin cambios)")

            # 🔹 REGENERAR PDF
            regenerar_pdf_curriculum(curriculum, request) 

            messages.success(
                request,
                ' Datos personales actualizados correctamente'
            )
            return redirect('editar_cv_menu', pk=pk)

    else:
        # 🔹 FORMATEAR DATOS PARA EL FORMULARIO
        initial_data = {}

        if personales.nacimiento:
            fecha_formateada = formatear_fecha_para_mysql(personales.nacimiento)
            if fecha_formateada:
                initial_data['nacimiento'] = fecha_formateada.strftime('%Y-%m-%d')

        if personales.aptitudes:
            aptitudes_lista = [
                apt.strip()
                for apt in personales.aptitudes.split(',')
                if apt.strip()
            ]
            initial_data['aptitudes'] = aptitudes_lista

        form = DatosPersonalesForm(
            instance=personales,
            initial=initial_data
        )

        # 🔹 CAMPOS READONLY
        readonly_fields = ['nombre', 'apellido', 'cuit_dni', 'nacimiento']
        for field in readonly_fields:
            form.fields[field].widget.attrs['readonly'] = True
            form.fields[field].widget.attrs['class'] = 'form-control readonly-field'

        # 🔹 Imagen opcional en edición
        form.fields['imagen'].required = False
        form.fields['imagen'].widget.attrs.pop('required', None)

    imagen_actual = personales.imagen if personales.imagen else None

    return render(request, 'editar_seccion.html', {
        'form': form,
        'titulo': 'Editar Datos Personales',
        'curriculum_id': pk,
        'tiene_archivos': True,
        'imagen_actual': imagen_actual,
        'modo_edicion': True
    })

@verificar_propiedad_cv
def editar_formacion(request, pk):
    curriculum = get_object_or_404(Curriculum, pk=pk)
    formacion = curriculum.datos_formacion
    
    if request.method == 'POST':
        form = DatosFormacionForm(request.POST, instance=formacion)
        if form.is_valid():
            form.save()
            
            # 🔹 REGENERAR PDF
            regenerar_pdf_curriculum(curriculum, request) 
            
            messages.success(request, ' Formación actualizada correctamente')
            return redirect('editar_cv_menu', pk=pk)
    else:
        # Determinar si hay segunda formación existente
        tiene_segunda = bool(formacion.institucion2 and formacion.institucion2.strip())
        
        def format_date(date_obj):
            if date_obj:
                return date_obj.strftime('%Y-%m-%d')
            return ''
        
        initial_data = {
            'institucion': formacion.institucion,
            'especialidad': formacion.especialidad,
            'inicio': format_date(formacion.inicio),
            'fin': format_date(formacion.fin),
            'grado': formacion.grado,
            'campoActual': formacion.campoActual,
            
            'institucion2': formacion.institucion2,
            'especialidad2': formacion.especialidad2,
            'inicio2': format_date(formacion.inicio2),
            'fin2': format_date(formacion.fin2),
            'grado2': formacion.grado2,
            'campoActual2': formacion.campoActual2,
        }
        
        form = DatosFormacionForm(initial=initial_data, instance=formacion)
    
    return render(request, 'editar_seccion.html', {
        'form': form,
        'titulo': 'Editar Formación Académica',
        'curriculum_id': pk,
        'tiene_segunda': tiene_segunda,
        'modo_edicion': True,
        'seccion': 'formacion'  # 🔹 NUEVO: Identificar la sección
    })

@verificar_propiedad_cv
def editar_experiencia(request, pk):

    curriculum = get_object_or_404(Curriculum, pk=pk)
    experiencia = curriculum.datos_experiencia
    
    if request.method == 'POST':
        form = DatosExperienciaForm(request.POST, instance=experiencia)
        if form.is_valid():
            form.save()
            
            # 🔹 REGENERAR PDF
            regenerar_pdf_curriculum(curriculum, request) 
            
            messages.success(request, '✅ Experiencia actualizada correctamente')
            return redirect('editar_cv_menu', pk=pk)
    else:
        # Determinar si hay segunda experiencia existente
        tiene_segunda = bool(experiencia.empresa2 and experiencia.empresa2.strip())
        
        def format_date(date_obj):
            if date_obj:
                return date_obj.strftime('%Y-%m-%d')
            return ''
        
        initial_data = {
            'empresa': experiencia.empresa,
            'descripcion': experiencia.descripcion,
            'tareas': experiencia.tareas,
            'desde': format_date(experiencia.desde),
            'hasta': format_date(experiencia.hasta),
            'area_experiencia': experiencia.area_experiencia,
            'campoActual3': experiencia.campoActual3,
            
            'empresa2': experiencia.empresa2,
            'descripcion2': experiencia.descripcion2,
            'tareas2': experiencia.tareas2,
            'desde2': format_date(experiencia.desde2),
            'hasta2': format_date(experiencia.hasta2),
            'area_experiencia2': experiencia.area_experiencia2,
            'campoActual4': experiencia.campoActual4,
        }
        
        form = DatosExperienciaForm(initial=initial_data, instance=experiencia)
    
    return render(request, 'editar_seccion.html', {
        'form': form,
        'titulo': 'Editar Experiencia Laboral',
        'curriculum_id': pk,
        'tiene_segunda': tiene_segunda,
        'modo_edicion': True,
        'seccion': 'experiencia'  # 🔹 NUEVO: Identificar la sección
    })

@verificar_propiedad_cv
def editar_archivo(request, pk):
    curriculum = get_object_or_404(Curriculum, pk=pk)
    
    # 🔹 GUARDAR RUTA DEL ARCHIVO ANTERIOR ANTES DE PROCESAR EL FORM
    archivo_anterior_path = None
    if curriculum.archivos:
        archivo_anterior_path = curriculum.archivos.path
        print(f"📌 Archivo anterior detectado: {archivo_anterior_path}")
    
    if request.method == 'POST':
        form = ArchivoForm(request.POST, request.FILES, instance=curriculum)
        
        if form.is_valid():
            # 🔹 VERIFICAR SI SE MARCA ELIMINAR
            eliminar_archivo = form.cleaned_data.get('eliminar_archivo', False)
            nuevo_archivo = request.FILES.get('archivos')
            
            # 💾 GUARDAR PRIMERO
            curriculum_actualizado = form.save()
            
            # 🔹 ELIMINAR ARCHIVO ANTERIOR SI:
            # 1. Se marca eliminar (con o sin nuevo archivo)
            # 2. Se sube nuevo archivo (reemplazo)
            if (eliminar_archivo or nuevo_archivo) and archivo_anterior_path:
                if os.path.exists(archivo_anterior_path):
                    try:
                        os.remove(archivo_anterior_path)
                        print(f"🗑️ Archivo anterior eliminado: {archivo_anterior_path}")
                        
                        # Si se marca eliminar sin subir nuevo, limpiar el campo
                        if eliminar_archivo and not nuevo_archivo:
                            curriculum_actualizado.archivos = None
                            curriculum_actualizado.save(update_fields=['archivos'])
                            print(f"🗑️ Archivo eliminado de la base de datos")
                    except Exception as e:
                        print(f" Error al eliminar archivo anterior: {e}")
                else:
                    print(f" El archivo anterior ya no existe: {archivo_anterior_path}")
            
            # 🔹 REGENERAR PDF
            regenerar_pdf_curriculum(curriculum, request) 
            
            if eliminar_archivo and not nuevo_archivo:
                messages.success(request, ' Archivo eliminado correctamente')
            else:
                messages.success(request, ' Archivo actualizado correctamente')
            
            return redirect('editar_cv_menu', pk=pk)
    else:
        form = ArchivoForm(instance=curriculum)
    
    archivo_actual = None
    if curriculum.archivos:
        archivo_actual = curriculum.archivos.name
    
    return render(request, 'editar_seccion.html', {
        'form': form,
        'titulo': 'Actualizar Archivo CV',
        'curriculum_id': pk,
        'curriculum': curriculum,
        'tiene_archivos': True,
        'archivo_actual': archivo_actual,
        'modo_edicion': True
    })

# 🔹 FUNCIÓN AUXILIAR PARA REGENERAR PDF
def regenerar_pdf_curriculum(curriculum, request=None):
    """
    Regenera el PDF del curriculum después de una edición.
    Puede recibir un request opcional para logging o contexto adicional.
    """
    try:
        template_path = 'plantilla_cv.html'
        
        # Preparar contexto
        context = {'curriculum': curriculum}
        
        # Convertir imagen de perfil a base64 si existe
        if curriculum.datos_personales.imagen:
            try:
                imagen_base64 = convertir_imagen_a_base64(curriculum.datos_personales.imagen.path)
                if imagen_base64:
                    context['imagen_base64'] = imagen_base64
            except Exception as e:
                logger.error(f"Error al convertir imagen a base64: {str(e)}")
        
        # Convertir logos a base64
        logo1_path = os.path.join(settings.BASE_DIR, 'static', 'IMG', 'logo_mm.png')
        logo2_path = os.path.join(settings.BASE_DIR, 'static', 'IMG', 'logo_iso_municipalidad.png')

        if os.path.exists(logo1_path):
            try:
                context['logo1_base64'] = convertir_imagen_a_base64(logo1_path)
            except Exception as e:
                logger.error(f"Error al convertir logo1: {str(e)}")
        
        if os.path.exists(logo2_path):
            try:
                context['logo2_base64'] = convertir_imagen_a_base64(logo2_path)
            except Exception as e:
                logger.error(f"Error al convertir logo2: {str(e)}")

        # Renderizar plantilla
        template = get_template(template_path)
        html = template.render(context)

        # Generar nombre de archivo
        filename = ruta_pdf_curriculum(curriculum, "curriculo.pdf")
        
        # Ruta física completa
        file_path = os.path.join(settings.MEDIA_ROOT, filename)

        # Crear carpeta si no existe
        os.makedirs(os.path.dirname(file_path), exist_ok=True)

        # Callback para recursos estáticos
        def link_callback(uri, rel):
            if uri.startswith(settings.MEDIA_URL):
                path = os.path.join(str(settings.MEDIA_ROOT), uri.replace(settings.MEDIA_URL, ""))
            elif uri.startswith(settings.STATIC_URL):
                path = os.path.join(str(settings.STATICFILES_DIRS[0] if settings.STATICFILES_DIRS else settings.BASE_DIR), 
                                   uri.replace(settings.STATIC_URL, ""))
            elif uri.startswith('data:image'):
                return uri
            else:
                return uri

            if not os.path.isfile(path):
                # Intentar buscar en BASE_DIR/static
                alt_path = os.path.join(settings.BASE_DIR, 'static', uri.replace(settings.STATIC_URL, ""))
                if os.path.isfile(alt_path):
                    return alt_path
                raise Exception(f"No se encontró el archivo: {path}")
            return path

        # Generar PDF
        with open(file_path, "wb") as pdf_file:
            pisa_status = pisa.CreatePDF(html, dest=pdf_file, link_callback=link_callback)

        if not pisa_status.err:
            # Guardar referencia en la base de datos
            curriculum.curriculo = filename
            curriculum.save(update_fields=['curriculo'])
            logger.info(f"PDF regenerado exitosamente: {file_path}")
            return True
        else:
            logger.error(f"Error al regenerar PDF para curriculum ID {curriculum.id}")
            return False
            
    except Exception as e:
        logger.error(f"Excepción al regenerar PDF: {str(e)}")
        return False

def ofertas_laborales(request):
    """
    Vista pública de ofertas laborales - Solo muestra ofertas ACTIVAS
    """
    # 🔹 SOLO OFERTAS ACTIVAS
    ofertas = OfertaLaboral.objects.filter(estado='activa').order_by('-fecha_publicacion')
    
    categoria_filtro = request.GET.get('categoria')
    if categoria_filtro and categoria_filtro != 'todos':
        ofertas = ofertas.filter(categoria=categoria_filtro)
    
    # Paginación
    paginator = Paginator(ofertas, 9)
    page = request.GET.get('page', 1)
    
    try:
        ofertas_paginadas = paginator.page(page)
    except (EmptyPage, PageNotAnInteger):
        ofertas_paginadas = paginator.page(1)
    
    # Obtener categorías para filtros
    categorias = DatosPreferencia.OPCIONES_PREFERENCIA
    
    context = {
        'ofertas': ofertas_paginadas,
        'categorias': categorias,
        'categoria_filtro': categoria_filtro,
        'total_ofertas': ofertas.count(),
        'ya_postulados': [],  # Lógica para usuarios logueados
    }
    
    return render(request, 'ofertas_laborales.html', context)

# ============================================================
# POSTULACIONES
# ============================================================
@verificar_propiedad_cv
def postularse(request, oferta_id):
    oferta = get_object_or_404(OfertaLaboral, pk=oferta_id)

    if not oferta.esta_activa():
        messages.error(request, ' Esta oferta ya no está disponible para postulaciones.')
        return redirect('ofertas_laborales')

    # Usar curriculum_id de sesión (así lo maneja tu proyecto)
    curriculum_id = request.session.get('curriculum_id')
    if not curriculum_id:
        messages.warning(request, ' Debés buscar o ir al Formulario para crear o cargar tu CV antes de postularte.')
        return redirect('buscar_cv')

    curriculum = Curriculum.objects.filter(pk=curriculum_id).select_related(
        'datos_personales', 'datos_preferencia'
    ).first()

    if not curriculum:
        messages.warning(request, ' No encontramos tu CV. Por favor buscalo primero.')
        return redirect('buscar_cv')

    # Verificar si ya se postuló
    ya_postulado = Postulacion.objects.filter(oferta=oferta, curriculum=curriculum).exists()
    if ya_postulado:
        messages.info(request, ' Ya te postulaste a esta oferta.')
        return redirect('mis_postulaciones')

    if request.method == 'POST':
        mensaje = request.POST.get('mensaje', '').strip()

        Postulacion.objects.create(
            oferta=oferta,
            curriculum=curriculum,
            mensaje=mensaje,
            estado='pendiente'
        )
        oferta.incrementar_postulaciones()

        messages.success(request, f' ¡Te postulaste exitosamente a "{oferta.titulo}"!')
        return redirect('mis_postulaciones')

    context = {
        'oferta': oferta,
        'curriculum': curriculum,
    }
    return render(request, 'postularse.html', context)

@verificar_propiedad_cv
def mis_postulaciones(request):
    """
    Muestra las postulaciones activas (no archivadas) del usuario
    """
    curriculum_id = request.session.get('curriculum_id')
    if not curriculum_id:
        messages.warning(request, '⚠️ Debés buscar tu CV primero.')
        return redirect('buscar_cv')

    curriculum = Curriculum.objects.filter(pk=curriculum_id).first()
    if not curriculum:
        messages.warning(request, '⚠️ No encontramos tu CV.')
        return redirect('buscar_cv')

    # 🔹 FILTRAR: Solo postulaciones NO archivadas
    postulaciones_qs = Postulacion.objects.filter(
        curriculum=curriculum,
        archivada=False  # Solo mostrar las no archivadas
    ).select_related('oferta').order_by('-fecha_postulacion')

    paginator = Paginator(postulaciones_qs, 6)
    page = request.GET.get('page', 1)
    try:
        postulaciones = paginator.page(page)
    except (EmptyPage, PageNotAnInteger):
        postulaciones = paginator.page(1)

    # Contadores para la barra de estadísticas (solo no archivadas)
    context = {
        'postulaciones': postulaciones,
        'curriculum': curriculum,
        'paginator': paginator,
        'page_obj': postulaciones,
        'postulaciones_pendientes': postulaciones_qs.filter(estado='pendiente').count(),
        'postulaciones_revision': postulaciones_qs.filter(estado='en_revision').count(),
        'postulaciones_contratado': postulaciones_qs.filter(estado='contratado').count(),
        'total_activas': postulaciones_qs.count(),
        'total_archivadas': Postulacion.objects.filter(curriculum=curriculum, archivada=True).count(),
    }
    return render(request, 'mis_postulaciones.html', context)

@verificar_propiedad_cv
def cancelar_postulacion(request, postulacion_id):
    """
    Archiva la postulación en lugar de eliminarla
    """
    curriculum_id = request.session.get('curriculum_id')
    if not curriculum_id:
        return redirect('buscar_cv')

    curriculum = Curriculum.objects.filter(pk=curriculum_id).first()
    if not curriculum:
        return redirect('buscar_cv')

    postulacion = get_object_or_404(Postulacion, pk=postulacion_id, curriculum=curriculum)

    if postulacion.estado == 'pendiente':
        oferta = postulacion.oferta
        oferta_titulo = oferta.titulo
        
        # 🔹 ARCHIVAR en lugar de eliminar
        postulacion.archivar()
        
        # Reducir el contador de postulaciones de la oferta
        if oferta.postulaciones > 0:
            oferta.postulaciones -= 1
            oferta.save(update_fields=['postulaciones'])
            
        messages.success(request, f'✅ Postulación a "{oferta_titulo}" archivada correctamente.')
    else:
        messages.error(request, '❌ No podés archivar una postulación que ya está siendo procesada.')

    return redirect('mis_postulaciones')

@verificar_propiedad_cv
def postulaciones_archivadas(request):
    """
    Vista para ver y gestionar postulaciones archivadas
    """
    curriculum_id = request.session.get('curriculum_id')
    if not curriculum_id:
        return redirect('buscar_cv')

    curriculum = Curriculum.objects.filter(pk=curriculum_id).first()
    
    # Obtener postulaciones archivadas
    postulaciones_archivadas = Postulacion.objects.filter(
        curriculum=curriculum,
        archivada=True
    ).select_related('oferta').order_by('-fecha_archivado')

    # Paginación
    paginator = Paginator(postulaciones_archivadas, 10)
    page = request.GET.get('page', 1)
    try:
        postulaciones = paginator.page(page)
    except (EmptyPage, PageNotAnInteger):
        postulaciones = paginator.page(1)

    context = {
        'postulaciones': postulaciones,
        'curriculum': curriculum,
        'paginator': paginator,
        'page_obj': postulaciones,
        'total_archivadas': postulaciones_archivadas.count(),
    }
    return render(request, 'postulaciones_archivadas.html', context)


@verificar_propiedad_cv
def restaurar_postulacion(request, postulacion_id):
    """
    Restaura una postulación archivada
    """
    curriculum_id = request.session.get('curriculum_id')
    curriculum = Curriculum.objects.filter(pk=curriculum_id).first()
    
    postulacion = get_object_or_404(Postulacion, pk=postulacion_id, curriculum=curriculum, archivada=True)
    
    if request.method == 'POST':
        # Verificar si la oferta sigue activa
        oferta = postulacion.oferta
        if oferta.esta_activa() and postulacion.estado == 'pendiente':
            # Incrementar contador de postulaciones
            oferta.postulaciones += 1
            oferta.save(update_fields=['postulaciones'])
        
        postulacion.desarchivar()
        messages.success(request, f'✅ Postulación a "{postulacion.oferta.titulo}" restaurada correctamente.')
        
    return redirect('postulaciones_archivadas')


@verificar_propiedad_cv
def eliminar_postulacion_permanente(request, postulacion_id):
    """
    Elimina permanentemente una postulación archivada
    """
    curriculum_id = request.session.get('curriculum_id')
    curriculum = Curriculum.objects.filter(pk=curriculum_id).first()
    
    postulacion = get_object_or_404(Postulacion, pk=postulacion_id, curriculum=curriculum, archivada=True)
    
    if request.method == 'POST':
        oferta_titulo = postulacion.oferta.titulo
        postulacion.delete()
        messages.success(request, f'✅ Postulación a "{oferta_titulo}" eliminada permanentemente.')
        
    return redirect('postulaciones_archivadas')