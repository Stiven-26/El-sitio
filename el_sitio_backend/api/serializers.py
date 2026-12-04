from rest_framework import serializers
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

class ClienteSerializers(serializers.ModelSerializer):
    class Meta:
        model = Cliente  # Asegúrate de que el modelo en tu models.py se llame 'Cliente' (o cámbialo por el nombre real de tu tabla)
        fields = '__all__'
        
class DetallepedidoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Detallepedido
        fields = '__all__'

class DomiciliarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Domiciliario
        fields = '__all__'

class InsumoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Insumo
        fields = '__all__'

class MovimientoinventarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Movimientoinventario
        fields = '__all__'

from rest_framework import serializers
from .models import Pedido

class PedidoSerializer(serializers.ModelSerializer):
    # Creamos un campo personalizado para asegurar que viaje el nombre o 'Por asignar'
    nombre_domiciliario = serializers.SerializerMethodField()

    class Meta:
        model = Pedido
        
        fields = [
            'id_pedido', 
            'fecha_pedido', 
            'estado', 
            'total', 
            'observaciones', 
            'pagado', 
            'metodo_pago', 
            'id_cliente', 
            'id_domiciliario', 
            'nombre_domiciliario' # <--- Lo incluimos aquí
        ]

    def get_nombre_domiciliario(self, obj):
        # Si el pedido tiene un domiciliario asignado, devuelve su nombre real
        if obj.id_domiciliario:
            return obj.id_domiciliario.nombre
        # Si está vacío, devuelve este texto para la página web
        return 'Por asignar'
        
class ProductoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Producto
        fields = '__all__'
        
class ProductoinsumoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Productoinsumo
        fields = '__all__'