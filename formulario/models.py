from datetime import date
from django.db import models
from .utils import  *
from decimal import Decimal
from django.core.validators import MinValueValidator

# -------------------- Preferencias --------------------
class DatosPreferencia(models.Model):
    OPCIONES_PREFERENCIA = [
        ('administracion', 'Administración'),
        ('atencion_al_cliente', 'Atención al Cliente'),
        ('construccion_y_obras', 'Construcción y Obras'),
        ('contabilidad_finanzas', 'Contabilidad / Finanzas'),
        ('diseno_artes_graficas', 'Diseño / Artes Gráficas'),
        ('salud', 'Salud'),
        ('hosteleria_turismo', 'Hostelería / Turismo'),
        ('informatica_telecomunicaciones', 'Informática / Telecomunicaciones'),
        ('mantenimiento_y_reparacion_tecnica', 'Mantenimiento y Reparación Técnica'),
        ('operario_empleado', 'Operario / Empleado'),
    ]

    SITUACION_LABORAL = [
        ('con_empleo', 'Con empleo'),
        ('desempleado', 'Desempleado'),
    ]

    preferencia = models.CharField(
        max_length=100,
        choices=OPCIONES_PREFERENCIA,
        verbose_name='Preferencia Laboral'
    )

    situacion_laboral = models.CharField(
        max_length=20,
        choices=SITUACION_LABORAL,
        default='desempleado',
        verbose_name='Situación Laboral'
    )

    class Meta:
        db_table = 'datos_preferencia'

    def __str__(self):
        return self.get_preferencia_display()

# -------------------- Datos Personales --------------------
class DatosPersonales(models.Model):
    GENEROS = [
        ('Masculino', 'Masculino'),
        ('Femenino', 'Femenino'),
        ('No Binario', 'No Binario'),
    ]

    IDIOMAS = [
        ('espanol', 'Español'),
        ('ingles_basico', 'Inglés Básico'),
        ('ingles_intermedio', 'Inglés Intermedio'),
        ('ingles_avanzado', 'Inglés Avanzado'),
    ]

    APTITUDES = [
        ('Liderazgo', 'Liderazgo'),
        ('Trabajo en equipo', 'Trabajo en equipo'),
        ('Gestión de proyectos', 'Gestión de proyectos'),
        ('Gestión del tiempo', 'Gestión del tiempo'),
    ]

    BARRIOS = [
        ('Malagueño, Cordoba, Argentina', 'Malagueño, Córdoba, Argentina'),
        ('Capital, Cordoba, Argentina', 'Capital, Córdoba, Argentina'),
        ('Villa Carlos Paz, Cordoba, Argentina', 'Villa Carlos Paz, Córdoba, Argentina'),
        ('Alta Gracia, Cordoba, Argentina', 'Alta Gracia, Córdoba, Argentina'),
        ('Acuavista, Malagueño, Cordoba, Argentina', 'Acuavista, Malagueño, Córdoba, Argentina'),
        ('Causana, Malagueño, Cordoba, Argentina', 'Causana, Malagueño, Córdoba, Argentina'),
        ('Docta, Malagueño, Cordoba, Argentina', 'Docta, Malagueño, Córdoba, Argentina'),
        ('Estación del Carmen, Malagueño, Cordoba, Argentina', 'Estación del Carmen, Malagueño, Córdoba, Argentina'),
        ('Eva Peron, Malagueño, Cordoba, Argentina', 'Eva Perón, Malagueño, Córdoba, Argentina'),
        ('Falda del Cañete, Cordoba, Argentina', 'Falda del Cañete, Córdoba, Argentina'),
        ('La Arbolada, Malagueño, Cordoba, Argentina', 'La Arbolada, Malagueño, Córdoba, Argentina'),
        ('La Juanita, Malagueño, Cordoba, Argentina', 'La Juanita, Malagueño, Córdoba, Argentina'),
        ('La Perla, Malagueño, Cordoba, Argentina', 'La Perla, Malagueño, Córdoba, Argentina'),
        ('La Cañitas, Malagueño, Cordoba, Argentina', 'La Cañitas, Malagueño, Córdoba, Argentina'),
        ('Padre Carlos Marella, Malagueño, Cordoba, Argentina', 'Padre Carlos Marella, Malagueño, Córdoba, Argentina'),
        ('Primero de Mayo, Malagueño, Cordoba, Argentina', 'Primero de Mayo, Malagueño, Córdoba, Argentina'),
        ('Punta de Agua, Malagueño, Cordoba, Argentina', 'Punta de Agua, Malagueño, Córdoba, Argentina'),
        ('San Nicolas, Malagueño, Cordoba, Argentina', 'San Nicolás, Malagueño, Córdoba, Argentina'),
        ('San Francisco, Malagueño, Cordoba, Argentina', 'San Francisco, Malagueño, Córdoba, Argentina'),
        ('Santa Barbara, Malagueño, Cordoba, Argentina', 'Santa Bárbara, Malagueño, Córdoba, Argentina'),
        ('Sierra de Oro, Malagueño, Cordoba, Argentina', 'Sierra de Oro, Malagueño, Córdoba, Argentina'),
        ('Tejas 4, Malagueño, Cordoba, Argentina', 'Tejas 4, Malagueño, Córdoba, Argentina'),
        ('Tejas 3, Malagueño, Cordoba, Argentina', 'Tejas 3, Malagueño, Córdoba, Argentina'),
        ('Tierra Alta, Malagueño, Cordoba, Argentina', 'Tierra Alta, Malagueño, Córdoba, Argentina'),
        ('Torre Milenicas, Malagueño, Cordoba, Argentina', 'Torre Milénicas, Malagueño, Córdoba, Argentina'),
        ('Valle del Golf, Malagueño, Cordoba, Argentina', 'Valle del Golf, Malagueño, Córdoba, Argentina'),
        ('Veneto, Malagueño, Cordoba, Argentina', 'Veneto, Malagueño, Córdoba, Argentina'),
        ('Yocsina, Malagueño, Cordoba, Argentina', 'Yocsina, Malagueño, Córdoba, Argentina'),
    ]

    nombre = models.CharField(max_length=100, null=True, blank=True)
    apellido = models.CharField(max_length=100, null=True, blank=True)
    cuit_dni = models.CharField(max_length=11, unique=True, null=True, blank=True)
    imagen = models.ImageField(
        upload_to=ruta_imagen_perfil,  # Usar la función específica
        null=True, 
        blank=True, 
        verbose_name="Foto de perfil"
    )
    nacimiento = models.DateField(null=True, blank=True)
    genero = models.CharField(max_length=20, choices=GENEROS, null=True, blank=True)
    correo = models.EmailField(unique=True, null=True, blank=True)

    # 🔹 barrio_ciudad ahora es un select
    barrio_ciudad = models.CharField(max_length=200, choices=BARRIOS, null=True, blank=True)
    calle = models.CharField(max_length=200, null=True, blank=True)
    numero = models.CharField(max_length=10, null=True, blank=True)

    telefono = models.CharField(max_length=200, null=True, blank=True)
    idioma = models.CharField(max_length=50, choices=IDIOMAS, null=True, blank=True)
    aptitudes = models.CharField(max_length=300, null=True, blank=True)


    class Meta:
        db_table = 'datos_personales'

    def __str__(self):
        return f"{self.nombre} {self.apellido}"

# -------------------- Formación Académica --------------------
class DatosFormacion(models.Model):
    ESPECIALIDADES = [
        ('Informática y Comunicaciones', 'Informática y Comunicaciones'),
        ('Sanidad', 'Sanidad'),
        ('Administración y Gestión', 'Administración y Gestión'),
        ('Electricidad y Electrónica', 'Electricidad y Electrónica'),
        ('Fabricación Mecánica', 'Fabricación Mecánica'),
        ('Hostelería y Turismo', 'Hostelería y Turismo'),
        ('Imagen Personal', 'Imagen Personal'),
        ('Servicios Socioculturales y a la Comunidad', 'Servicios Socioculturales y a la Comunidad'),
        ('Transporte y Mantenimiento de Vehículos', 'Transporte y Mantenimiento de Vehículos'),
        ('Ciencias de la Salud', 'Ciencias de la Salud'),
        ('Ciencias Sociales y Jurídicas', 'Ciencias Sociales y Jurídicas'),
        ('Ingeniería y Arquitectura', 'Ingeniería y Arquitectura'),
        ('Artes y Humanidades', 'Artes y Humanidades'),
        ('Comercio y Marketing', 'Comercio y Marketing'),
        ('Servicios Financieros y Seguros', 'Servicios Financieros y Seguros'),
        ('Energía y Agua', 'Energía y Agua'),
        ('Química', 'Química'),
        ('Edificación y Obra Civil', 'Edificación y Obra Civil'),
        ('Instalación y Mantenimiento (General)', 'Instalación y Mantenimiento (General)'),
        ('Agraria', 'Agraria'),
        ('Vidrio y Cerámica', 'Vidrio y Cerámica'),
        ('Madera, Mueble y Corcho', 'Madera, Mueble y Corcho'),
        ('Seguridad y Medio Ambiente', 'Seguridad y Medio Ambiente'),
        ('Idiomas', 'Idiomas'),
        ('Deporte y Actividades Físicas', 'Deporte y Actividades Físicas'),
        ('Educación y Formación', 'Educación y Formación'),
        ('Investigación y Desarrollo', 'Investigación y Desarrollo'),
        ('Legal y Servicios Jurídicos', 'Legal y Servicios Jurídicos'),
        ('Otras Especialidades / No Especificada', 'Otras Especialidades / No Especificada'),
    ]

    GRADOS = [
        ('secundario', 'Secundario'),
        ('pregrado', 'Pre-grado'),
        ('terciario', 'Terciario'),
        ('grado', 'Grado'),
        ('postgrado', 'Post-grado'),
    ]

    # Primera formación
    institucion = models.CharField(max_length=200, null=True, blank=True)
    especialidad = models.CharField(max_length=200, choices=ESPECIALIDADES, null=True, blank=True)
    inicio = models.DateField(null=True, blank=True)
    fin = models.DateField(null=True, blank=True)
    campoActual = models.BooleanField(default=False)
    grado = models.CharField(max_length=100, choices=GRADOS, null=True, blank=True)

    # Segunda formación
    institucion2 = models.CharField(max_length=200, blank=True, null=True)
    especialidad2 = models.CharField(max_length=200, choices=ESPECIALIDADES, blank=True, null=True)
    inicio2 = models.DateField(blank=True, null=True)
    fin2 = models.DateField(blank=True, null=True)
    campoActual2 = models.BooleanField(default=False)
    grado2 = models.CharField(max_length=100, choices=GRADOS, blank=True, null=True)

    class Meta:
        db_table = 'datos_formacion'

    def __str__(self):
        return f"{self.institucion or ''} - {self.get_especialidad_display() or ''}"

# -------------------- Experiencia Laboral --------------------
class DatosExperiencia(models.Model):
    # Primera experiencia
    empresa = models.CharField(max_length=200, null=True, blank=True)
    descripcion = models.CharField(max_length=200, null=True, blank=True)  # cargo o puesto
    tareas = models.TextField(null=True, blank=True)  # descripción de tareas
    desde = models.DateField(null=True, blank=True)
    hasta = models.DateField(blank=True, null=True)
    campoActual3 = models.BooleanField(default=False)
    area_experiencia = models.CharField(max_length=100, choices=DatosPreferencia.OPCIONES_PREFERENCIA, null=True, blank=True, verbose_name='Área o rubro de la experiencia')

    # Segunda experiencia
    empresa2 = models.CharField(max_length=200, blank=True, null=True)
    descripcion2 = models.CharField(max_length=200, blank=True, null=True)
    tareas2 = models.TextField(blank=True, null=True)
    desde2 = models.DateField(blank=True, null=True)
    hasta2 = models.DateField(blank=True, null=True)
    campoActual4 = models.BooleanField(default=False)
    area_experiencia2 = models.CharField(max_length=100, choices=DatosPreferencia.OPCIONES_PREFERENCIA, null=True, blank=True, verbose_name='Área o rubro de la experiencia')

    class Meta:
        db_table = 'datos_experiencia'

    def __str__(self):
        return f"{self.empresa or ''} - {self.descripcion or ''}"

# -------------------- Curriculum --------------------
class Curriculum(models.Model):
    nombre = models.CharField(max_length=100, null=True, blank=True)
    apellido = models.CharField(max_length=100, null=True, blank=True)
    curriculo = models.CharField(max_length=500, null=True, blank=True)
    datos_preferencia = models.ForeignKey(DatosPreferencia, on_delete=models.CASCADE, null=True, blank=True)
    datos_personales = models.ForeignKey(DatosPersonales, on_delete=models.CASCADE, null=True, blank=True)
    datos_formacion = models.ForeignKey(DatosFormacion, on_delete=models.CASCADE, null=True, blank=True)
    datos_experiencia = models.ForeignKey(DatosExperiencia, on_delete=models.CASCADE, null=True, blank=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    archivos = models.FileField(
        upload_to=ruta_archivo_curriculum,  # Usar la función específica
        blank=True, 
        null=True, 
        verbose_name="Archivo CV"
    )

    class Meta:
        db_table = 'curriculum'

    def __str__(self):
        return f"CV de {self.nombre} {self.apellido}"

# -------------------- Ofertas Laborales --------------------
class OfertaLaboral(models.Model):
    ESTADOS = [
        ('pendiente', 'Pendiente'),
        ('activa', 'Activa'),
        ('inactiva', 'Inactiva'),
        ('finalizada', 'Finalizada'),
        ('rechazada', 'Rechazada'), 
    ]
    
    TIPOS_CONTRATO = [
        ('tiempo_completo', 'Tiempo Completo'),
        ('medio_tiempo', 'Medio Tiempo'),
        ('temporal', 'Temporal'),
        ('practicas', 'Prácticas'),
        ('freelance', 'Freelance'),
    ]
    
    NIVEL_EXPERIENCIA = [
        ('sin_experiencia', 'Sin experiencia'),
        ('junior', 'Junior (0-2 años)'),
        ('semi_senior', 'Semi-Senior (2-5 años)'),
        ('senior', 'Senior (5+ años)'),
    ]
    
    MODALIDADES = [
        ('presencial', 'Presencial'),
        ('remoto', 'Remoto'),
        ('hibrido', 'Híbrido'),
    ]
    
    # Información básica
    titulo = models.CharField(max_length=200, verbose_name='Título del puesto')
    empresa = models.CharField(max_length=200, verbose_name='Nombre de la empresa')
    descripcion = models.TextField(verbose_name='Descripción del puesto')
    requisitos = models.TextField(verbose_name='Requisitos')
    beneficios = models.TextField(blank=True, null=True, verbose_name='Beneficios')
    
    # Detalles del puesto
    categoria = models.CharField(
        max_length=100, 
        choices=DatosPreferencia.OPCIONES_PREFERENCIA,
        verbose_name='Categoría'
    )
    tipo_contrato = models.CharField(
        max_length=50, 
        choices=TIPOS_CONTRATO, 
        default='tiempo_completo',
        verbose_name='Tipo de contrato'
    )
    nivel_experiencia = models.CharField(
        max_length=50, 
        choices=NIVEL_EXPERIENCIA, 
        default='sin_experiencia',
        verbose_name='Nivel de experiencia'
    )
    modalidad = models.CharField(
        max_length=50, 
        choices=MODALIDADES, 
        default='presencial',
        verbose_name='Modalidad de trabajo'
    )
    
    # Ubicación
    ubicacion = models.CharField(max_length=300, verbose_name='Ubicación')
    
    # Salario
    salario_min = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        blank=True, 
        null=True,
        verbose_name='Salario mínimo',
        validators=[MinValueValidator(Decimal('0.00'))]
    )
    salario_max = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        blank=True, 
        null=True,
        verbose_name='Salario máximo',
        validators=[MinValueValidator(Decimal('0.00'))]
    )
    mostrar_salario = models.BooleanField(default=True, verbose_name='Mostrar salario')
    
    # Contacto
    email_contacto = models.EmailField(verbose_name='Email de contacto')
    telefono_contacto = models.CharField(max_length=50, blank=True, null=True)
    sitio_web = models.URLField(blank=True, null=True)
    
    # Imágenes
    logo_empresa = models.ImageField(
        upload_to=ruta_logo_empresa,
        blank=True,
        null=True,
        verbose_name='Logo de la empresa'
    )
    
    imagen_portada = models.ImageField(
        upload_to=ruta_portada_oferta,
        blank=True,
        null=True,
        verbose_name='Imagen de portada'
    )
    
    # Fechas y estado
    fecha_publicacion = models.DateTimeField(auto_now_add=True)
    fecha_limite = models.DateField(verbose_name='Fecha límite')
    estado = models.CharField(
        max_length=20, 
        choices=ESTADOS, 
        default='activa',
        verbose_name='Estado'
    )
    
    # Metadata
    creado_por = models.ForeignKey(
        'panel.Usuario',  # Referencia a Usuario en panel app
        on_delete=models.SET_NULL, 
        null=True,
        verbose_name='Creado por'
    )
    vistas = models.PositiveIntegerField(default=0, verbose_name='Vistas')
    postulaciones = models.PositiveIntegerField(default=0, verbose_name='Postulaciones')
    
    class Meta:
        db_table = 'ofertas_laborales'
        ordering = ['-fecha_publicacion']
        verbose_name = 'Oferta Laboral'
        verbose_name_plural = 'Ofertas Laborales'
    
    def __str__(self):
        return f"{self.titulo} - {self.empresa}"
    
    def esta_activa(self):
        """Verifica si la oferta está activa y vigente"""
        hoy = date.today()
        return self.estado == 'activa' and self.fecha_limite >= hoy
    
    def dias_restantes(self):
        """Calcula días restantes para postular"""
        if self.fecha_limite:
            return (self.fecha_limite - date.today()).days
        return None
    
    def incrementar_vistas(self):
        """Incrementa el contador de vistas"""
        self.vistas += 1
        self.save(update_fields=['vistas'])
    
    def incrementar_postulaciones(self):
        """Incrementa el contador de postulaciones"""
        self.postulaciones += 1
        self.save(update_fields=['postulaciones'])
        
# -------------------- Postulacion --------------------

# En formulario/models.py - Modificar la clase Postulacion

class Postulacion(models.Model):
    ESTADOS = [
        ('pendiente', 'Pendiente'),
        ('en_revision', 'En Revisión'),
        ('preseleccionado', 'Preseleccionado'),
        ('no_avanza', 'No Avanza en el Proceso'),  # 🔹 CAMBIADO: más amigable
        ('contratado', 'Contratado'),
    ]
    
    # Nuevo campo para archivado
    archivada = models.BooleanField(default=False, verbose_name='Archivada por usuario')
    fecha_archivado = models.DateTimeField(null=True, blank=True, verbose_name='Fecha de archivado')

    oferta = models.ForeignKey(
        'OfertaLaboral',
        on_delete=models.CASCADE,
        related_name='postulaciones_set',
        verbose_name='Oferta Laboral'
    )
    curriculum = models.ForeignKey(
        'Curriculum',
        on_delete=models.CASCADE,
        related_name='postulaciones_set',
        verbose_name='Curriculum'
    )
    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default='pendiente',
        verbose_name='Estado'
    )
    mensaje = models.TextField(
        blank=True,
        null=True,
        verbose_name='Carta de presentación'
    )
    fecha_postulacion = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de postulación')
    fecha_actualizacion = models.DateTimeField(auto_now=True, verbose_name='Última actualización')
    notas_internas = models.TextField(
        blank=True,
        null=True,
        verbose_name='Notas internas (solo admin/empresario)'
    )

    class Meta:
        db_table = 'postulaciones'
        unique_together = ('oferta', 'curriculum')  # Un CV no puede postularse dos veces a la misma oferta
        ordering = ['-fecha_postulacion']
        verbose_name = 'Postulación'
        verbose_name_plural = 'Postulaciones'

    def __str__(self):
        nombre = f"{self.curriculum.nombre} {self.curriculum.apellido}" if self.curriculum else "Sin nombre"
        oferta = self.oferta.titulo if self.oferta else "Sin oferta"
        estado_archivada = " [Archivada]" if self.archivada else ""
        return f"{nombre} → {oferta}{estado_archivada}"
    
    def archivar(self):
        """Archiva la postulación para el usuario"""
        from django.utils import timezone
        self.archivada = True
        self.fecha_archivado = timezone.now()
        self.save(update_fields=['archivada', 'fecha_archivado'])
    
    def desarchivar(self):
        """Desarchiva la postulación"""
        self.archivada = False
        self.fecha_archivado = None
        self.save(update_fields=['archivada', 'fecha_archivado'])