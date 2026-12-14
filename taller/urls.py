from django.urls import path

from . import views

urlpatterns = [
    path('clientes/', views.clientes_list, name='clientes_list'),
    path('clientes/<int:pk>/', views.cliente_detalle, name='cliente_detalle'),

    path('categorias/', views.categorias_list, name='categorias_list'),
    path('categorias/<int:pk>/', views.categoria_detalle, name='categoria_detalle'),

    path('vehiculos/', views.vehiculos_list, name='vehiculos_list'),
    path('vehiculos/<int:pk>/', views.vehiculo_detalle, name='vehiculo_detalle'),

    path('ordenes/', views.ordenes_list, name='ordenes_list'),
    path('ordenes/<int:pk>/', views.orden_detalle, name='orden_detalle'),
]
