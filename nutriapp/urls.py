from django.urls import path
from . import views

urlpatterns = [
    #--  pagina de inicio ---
    path('/', views.inicio, name='home'),

    # --- Usuarios ---
    path('usuarios/', views.listar_usuarios, name='listar_usuarios'),
    path('usuarios/crear_usuarios/', views.crear_usuario, name='crear_usuario'),
    path('usuarios/editar_usuarios/<int:id>/', views.editar_usuario, name='editar_usuario'),
    path('usuarios/eliminar_usuarios/<int:id>/', views.eliminar_usuario, name='eliminar_usuario'),

    # --- Metas ---
    path('metas/', views.listar_metas, name='listar_metas'),
    path('metas/crear/', views.crear_meta, name='crear_meta'),
    path('metas/editar/<int:id>/', views.editar_meta, name='editar_meta'),
    path('metas/eliminar/<int:id>/', views.eliminar_meta, name='eliminar_meta'),

    # --- Dietas ---
    path('dietas/', views.listar_dietas, name='listar_dietas'),
    path('dietas/crear/', views.crear_dieta, name='crear_dieta'),
    path('dietas/editar/<int:id>/', views.editar_dieta, name='editar_dieta'),
    path('dietas/eliminar/<int:id>/', views.eliminar_dieta, name='eliminar_dieta'),

    # --- Comidas ---
    path('comidas/', views.listar_comidas, name='listar_comidas'),
    path('comidas/crear/', views.crear_comida, name='crear_comida'),
    path('comidas/editar/<int:id>/', views.editar_comida, name='editar_comida'),
    path('comidas/eliminar/<int:id>/', views.eliminar_comida, name='eliminar_comida'),

    #--- Recomendaciones IA ---
    path('recomendacion/<int:id_usuario>/', views.recomendacion_usuario, name='recomendacion_usuario'),
    path('recomendacion_ia/', views.recomendacion_ia, name='recomendacion_ia'),
    

    # --- Autenticación ---
    path('', views.inicio, name='inicio'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('registro/', views.register_view, name='registro'),
    path('inicio_usuario/', views.inicio_usuario, name='inicio_usuario'),
    



]
