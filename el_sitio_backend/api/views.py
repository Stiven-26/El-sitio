from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import permission_classes
from rest_framework.permissions import AllowAny
from django.db import transaction
from django.utils import timezone
from django.shortcuts import render

from .models import (
    Cliente,
    Detallepedido,
    Domiciliario,
    Insumo,
    Movimientoinventario,
    Pedido,
    Producto,
    Productoinsumo
)
from .serializers import (
    ClienteSerializers,
    DetallepedidoSerializer,
    DomiciliarioSerializer,
    InsumoSerializer,
    MovimientoinventarioSerializer,
    PedidoSerializer,
    ProductoSerializer,
    ProductoinsumoSerializer
)

# Vista para la página principal
def home_view(request):
    return render(request, 'index.html')

# ViewSets de la API
class ClienteViewSet(viewsets.ModelViewSet):
    queryset = Cliente.objects.all()
    serializer_class = ClienteSerializers

class DetallepedidoViewSet(viewsets.ModelViewSet):
    queryset = Detallepedido.objects.all()
    serializer_class = DetallepedidoSerializer
    
class DomiciliarioViewSet(viewsets.ModelViewSet):
    queryset = Domiciliario.objects.all()
    serializer_class = DomiciliarioSerializer
    
class InsumoViewSet(viewsets.ModelViewSet):
    queryset = Insumo.objects.all()
    serializer_class = InsumoSerializer
    
class MovimientoinventarioViewSet(viewsets.ModelViewSet):
    queryset = Movimientoinventario.objects.all()
    serializer_class = MovimientoinventarioSerializer  
    
class PedidoViewSet(viewsets.ModelViewSet):
    queryset = Pedido.objects.all()
    serializer_class = PedidoSerializer 
    permission_classes = [AllowAny]
    authentication_classes = []

    def create(self, request, *args, **kwargs):
        data = request.data
        print("DATOS RECIBIDOS DEL CLIENTE:", data)
        try:
            with transaction.atomic():
                # 1. Manejo del cliente
                cliente_info = data.get('cliente')
                
                if cliente_info and isinstance(cliente_info, dict):
                    nombre = cliente_info.get('nombre')
                    telefono = cliente_info.get('telefono')
                    direccion = cliente_info.get('direccion')
                    correo = cliente_info.get('correo')

                    if not telefono or not nombre:
                        return Response({'error': 'El nombre y teléfono son obligatorios.'}, status=status.HTTP_400_BAD_REQUEST)

                    cliente, created = Cliente.objects.get_or_create(
                        telefono=telefono,
                        defaults={
                            'nombre': nombre,
                            'direccion': direccion,
                            'correo': correo if correo else None
                        }
                    )
                    if not created:
                        cliente.nombre = nombre
                        cliente.direccion = direccion
                        cliente.save()
                else:
                    cliente_id = data.get('id_cliente', 1)
                    cliente = Cliente.objects.get(pk=cliente_id)

                # Obtenemos el estado inicial (por defecto 'recibido')
                estado_inicial = data.get('estado', 'recibido')

                # 2. Creamos el pedido principal
                pedido = Pedido.objects.create(
                    id_cliente=cliente,
                    total=data.get('total'),
                    estado=estado_inicial,
                    fecha_pedido=timezone.now(),
                    observaciones=data.get('observaciones', 'Pedido desde la web'),
                    pagado = data.get('pagado', False),
                    metodo_pago=data.get('metodo_pago')
                )

                # 3. Recorremos los productos del carrito para registrar cada detalle
                detalles = data.get('detalles', [])
                for item in detalles:
                    producto = Producto.objects.get(pk=item['id_producto'])
                    cantidad = item['cantidad']
                    subtotal = producto.precio * cantidad

                    # Guardar el detalle del pedido
                    Detallepedido.objects.create(
                        id_pedido_id=pedido.pk,
                        id_producto_id=producto.pk,
                        cantidad=cantidad,
                        subtotal=subtotal
                    )

                # 4. CONDICIÓN DE INVENTARIO AL CREAR:
                # Solo descontamos insumos si el pedido nace directamente en 'en preparación'
                if pedido.estado == 'en preparacion':
                    pedido.descontar_insumos_inventario()

                return Response({
                    "mensaje": "¡Pedido guardado con éxito!",
                    "id_pedido": pedido.id_pedido
                }, status=status.HTTP_201_CREATED)

        except Exception as e:
            print("ERROR DETALLADO:", str(e))
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        
        
class ProductoViewSet(viewsets.ModelViewSet):
    queryset = Producto.objects.all()
    serializer_class = ProductoSerializer
    
class ProductoinsumoViewSet(viewsets.ModelViewSet):
    queryset = Productoinsumo.objects.all()
    serializer_class = ProductoinsumoSerializer