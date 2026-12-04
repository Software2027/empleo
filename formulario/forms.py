from django import forms
from django.core.validators import RegexValidator
import re
from .models import (
    DatosPreferencia, DatosPersonales,
    DatosFormacion, DatosExperiencia, Curriculum
)

# Validadores personalizados
solo_letras = RegexValidator(
    r'^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+$',
    'Este campo solo puede contener letras y espacios.'
)

solo_numeros = RegexValidator(
    r'^[0-9]+$',
    'Este campo solo puede contener números.'
)

def validar_edad(value):
    if value < 18 or value > 100:
        raise forms.ValidationError('La edad debe ser mayor a 18 años')

def validar_fecha_futura(value):
    from django.utils import timezone
    if value > timezone.now().date():
        raise forms.ValidationError('La fecha no puede ser futura.')

def validar_nombre_apellido(value):
    if len(value.strip()) < 2:
        raise forms.ValidationError('Este campo debe tener al menos 2 caracteres.')
    if any(char.isdigit() for char in value):
        raise forms.ValidationError('No se permiten números en este campo.')

# PASO 1 - Seleccionar Preferencia
class PreferenciaForm(forms.ModelForm):
    class Meta:
        model = DatosPreferencia
        fields = ['preferencia', 'situacion_laboral']  
        widgets = {
            'preferencia': forms.Select(attrs={
                'class': 'form-control select-general',
                'id': 'preferencia',
                'required': 'true'
            }),
            'situacion_laboral': forms.Select(attrs={
                'class': 'form-control select-general',
                'id': 'situacion_laboral',
                'required': 'true'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['preferencia'].required = True
        self.fields['situacion_laboral'].required = True 

    def clean_preferencia(self):
        preferencia = self.cleaned_data.get('preferencia')
        if not preferencia:
            raise forms.ValidationError('Debes seleccionar una preferencia laboral.')
        return preferencia

    def clean_situacion_laboral(self): 
        situacion_laboral = self.cleaned_data.get('situacion_laboral')
        if not situacion_laboral:
            raise forms.ValidationError('Debes seleccionar tu situación laboral.')
        return situacion_laboral
 

# PASO 2 - Datos Personales
class DatosPersonalesForm(forms.ModelForm):
    aptitudes = forms.MultipleChoiceField(
        choices=DatosPersonales.APTITUDES,
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label="Aptitudes"
    )

    class Meta:
        model = DatosPersonales
        fields = [
            'nombre', 'apellido', 'cuit_dni', 'imagen', 'nacimiento', 'genero', 'correo',
            'barrio_ciudad', 'calle', 'numero', 'telefono',
            'idioma', 'aptitudes'
        ]
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'required': 'true'}),
            'apellido': forms.TextInput(attrs={'class': 'form-control', 'required': 'true'}),
            'cuit_dni': forms.TextInput(attrs={'class': 'form-control'}),
            'imagen': forms.FileInput(attrs={'class': 'form-control', 'required': 'true'}),
            'nacimiento': forms.DateInput(attrs={'class': 'form-control', 'type': 'date', 'required': 'true'}),
            'genero': forms.Select(attrs={'class': 'form-control', 'required': 'true'}),
            'correo': forms.EmailInput(attrs={'class': 'form-control', 'required': 'true'}),
            'barrio_ciudad': forms.Select(attrs={'class': 'form-control select-general', 'required': 'true'}),
            'calle': forms.TextInput(attrs={'class': 'form-control', 'required': 'true'}),
            'numero': forms.TextInput(attrs={'class': 'form-control', 'required': 'true'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control', 'required': 'true'}),
            'idioma': forms.Select(attrs={'class': 'form-control', 'required': 'true'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Campos requeridos
        self.fields['nombre'].required = True
        self.fields['apellido'].required = True
        self.fields['cuit_dni'].required = True
        self.fields['nacimiento'].required = True
        self.fields['imagen'].required = True
        self.fields['genero'].required = True
        self.fields['correo'].required = True
        self.fields['barrio_ciudad'].required = True
        self.fields['calle'].required = True
        self.fields['numero'].required = True
        self.fields['telefono'].required = True
        self.fields['idioma'].required = True
        
        # Campos opcionales
        self.fields['aptitudes'].required = False

        # Agregar validadores
        self.fields['nombre'].validators.append(validar_nombre_apellido)
        self.fields['apellido'].validators.append(validar_nombre_apellido)
        self.fields['telefono'].validators.append(solo_numeros)

    def clean_nombre(self):
        nombre = self.cleaned_data.get('nombre', '').strip()
        if len(nombre) < 2:
            raise forms.ValidationError('El nombre debe tener al menos 2 caracteres.')
        if any(char.isdigit() for char in nombre):
            raise forms.ValidationError('El nombre no puede contener números.')
        return nombre

    def clean_apellido(self):
        apellido = self.cleaned_data.get('apellido', '').strip()
        if len(apellido) < 2:
            raise forms.ValidationError('El apellido debe tener al menos 2 caracteres.')
        if any(char.isdigit() for char in apellido):
            raise forms.ValidationError('El apellido no puede contener números.')
        return apellido
    
    def clean_cuit_dni(self):
        cuit_dni = self.cleaned_data.get('cuit_dni')
        
        # 🔹 FIX: Manejar caso cuando viene None
        if cuit_dni is None:
            cuit_dni = ''
        
        # Convertir a string y limpiar
        cuit_dni = str(cuit_dni).strip()

        if not cuit_dni:
            raise forms.ValidationError('El DNI es obligatorio.')

        # Limpiar formato (eliminar espacios, puntos, guiones)
        cuit_dni = cuit_dni.replace('-', '').replace('.', '').replace(' ', '')

        if not cuit_dni.isdigit():
            raise forms.ValidationError('El DNI debe contener solo números.')

        # Validar longitud (7-8 dígitos)
        if len(cuit_dni) < 7 or len(cuit_dni) > 8:
            raise forms.ValidationError('El DNI debe tener entre 7 y 8 dígitos.')

        # Verificar duplicados
        queryset = DatosPersonales.objects.filter(cuit_dni=cuit_dni)
        if self.instance.pk:
            queryset = queryset.exclude(pk=self.instance.pk)
        
        if queryset.exists():
            raise forms.ValidationError('Ya existe un registro con este DNI.')

        return cuit_dni

    def clean_telefono(self):
        telefono = self.cleaned_data.get('telefono')
        
        # 🔹 FIX: Manejar caso cuando viene None
        if telefono is None:
            telefono = ''
        
        telefono = str(telefono).strip()

        if not telefono:
            raise forms.ValidationError('El teléfono es obligatorio.')

        # Limpiar formato
        telefono = telefono.replace('-', '').replace('(', '').replace(')', '').replace(' ', '')

        if not telefono.isdigit():
            raise forms.ValidationError('El teléfono solo puede contener números.')

        # Validar exactamente 10 dígitos
        if len(telefono) != 10:
            raise forms.ValidationError('El teléfono debe tener exactamente 10 dígitos (ej: 1123456789).')

        # Validar teléfono único
        queryset = DatosPersonales.objects.filter(telefono=telefono)
        if self.instance.pk:
            queryset = queryset.exclude(pk=self.instance.pk)
        
        if queryset.exists():
            raise forms.ValidationError('Ya existe un registro con este número de teléfono.')

        return telefono
    
    def clean_nacimiento(self):
        nacimiento = self.cleaned_data.get('nacimiento')
        
        # Si es string, formatearla usando la función de utils
        if isinstance(nacimiento, str):
            from .utils import formatear_fecha_para_mysql
            nacimiento = formatear_fecha_para_mysql(nacimiento)
        
        if nacimiento:
            from django.utils import timezone
            from datetime import date
            hoy = timezone.now().date()
            edad = hoy.year - nacimiento.year - ((hoy.month, hoy.day) < (nacimiento.month, nacimiento.day))
            if edad < 18:
                raise forms.ValidationError('Debes tener al menos 18 años.')
            if nacimiento > hoy:
                raise forms.ValidationError('La fecha de nacimiento no puede ser futura.')
        return nacimiento
    
    def clean_imagen(self):
        """
        Validación de imagen en DatosPersonalesForm
        """
        imagen = self.cleaned_data.get('imagen')
        
        # 🔹 CASO EDICIÓN: Si no hay imagen nueva, mantener la actual
        if not imagen and self.instance and self.instance.pk:
            # Estamos editando y no se subió nueva imagen
            # Retornar la imagen actual (NO False ni None)
            return self.instance.imagen
        
        # 🔹 CASO CREACIÓN: La imagen es requerida
        if not imagen and not (self.instance and self.instance.pk):
            raise forms.ValidationError('La imagen es requerida.')
        
        # 🔹 CASO: Hay imagen nueva (creación o reemplazo)
        if imagen:
            # Validar tipo
            if not imagen.name.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.bmp')):
                raise forms.ValidationError('Solo se permiten imágenes (JPG, JPEG, PNG, GIF, BMP).')
            
            # Validar tamaño (2MB)
            if imagen.size > 2 * 1024 * 1024:
                size_mb = imagen.size / (1024 * 1024)
                raise forms.ValidationError(
                    f'La imagen es demasiado grande ({size_mb:.1f} MB). '
                    f'El tamaño máximo permitido es 2 MB.'
                )
            
            # 🔹 Retornar la nueva imagen
            # Django llamará automáticamente a upload_to (ruta_imagen_perfil)
            # que generará: 'imagenes/nombre_apellido_id.ext'
            return imagen
        
        # 🔹 Fallback: mantener imagen actual si existe
        if self.instance and self.instance.pk and self.instance.imagen:
            return self.instance.imagen
            
        return None

    def clean_aptitudes(self):
        aptitudes = self.cleaned_data.get('aptitudes')

        # Si el campo está vacío o viene como string vacío
        if not aptitudes:
            return ''

        # Si el valor viene como string (por validaciones parciales o Ajax)
        if isinstance(aptitudes, str):
            # Separar por comas si viene del backend convertido a texto
            aptitudes = [a.strip() for a in aptitudes.split(',') if a.strip()]

        # Validar que las aptitudes estén dentro de las opciones válidas
        valid_choices = [choice[0] for choice in DatosPersonales.APTITUDES]
        for a in aptitudes:
            if a not in valid_choices:
                raise forms.ValidationError(f"'{a}' no es una opción válida de aptitud.")

        # Guardar como texto separado por comas en la base de datos
        return ', '.join(aptitudes)


# PASO 3 - Formación Académica
class DatosFormacionForm(forms.ModelForm):
    class Meta:
        model = DatosFormacion
        fields = [
            'institucion', 'especialidad', 'inicio', 'fin', 'campoActual', 'grado',
            'institucion2', 'especialidad2', 'inicio2', 'fin2', 'campoActual2', 'grado2',
        ]
        widgets = {
            'institucion': forms.TextInput(attrs={'class': 'form-control', 'required': 'true'}),
            'especialidad': forms.Select(choices=DatosFormacion.ESPECIALIDADES, attrs={'class': 'form-control', 'required': 'true'}),
            'inicio': forms.DateInput(attrs={'type': 'date', 'class': 'form-control', 'required': 'true'}),
            'fin': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'campoActual': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'grado': forms.Select(choices=DatosFormacion.GRADOS, attrs={'class': 'form-control', 'required': 'true'}),

            'institucion2': forms.TextInput(attrs={'class': 'form-control'}),
            'especialidad2': forms.Select(choices=DatosFormacion.ESPECIALIDADES, attrs={'class': 'form-control'}),
            'inicio2': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'fin2': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'campoActual2': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'grado2': forms.Select(choices=DatosFormacion.GRADOS, attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Campos requeridos para la primera formación
        self.fields['institucion'].required = True
        self.fields['especialidad'].required = True
        self.fields['inicio'].required = True
        self.fields['grado'].required = True
        
        # Campos opcionales para la primera formación
        self.fields['fin'].required = False
        self.fields['campoActual'].required = False
        
        # Segunda formación completamente opcional
        self.fields['institucion2'].required = False
        self.fields['especialidad2'].required = False
        self.fields['inicio2'].required = False
        self.fields['fin2'].required = False
        self.fields['campoActual2'].required = False
        self.fields['grado2'].required = False

    def clean_institucion(self):
        institucion = self.cleaned_data.get('institucion', '').strip()
        if len(institucion) < 2:
            raise forms.ValidationError('El nombre de la institución debe tener al menos 2 caracteres.')
        return institucion

    def clean(self):
        cleaned_data = super().clean()
        
        # ============================================
        # VALIDACIÓN PRIMERA FORMACIÓN
        # ============================================
        self._validar_formacion(
            cleaned_data=cleaned_data,
            institucion_key='institucion',
            inicio_key='inicio',
            fin_key='fin',
            campo_actual_key='campoActual',
            numero='primera'
        )
        
        # ============================================
        # VALIDACIÓN SEGUNDA FORMACIÓN (solo si existe)
        # ============================================
        institucion2 = cleaned_data.get('institucion2')
        if institucion2 and institucion2.strip():
            # Si hay institución2, validar todo lo demás
            inicio2 = cleaned_data.get('inicio2')
            if not inicio2:
                raise forms.ValidationError({
                    'inicio2': 'Si completas la segunda formación, la fecha de inicio es requerida.'
                })
            
            self._validar_formacion(
                cleaned_data=cleaned_data,
                institucion_key='institucion2',
                inicio_key='inicio2',
                fin_key='fin2',
                campo_actual_key='campoActual2',
                numero='segunda'
            )
        else:
            # Si no hay institución2, limpiar otros campos
            cleaned_data['especialidad2'] = None
            cleaned_data['inicio2'] = None
            cleaned_data['fin2'] = None
            cleaned_data['grado2'] = None
            cleaned_data['campoActual2'] = False

        return cleaned_data
    
    def _validar_formacion(self, cleaned_data, institucion_key, inicio_key, fin_key, campo_actual_key, numero):
        """
        Valida la lógica de fechas y campo actual para una formación.
        
        Reglas:
        1. Si NO hay fecha fin → DEBE estar marcado como actual
        2. Si hay fecha fin → NO debe estar marcado como actual
        3. Si está marcado como actual → NO debe haber fecha fin
        4. Si hay fecha inicio y fin → inicio debe ser menor que fin
        """
        inicio = cleaned_data.get(inicio_key)
        fin = cleaned_data.get(fin_key)
        campo_actual = cleaned_data.get(campo_actual_key)
        
        # Convertir valores string a boolean si vienen del frontend
        if isinstance(campo_actual, str):
            campo_actual = campo_actual.lower() in ['true', '1', 'on', 'yes']
            cleaned_data[campo_actual_key] = campo_actual
        
        # Normalizar valores None/empty string
        tiene_fecha_fin = bool(fin)
        
        # REGLA 1 y 2: Si NO hay fecha fin → DEBE estar actual | Si hay fecha fin → NO debe estar actual
        if not tiene_fecha_fin and not campo_actual:
            raise forms.ValidationError({
                campo_actual_key: f'Debe marcar "Actual" si no tiene fecha de finalización en la {numero} formación.'
            })
        
        if tiene_fecha_fin and campo_actual:
            raise forms.ValidationError({
                campo_actual_key: f'No puede marcar "Actual" si ya tiene fecha de finalización en la {numero} formación.'
            })
        
        # REGLA 3: Si está marcado actual → NO debe haber fecha fin
        if campo_actual and tiene_fecha_fin:
            raise forms.ValidationError({
                campo_actual_key: f'No puedes tener fecha de fin si estás cursando actualmente en la {numero} formación.'
            })
        
        # REGLA 4: Si hay ambas fechas, validar orden
        if inicio and fin and inicio > fin:
            raise forms.ValidationError({
                fin_key: f'La fecha de fin no puede ser anterior a la fecha de inicio en la {numero} formación.'
            })

 
# PASO 4 - EXPERIENCIA
class DatosExperienciaForm(forms.ModelForm):
    class Meta:
        model = DatosExperiencia
        fields = [
            'empresa', 'descripcion', 'tareas', 'desde', 'hasta', 'campoActual3', 'area_experiencia',
            'empresa2', 'descripcion2', 'tareas2', 'desde2', 'hasta2', 'campoActual4', 'area_experiencia2',
        ]
        labels = {
            'empresa': 'Nombre de la empresa',
            'descripcion': 'Descripción del puesto',
            'tareas': 'Tareas realizadas',
            'desde': 'Fecha de inicio',
            'hasta': 'Fecha de finalización',
            'area_experiencia': 'Área o rubro de la experiencia',

            'empresa2': 'Nombre de la segunda empresa',
            'descripcion2': 'Descripción del segundo puesto',
            'tareas2': 'Tareas realizadas (segunda experiencia)',
            'desde2': 'Fecha de inicio (segunda experiencia)',
            'hasta2': 'Fecha de finalización (segunda experiencia)',
            'area_experiencia2': 'Área o rubro de la segunda experiencia',
        }
        widgets = {
            'empresa': forms.TextInput(attrs={'class': 'form-control', 'required': 'true'}),
            'descripcion': forms.TextInput(attrs={'class': 'form-control', 'required': 'true'}),
            'tareas': forms.Textarea(attrs={'rows': 3, 'class': 'form-control', 'required': 'true'}),
            'desde': forms.DateInput(attrs={'type': 'date', 'class': 'form-control', 'required': 'true'}),
            'hasta': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'campoActual3': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'area_experiencia': forms.Select(attrs={'class': 'form-select', 'required': 'true'}),

            'empresa2': forms.TextInput(attrs={'class': 'form-control'}),
            'descripcion2': forms.TextInput(attrs={'class': 'form-control'}),
            'tareas2': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'desde2': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'hasta2': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'campoActual4': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'area_experiencia2': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Cargar dinámicamente las opciones de áreas desde DatosPreferencia
        self.fields['area_experiencia'].choices = [('', 'Seleccione un área')] + list(DatosPreferencia.OPCIONES_PREFERENCIA)
        self.fields['area_experiencia2'].choices = [('', 'Seleccione un área')] + list(DatosPreferencia.OPCIONES_PREFERENCIA)

        # Campos requeridos para la primera experiencia
        self.fields['empresa'].required = True
        self.fields['descripcion'].required = True
        self.fields['tareas'].required = True
        self.fields['desde'].required = True
        self.fields['area_experiencia'].required = True

        # Campos opcionales para la primera experiencia
        self.fields['hasta'].required = False
        self.fields['campoActual3'].required = False

        # Segunda experiencia completamente opcional
        self.fields['empresa2'].required = False
        self.fields['descripcion2'].required = False
        self.fields['tareas2'].required = False
        self.fields['desde2'].required = False
        self.fields['hasta2'].required = False
        self.fields['campoActual4'].required = False
        self.fields['area_experiencia2'].required = False

    def clean_empresa(self):
        empresa = self.cleaned_data.get('empresa', '').strip()
        if len(empresa) < 2:
            raise forms.ValidationError('El nombre de la empresa debe tener al menos 2 caracteres.')
        return empresa

    def clean_descripcion(self):
        descripcion = self.cleaned_data.get('descripcion', '').strip()
        if len(descripcion) < 2:
            raise forms.ValidationError('La descripción del puesto debe tener al menos 2 caracteres.')
        return descripcion

    def clean_tareas(self):
        tareas = self.cleaned_data.get('tareas', '').strip()
        if len(tareas) < 10:
            raise forms.ValidationError('Las tareas deben tener al menos 10 caracteres.')
        return tareas

    def clean(self):
        cleaned_data = super().clean()
        
        # ============================================
        # VALIDACIÓN PRIMERA EXPERIENCIA
        # ============================================
        self._validar_experiencia(
            cleaned_data=cleaned_data,
            empresa_key='empresa',
            desde_key='desde',
            hasta_key='hasta',
            campo_actual_key='campoActual3',
            numero='primera'
        )
        
        # ============================================
        # VALIDACIÓN SEGUNDA EXPERIENCIA (solo si existe)
        # ============================================
        empresa2 = cleaned_data.get('empresa2')
        if empresa2 and empresa2.strip():
            # Si hay empresa2, validar todo lo demás
            desde2 = cleaned_data.get('desde2')
            if not desde2:
                raise forms.ValidationError({
                    'desde2': 'Si completas la segunda experiencia, la fecha de inicio es requerida.'
                })
            
            self._validar_experiencia(
                cleaned_data=cleaned_data,
                empresa_key='empresa2',
                desde_key='desde2',
                hasta_key='hasta2',
                campo_actual_key='campoActual4',
                numero='segunda'
            )
        else:
            # Si no hay empresa2, limpiar otros campos
            cleaned_data['descripcion2'] = None
            cleaned_data['tareas2'] = None
            cleaned_data['desde2'] = None
            cleaned_data['hasta2'] = None
            cleaned_data['area_experiencia2'] = None
            cleaned_data['campoActual4'] = False

        return cleaned_data
    
    def _validar_experiencia(self, cleaned_data, empresa_key, desde_key, hasta_key, campo_actual_key, numero):
        """
        Valida la lógica de fechas y campo actual para una experiencia.
        
        Reglas:
        1. Si NO hay fecha hasta → DEBE estar marcado como actual
        2. Si hay fecha hasta → NO debe estar marcado como actual
        3. Si está marcado como actual → NO debe haber fecha hasta
        4. Si hay fecha desde y hasta → desde debe ser menor que hasta
        """
        desde = cleaned_data.get(desde_key)
        hasta = cleaned_data.get(hasta_key)
        campo_actual = cleaned_data.get(campo_actual_key)
        
        # Convertir valores string a boolean si vienen del frontend
        if isinstance(campo_actual, str):
            campo_actual = campo_actual.lower() in ['true', '1', 'on', 'yes']
            cleaned_data[campo_actual_key] = campo_actual
        
        # Normalizar valores None/empty string
        tiene_fecha_hasta = bool(hasta)
        
        # REGLA 1 y 2: Si NO hay fecha hasta → DEBE estar actual | Si hay fecha hasta → NO debe estar actual
        if not tiene_fecha_hasta and not campo_actual:
            raise forms.ValidationError({
                campo_actual_key: f'Debe marcar "Actual" si no tiene fecha de finalización en la {numero} experiencia.'
            })
        
        if tiene_fecha_hasta and campo_actual:
            raise forms.ValidationError({
                campo_actual_key: f'No puede marcar "Actual" si ya tiene fecha de finalización en la {numero} experiencia.'
            })
        
        # REGLA 3: Si está marcado actual → NO debe haber fecha hasta
        if campo_actual and tiene_fecha_hasta:
            raise forms.ValidationError({
                campo_actual_key: f'No puedes tener fecha de fin si es tu trabajo actual en la {numero} experiencia.'
            })
        
        # REGLA 4: Si hay ambas fechas, validar orden
        if desde and hasta and desde > hasta:
            raise forms.ValidationError({
                hasta_key: f'La fecha de fin no puede ser anterior a la fecha de inicio en la {numero} experiencia.'
            })

# PASO 5 - Cargar Archivo (CV opcional)
class ArchivoForm(forms.ModelForm):
    eliminar_archivo = forms.BooleanField(
        required=False,
        label='Eliminar archivo actual',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    class Meta:
        model = Curriculum
        fields = ['archivos']
        widgets = {
            'archivos': forms.FileInput(attrs={
                'accept': '.pdf,.doc,.docx',
                'class': 'form-control'
            }),
        }
        # 🔹 AGREGA ESTO para personalizar el label:
        labels = {
            'archivos': 'Archivo PDF o documento',  # <- Texto más corto
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['archivos'].required = False
        
        # 🔹 O también puedes sobreescribirlo aquí:
        self.fields['archivos'].label = 'Archivo PDF o documento'
        
        # Si hay archivo actual, mostrar opción de eliminarlo
        if self.instance and self.instance.pk and self.instance.archivos:
            self.fields['eliminar_archivo'].initial = False
        else:
            # Ocultar el campo si no hay archivo
            self.fields['eliminar_archivo'].widget = forms.HiddenInput()
    
    def clean(self):
        cleaned_data = super().clean()
        eliminar = cleaned_data.get('eliminar_archivo', False)
        nuevo_archivo = cleaned_data.get('archivos')
        
        # Si se marca eliminar y se sube nuevo archivo, es válido
        # Si se marca eliminar sin subir nuevo, es válido (se elimina sin reemplazar)
        # Si no se marca eliminar y no hay archivo nuevo, mantener el actual
        
        return cleaned_data
    
    def clean_archivos(self):
        archivos = self.cleaned_data.get('archivos')
        
        # Si se marca eliminar, permitir archivo None
        if self.cleaned_data.get('eliminar_archivo', False):
            return None
        
        # 🔹 CASO EDICIÓN: Si no hay archivo nuevo, mantener el actual
        if not archivos and self.instance and self.instance.pk and self.instance.archivos:
            return self.instance.archivos
        
        # 🔹 CASO: Hay archivo nuevo (creación o reemplazo)
        if archivos:
            # Validar tipo de archivo
            if not archivos.name.lower().endswith(('.pdf', '.doc', '.docx')):
                raise forms.ValidationError('Solo se permiten archivos PDF, DOC o DOCX.')
            
            # Validar tamaño (max 10MB)
            if archivos.size > 10 * 1024 * 1024:
                raise forms.ValidationError('El archivo no puede ser mayor a 10MB.')
            
            return archivos
        
        return None