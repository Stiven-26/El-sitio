# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models, transaction
from django.utils import timezone



class Cliente(models.Model):
    id_cliente = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100)
    telefono = models.CharField(max_length=20)
    direccion = models.CharField(max_length=150)
    correo = models.CharField(max_length=100, blank=True, null=True)
    
    def __str__(self):
        return self.nombre

    class Meta:
        managed = False
        db_table = 'cliente'


class Detallepedido(models.Model):
    id_detalle = models.AutoField(primary_key=True)
    cantidad = models.IntegerField()
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    id_pedido = models.ForeignKey('Pedido', models.DO_NOTHING, db_column='id_pedido')
    id_producto = models.ForeignKey('Producto', models.DO_NOTHING, db_column='id_producto')

    class Meta:
        managed = False
        db_table = 'detallepedido'


class Domiciliario(models.Model):
    id_domiciliario = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100)
    telefono = models.CharField(max_length=20)
    medio_transporte = models.CharField(max_length=9, blank=True, null=True)
    disponible = models.IntegerField(blank=True, null=True)
    fecha_registro = models.DateTimeField(blank=True, null=True)
    
    def __str__(self):
        return self.nombre

    class Meta:
        managed = False
        db_table = 'domiciliario'


class Insumo(models.Model):
    id_insumo = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100)
    unidad_medida = models.CharField(max_length=20, blank=True, null=True)
    cantidad_disponible = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    cantidad_minima = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    
    def __str__(self):
        return self.nombre

    class Meta:
        managed = False
        db_table = 'insumo'


class Movimientoinventario(models.Model):
    id_movimiento = models.AutoField(primary_key=True)
    tipo = models.CharField(max_length=7)
    cantidad = models.DecimalField(max_digits=10, decimal_places=2)
    fecha_movimiento = models.DateTimeField(blank=True, null=True)
    descripcion = models.TextField(blank=True, null=True)
    id_insumo = models.ForeignKey(Insumo, models.DO_NOTHING, db_column='id_insumo')

    class Meta:
        managed = False
        db_table = 'movimientoinventario'


class Pedido(models.Model):
    # Opciones exactas basadas en el ENUM de tu base de datos MySQL
    ESTADOS_OPCIONES = [
        ('recibido', 'Recibido'),
        ('en preparacion', 'En preparacion'),
        ('listo', 'Listo'),
        ('en camino', 'En camino'),
        ('entregado', 'Entregado'),
        ('cancelado', 'Cancelado'),
        ('rechazado', 'Rechazado'),
    ]

    id_pedido = models.AutoField(primary_key=True)
    fecha_pedido = models.DateTimeField(blank=True, null=True)
    estado = models.CharField(max_length=14, choices=ESTADOS_OPCIONES, blank=True, null=True)
    total = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    observaciones = models.TextField(blank=True, null=True)
    id_cliente = models.ForeignKey(Cliente, models.DO_NOTHING, db_column='id_cliente')
    id_domiciliario = models.ForeignKey(Domiciliario, models.DO_NOTHING, db_column='id_domiciliario', blank=True, null=True)
    pagado = models.BooleanField(default=False)
    metodo_pago = models.CharField(max_length=50)
    
    def __str__(self):
        return f"Pedido #{self.id_pedido}"

    def save(self, *args, **kwargs):
        # 1. Verificamos el estado anterior si el pedido ya existe en la base de datos
        estado_anterior = None
        if self.pk:
            try:
                original = Pedido.objects.get(pk=self.pk)
                estado_anterior = original.estado
            except Pedido.DoesNotExist:
                pass

        # 2. Dejamos que Django guarde el pedido primero
        super().save(*args, **kwargs)

        # 3. Evaluamos la lógica de inventario de forma atómica
        with transaction.atomic():
            if estado_anterior is None:
                # Si el pedido se creó de una vez en 'en preparacion'
                if self.estado == 'en preparacion':
                    self.descontar_insumos_inventario()
            else:
                # ── ¡NUEVA REGLA AQUÍ! ──
                # Si antes estaba en 'recibido' (o vacío) y ahora pasa a 'en preparación'
                if estado_anterior == 'recibido' and self.estado == 'en preparacion':
                    self.descontar_insumos_inventario()

                # Caso A: Cancelación a tiempo (Devuelve stock al inventario)
                elif estado_anterior in ['en preparacion'] and self.estado == 'cancelado':
                    self.devolver_insumos_inventario()
                
                # Caso B: Rechazado en puerta (NO devuelve stock, cuenta como merma)
                elif estado_anterior in ['en camino'] and self.estado == 'rechazado':
                    self.registrar_merma_inventario()
                
    def descontar_insumos_inventario(self):
        # Recorremos los detalles del pedido asociados
        for detalle in self.detallepedido_set.all():
            for prod_insumo in detalle.id_producto.productoinsumo_set.all():
                insumo = prod_insumo.id_insumo
                cantidad_a_gastar = prod_insumo.cantidad_usada * detalle.cantidad
                
                # Descontamos el stock disponible
                if insumo.cantidad_disponible is not None:
                    insumo.cantidad_disponible -= cantidad_a_gastar
                else:
                    insumo.cantidad_disponible = -cantidad_a_gastar
                insumo.save()
                
                # Registramos el movimiento de salida en el inventario
                Movimientoinventario.objects.create(
                    tipo='salida',
                    cantidad=cantidad_a_gastar,
                    fecha_movimiento=timezone.now(),
                    descripcion=f"Consumo por Pedido #{self.id_pedido}",
                    id_insumo=insumo
                )

    def devolver_insumos_inventario(self):
        # Recorremos los detalles del pedido para reintegrar los ingredientes
        for detalle in self.detallepedido_set.all():
            for prod_insumo in detalle.id_producto.productoinsumo_set.all():
                insumo = prod_insumo.id_insumo
                cantidad_a_devolver = prod_insumo.cantidad_usada * detalle.cantidad
                
                # Sumamos de vuelta al stock disponible
                if insumo.cantidad_disponible is not None:
                    insumo.cantidad_disponible += cantidad_a_devolver
                else:
                    insumo.cantidad_disponible = cantidad_a_devolver
                insumo.save()
                
                # Registramos el movimiento de entrada (devolución por cancelación)
                Movimientoinventario.objects.create(
                    tipo='entrada',
                    cantidad=cantidad_a_devolver,
                    fecha_movimiento=timezone.now(),
                    descripcion=f"Devolución por cancelación Pedido #{self.id_pedido}",
                    id_insumo=insumo
                )
                
    def registrar_merma_inventario(self):
        # Recorremos los detalles del pedido para dejar constancia de la pérdida en el Kardex
        for detalle in self.detallepedido_set.all():
            for prod_insumo in detalle.id_producto.productoinsumo_set.all():
                insumo = prod_insumo.id_insumo
                cantidad_merma = prod_insumo.cantidad_usada * detalle.cantidad
                
                # NOTA TÉCNICA: No tocamos insumo.cantidad_disponible 
                # porque esos insumos ya se habían restado al pasar a 'en preparacion'.
                # Solo registramos el movimiento formal de auditoría como merma/rechazo.
                
                Movimientoinventario.objects.create(
                    tipo='salida', # O se mantiene como salida, pero aclarado en la descripción
                    cantidad=cantidad_merma,
                    fecha_movimiento=timezone.now(),
                    descripcion=f"Merma por Pedido Rechazado #{self.id_pedido}",
                    id_insumo=insumo
                )

    class Meta:
        managed = False
        db_table = 'pedido'
        
        
class Producto(models.Model):
    id_producto = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True, null=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    disponible = models.IntegerField(blank=True, null=True)
    
    def __str__(self):
        return self.nombre

    class Meta:
        managed = False
        db_table = 'producto'


class Productoinsumo(models.Model):
    id_productoinsumo = models.AutoField(primary_key=True)
    cantidad_usada = models.DecimalField(max_digits=10, decimal_places=2)
    id_producto = models.ForeignKey(Producto, models.DO_NOTHING, db_column='id_producto')
    id_insumo = models.ForeignKey(Insumo, models.DO_NOTHING, db_column='id_insumo')

    class Meta:
        managed = False
        db_table = 'productoinsumo'
        unique_together = (('id_producto', 'id_insumo'),)
