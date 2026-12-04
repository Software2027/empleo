from django.contrib import admin
from django.contrib.auth.hashers import make_password
from panel.models import Usuario


@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'role')

    def save_model(self, request, obj, form, change):
        if not obj.password.startswith('pbkdf2_'):
            obj.password = make_password(obj.password)
        super().save_model(request, obj, form, change)
