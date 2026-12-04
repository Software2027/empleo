from django import forms
from formulario.models import OfertaLaboral
from datetime import date

# 🔹 Crea un widget personalizado sin el checkbox de eliminar
class NoClearFileInput(forms.ClearableFileInput):
    template_name = 'django/forms/widgets/clearable_file_input.html'
    
    def get_context(self, name, value, attrs):
        context = super().get_context(name, value, attrs)
        # Deshabilitar el checkbox de eliminar
        context['widget']['clear_checkbox_name'] = ''
        context['widget']['clear_checkbox_id'] = ''
        context['widget']['is_initial'] = False
        context['widget']['clear'] = False
        return context

class OfertaLaboralForm(forms.ModelForm):
    # 🔹 SOLUCIÓN: Definir explícitamente el campo fecha_limite con formato correcto
    fecha_limite = forms.DateField(
        required=True,
        widget=forms.DateInput(
            attrs={
                'type': 'date',
                'class': 'form-control',
                'min': date.today().isoformat()
            },
            format='%Y-%m-%d'  # Formato ISO para HTML5
        ),
        input_formats=['%Y-%m-%d']  # Solo aceptar formato ISO
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Configuración de clases CSS para los campos
        for field_name, field in self.fields.items():
            if field_name not in ['mostrar_salario', 'logo_empresa', 'imagen_portada']:
                if 'class' not in field.widget.attrs:
                    field.widget.attrs['class'] = 'form-control'
        
        # Campos obligatorios
        self.fields['titulo'].required = True
        self.fields['empresa'].required = True
        self.fields['descripcion'].required = True
        self.fields['requisitos'].required = True
        self.fields['categoria'].required = True
        self.fields['ubicacion'].required = True
        self.fields['email_contacto'].required = True
        self.fields['fecha_limite'].required = True
        self.fields['tipo_contrato'].required = True
        self.fields['nivel_experiencia'].required = True
        self.fields['modalidad'].required = True
        
        # Opcionales
        self.fields['logo_empresa'].required = False
        self.fields['imagen_portada'].required = False
        self.fields['beneficios'].required = False
        self.fields['telefono_contacto'].required = False
        self.fields['sitio_web'].required = False
        self.fields['salario_min'].required = False
        self.fields['salario_max'].required = False
        
        # Mostrar salario por defecto
        self.fields['mostrar_salario'].initial = True
    
    class Meta:
        model = OfertaLaboral
        fields = [
            'titulo', 'empresa', 'descripcion', 'requisitos', 'beneficios',
            'categoria', 'tipo_contrato', 'nivel_experiencia', 'modalidad',
            'ubicacion', 'salario_min', 'salario_max', 'mostrar_salario',
            'email_contacto', 'telefono_contacto', 'sitio_web',
            'logo_empresa', 'imagen_portada', 'fecha_limite'
        ]
        widgets = {
            'descripcion': forms.Textarea(attrs={
                'rows': 5, 
                'class': 'form-control',
                'placeholder': 'Describe las funciones del puesto...'
            }),
            'requisitos': forms.Textarea(attrs={
                'rows': 5, 
                'class': 'form-control',
                'placeholder': 'Lista los requisitos...'
            }),
            'beneficios': forms.Textarea(attrs={
                'rows': 3, 
                'class': 'form-control',
                'placeholder': 'Beneficios adicionales...'
            }),
            'titulo': forms.TextInput(attrs={
                'class': 'form-control',
                'required': True,
                'placeholder': 'Ej: Desarrollador Web Senior'
            }),
            'empresa': forms.TextInput(attrs={
                'class': 'form-control',
                'required': True,
                'placeholder': 'Nombre de la empresa'
            }),
            'categoria': forms.Select(attrs={
                'class': 'form-control',
                'required': True
            }),
            'ubicacion': forms.TextInput(attrs={
                'class': 'form-control',
                'required': True,
                'placeholder': 'Ej: Ciudad, País'
            }),
            'email_contacto': forms.EmailInput(attrs={
                'class': 'form-control',
                'required': True,
                'placeholder': 'contacto@empresa.com'
            }),
            'logo_empresa': NoClearFileInput(attrs={
                'class': 'form-control-file',
                'accept': 'image/*'
            }),
            'imagen_portada': NoClearFileInput(attrs={
                'class': 'form-control-file',
                'accept': 'image/*'
            }),
        }
    
    def clean_fecha_limite(self):
        fecha = self.cleaned_data.get('fecha_limite')
        if fecha and fecha < date.today():
            raise forms.ValidationError("La fecha límite no puede ser anterior a hoy.")
        return fecha
    
    def clean(self):
        cleaned_data = super().clean()
        salario_min = cleaned_data.get('salario_min')
        salario_max = cleaned_data.get('salario_max')
        
        # Validar que salario_min no sea mayor que salario_max
        if salario_min and salario_max and salario_min > salario_max:
            self.add_error('salario_min', "El salario mínimo no puede ser mayor que el salario máximo.")
            self.add_error('salario_max', "El salario máximo no puede ser menor que el salario mínimo.")
        
        return cleaned_data