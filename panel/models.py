# panel/models.py

from django.db import models
from django.utils import timezone

# panel/models.py

class Usuario(models.Model):
    ROLES = (
        ('admin', 'Administrador'),
        ('empresario', 'Empresario'),
        ('usuario', 'Usuario Normal'),
    )

    username = models.CharField(max_length=100, blank=True, null=True)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)
    role = models.CharField(max_length=20, choices=ROLES, default='usuario')
    imagen = models.ImageField(upload_to='img_panel/', blank=True, null=True)
    
    # CAMPO SIMPLIFICADO - Usar TextField con JSON
    categorias_permitidas = models.TextField(
        blank=True, 
        null=True, 
        verbose_name='Categorías permitidas',
        help_text='Guardar como JSON. Ej: ["salud", "informatica"] o null para todas'
    )
    activo = models.BooleanField(default=True, verbose_name='Usuario activo')
    fecha_registro = models.DateTimeField(default=timezone.now, verbose_name='Fecha de registro')
    ultimo_acceso = models.DateTimeField(blank=True, null=True, verbose_name='Último acceso')

    def __str__(self):
        return f"{self.username} ({self.role})"
    
    def get_categorias_permitidas(self):
        """Retorna lista de categorías o None si puede ver todas"""
        if self.categorias_permitidas is None or self.categorias_permitidas == '':
            return None  # None = todas las categorías
        try:
            import json
            categorias = json.loads(self.categorias_permitidas)
            return categorias if isinstance(categorias, list) else None
        except:
            return None
    
    def set_categorias_permitidas(self, categorias_lista):
        """Guarda lista de categorías permitidas"""
        import json
        if categorias_lista is None:
            self.categorias_permitidas = None
        else:
            self.categorias_permitidas = json.dumps(categorias_lista)
    
    def puede_ver_categoria(self, categoria_slug):
        """Verifica si puede ver una categoría específica"""
        # Admin siempre puede ver todo
        if self.role == 'admin':
            return True
        
        # Empresario NO ve CVs
        if self.role == 'empresario':
            return False
        
        # Usuario normal
        permitidas = self.get_categorias_permitidas()
        if permitidas is None:  # None = todas las categorías
            return True
        return categoria_slug in permitidas