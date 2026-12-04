from django.urls import path
from . import views
 
urlpatterns = [
    # URL de búsqueda - Esta debe estar PRIMERO para evitar conflictos
    path('buscar/', views.buscar_cv, name='buscar_cv'),
    path('cerrar-sesion/', views.cerrar_sesion, name='cerrar_sesion'),
    
    # URL principal del formulario (creación)
    path('crear/', views.formulario_view, name='formulario'),
    
    # Validaciones AJAX
    path('validar_parcial/', views.validar_parcial, name='validar_parcial'),
    path('guardar_datos/', views.guardar_datos, name='guardar_datos'),
    
    # Descargas
    path('descargar_cv_pdf/<int:pk>/', views.descargar_cv_pdf, name='descargar_cv_pdf'),
    path('descargar_cv/<int:pk>/', views.descargar_cv, name='descargar_cv'),
    
    # URLs para edición
    path('editar-cv/<int:pk>/', views.editar_cv_menu, name='editar_cv_menu'),
    path('editar-cv/<int:pk>/preferencia/', views.editar_preferencia, name='editar_preferencia'),
    path('editar-cv/<int:pk>/personales/', views.editar_personales, name='editar_personales'),
    path('editar-cv/<int:pk>/formacion/', views.editar_formacion, name='editar_formacion'),
    path('editar-cv/<int:pk>/experiencia/', views.editar_experiencia, name='editar_experiencia'),
    path('editar-cv/<int:pk>/archivo/', views.editar_archivo, name='editar_archivo'),
    path('validar_parcial_edicion/<int:pk>/', views.validar_parcial_edicion, name='validar_parcial_edicion'),
    
    # Ofertas Laborales
    path('ofertas/', views.ofertas_laborales, name='ofertas_laborales'),
    
    # Postulaciones (ciudadano)
    path('postularse/<int:oferta_id>/', views.postularse, name='postularse'),
    path('mis-postulaciones/', views.mis_postulaciones, name='mis_postulaciones'),
    path('cancelar-postulacion/<int:postulacion_id>/', views.cancelar_postulacion, name='cancelar_postulacion'), 

    path('postulaciones/archivadas/', views.postulaciones_archivadas, name='postulaciones_archivadas'),
    path('postulaciones/restaurar/<int:postulacion_id>/', views.restaurar_postulacion, name='restaurar_postulacion'),
    path('postulaciones/eliminar/<int:postulacion_id>/', views.eliminar_postulacion_permanente, name='eliminar_postulacion_permanente'),
]
