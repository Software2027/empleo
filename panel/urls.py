from django.urls import path
from . import views

urlpatterns = [
    path('', views.login, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('portal/', views.portal, name='portal'),
    path('categoria/<str:categoria>/', views.categoria, name='categoria'),
    path('detalles-estadisticas/', views.detalles_estadisticas, name='detalles_estadisticas'),
    # Gestión de Ofertas Laborales
    path('ofertas/', views.gestion_ofertas, name='gestion_ofertas'),
    path('ofertas/crear/', views.crear_oferta, name='crear_oferta'),
    path('ofertas/editar/<int:pk>/', views.editar_oferta, name='editar_oferta'),
    path('ofertas/eliminar/<int:pk>/', views.eliminar_oferta, name='eliminar_oferta'),
    path('ofertas/estado/<int:pk>/<str:estado>/', views.cambiar_estado_oferta, name='cambiar_estado_oferta'),
    path('aprobar-oferta/<int:pk>/', views.aprobar_oferta, name='aprobar_oferta'),
    # Postulaciones
    path('postulaciones/oferta/<int:oferta_id>/', views.ver_postulaciones_oferta, name='ver_postulaciones_oferta'),
    path('postulaciones/cambiar-estado/<int:postulacion_id>/', views.cambiar_estado_postulacion, name='cambiar_estado_postulacion'),
    # Administracion de usuarios
    path('admin/usuarios/', views.admin_usuarios, name='admin_usuarios'),
    path('admin/usuarios/crear/', views.admin_usuario_crear, name='admin_usuario_crear'),
    path('admin/usuarios/editar/<int:user_id>/', views.admin_usuario_editar, name='admin_usuario_editar'),
    path('admin/usuarios/eliminar/<int:user_id>/', views.admin_usuario_eliminar, name='admin_usuario_eliminar'),
    path('admin/usuarios/toggle-activo/<int:user_id>/', views.admin_usuario_toggle_activo, name='admin_usuario_toggle_activo'),
]
 