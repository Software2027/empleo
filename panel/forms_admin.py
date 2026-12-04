# panel/forms_admin.py

from django import forms
from django.contrib.auth.hashers import make_password
from .models import Usuario
from formulario.models import DatosPreferencia
import json


class UserAdminForm(forms.ModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        required=False,
        label='Contraseña',
        help_text='Dejar en blanco para mantener la contraseña actual.'
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        required=False,
        label='Confirmar contraseña'
    )
    
    class Meta:
        model = Usuario
        fields = ['username', 'email', 'role', 'activo', 'imagen']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'role': forms.Select(attrs={'class': 'form-control'}),
            'activo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'imagen': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.fields['imagen'].required = False
        self.fields['imagen'].widget.attrs['style'] = 'display: none;'
        
        # En edición, el rol no se puede modificar
        if self.instance and self.instance.pk:
            self.fields['role'].disabled = True
            self.fields['role'].help_text = 'El rol no se puede modificar en edición.'
        else:
            # 🔹 NUEVO: En creación, limitar opciones a empresario y usuario
            # Excluir la opción 'admin' del select
            opciones_disponibles = [
                ('empresario', 'Empresario'),
                ('usuario', 'Usuario Normal'),
            ]
            self.fields['role'].choices = opciones_disponibles
            self.fields['role'].help_text = 'Los administradores solo pueden ser creados por otro administrador desde el panel.'
    
    def clean_imagen(self):
        imagen = self.cleaned_data.get('imagen')
        if imagen:
            if imagen.size > 5 * 1024 * 1024:
                raise forms.ValidationError('La imagen no puede superar los 5MB.')
        return imagen
    
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        
        if password and password != confirm_password:
            self.add_error('confirm_password', 'Las contraseñas no coinciden.')
        
        # Mantener el rol original en edición
        if self.instance and self.instance.pk:
            cleaned_data['role'] = self.instance.role
        
        return cleaned_data
    
    def save(self, commit=True):
        user = super().save(commit=False)
        if self.instance and self.instance.pk:
            user.role = self.instance.role
        
        password = self.cleaned_data.get('password')
        if password:
            user.password = make_password(password)
        
        if commit:
            user.save()
        return user


class UserPermissionsForm(forms.Form):
    """Formulario SIMPLIFICADO para permisos de categorías"""
    
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Obtener todas las categorías disponibles
        self.categorias = DatosPreferencia.OPCIONES_PREFERENCIA
        
        # Cargar permisos actuales del usuario
        self.current_permissions = None
        if user and user.role == 'usuario':
            self.current_permissions = user.get_categorias_permitidas()
        
        # Checkbox "Todas las categorías"
        todas_initial = (self.current_permissions is None)
        self.fields['todas_categorias'] = forms.BooleanField(
            required=False,
            label='Todas las categorías',
            initial=todas_initial,
            widget=forms.CheckboxInput(attrs={
                'id': 'check_todas_categorias',
                'class': 'todas-categorias-checkbox'
            })
        )
        
        # Checkbox para cada categoría
        for slug, nombre in self.categorias:
            initial_value = False
            if self.current_permissions is not None:
                initial_value = slug in self.current_permissions
            
            self.fields[f'cat_{slug}'] = forms.BooleanField(
                required=False,
                label=nombre,
                initial=initial_value,
                widget=forms.CheckboxInput(attrs={
                    'class': 'categoria-checkbox',
                    'data-categoria-slug': slug,
                    'id': f'check_cat_{slug}'
                })
            )
    
    def clean(self):
        cleaned_data = super().clean()
        todas_categorias = cleaned_data.get('todas_categorias', False)
        
        # Recolectar categorías seleccionadas
        categorias_seleccionadas = []
        for field_name, value in cleaned_data.items():
            if field_name.startswith('cat_') and value:
                categoria_slug = field_name.replace('cat_', '')
                categorias_seleccionadas.append(categoria_slug)
        
        # Guardar en cleaned_data
        cleaned_data['categorias_seleccionadas'] = categorias_seleccionadas
        
        # Validación: si no es "todas", debe haber al menos una categoría
        if not todas_categorias and len(categorias_seleccionadas) == 0:
            raise forms.ValidationError(
                '⚠️ Debes seleccionar al menos una categoría o marcar "Todas las categorías"'
            )
        
        return cleaned_data