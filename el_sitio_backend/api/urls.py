from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    ClienteViewSet,
    DetallepedidoViewSet,
    DomiciliarioViewSet,
    InsumoViewSet,
    MovimientoinventarioViewSet,
    PedidoViewSet,
    ProductoViewSet,
    ProductoinsumoViewSet,
    home_view
)

router = DefaultRouter()
router.register(r'clientes', ClienteViewSet)
router.register(r'detalle-pedido', DetallepedidoViewSet)
router.register(r'domiciliario', DomiciliarioViewSet)
router.register(r'insumo', InsumoViewSet)
router.register(r'movimiento-inventario', MovimientoinventarioViewSet)
router.register(r'pedidos', PedidoViewSet)
router.register(r'producto', ProductoViewSet)
router.register(r'producto-insumo', ProductoinsumoViewSet)

urlpatterns = [
    path('', home_view, name= 'home'),
    path('', include(router.urls)),
]

