from django.contrib import admin
from .models import Pedido, Producto, Cliente, Domiciliario, Productoinsumo, Detallepedido, Movimientoinventario, Insumo
from django import forms

@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = [
        'id_pedido',       # Ojo: El primer campo de la lista actúa como link al detalle, por eso no puede ser editable
        'id_cliente', 
        'total', 
        'estado',          # <-- Debe estar aquí
        'id_domiciliario', # <-- Debe estar aquí
        'metodo_pago',   
        'pagado',        # <-- Debe estar aquí si quieres marcarlo rápido
        'fecha_pedido'
    ]
    
    # Aquí defines cuáles de los anteriores se pueden editar con un menú desplegable directo en la tabla:
    list_editable = ['estado', 'id_domiciliario', 'pagado']

    list_filter = ['estado', 'metodo_pago', 'pagado', 'id_domiciliario']
    search_fields = ['id_pedido', 'id_cliente__nombre']

    # --- LÓGICA REFINADA DE DISPONIBILIDAD DEL DOMICILIARIO ---
    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        
        # Si el pedido tiene un domiciliario asignado
        if obj.id_domiciliario:
            # 1. Solo pasa a Ocupado (0) cuando el pedido cambia a "en camino"
            if obj.estado == 'en camino':
                obj.id_domiciliario.disponible = 0
                obj.id_domiciliario.save(update_fields=['disponible'])
            
            # 2. Se libera y pasa a Disponible (1) cuando se entrega o cancela
            elif obj.estado in ['entregado', 'cancelado']:
                obj.id_domiciliario.disponible = 1
                obj.id_domiciliario.save(update_fields=['disponible'])
                
class ProductoInsumoInline(admin.tabularInline if hasattr(admin, 'tabularInline') else admin.TabularInline):
    model = Productoinsumo
    extra = 1
                
@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ('id_producto', 'nombre', 'precio', 'descripcion', 'disponible')
    inlines = [ProductoInsumoInline]
    search_fields = ('nombre',)
    
@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display= ('nombre', 'id_cliente', 'telefono', 'direccion', 'correo')
    search_fields = ('nombre',)
    
DISPONIBILIDAD_CHOICES = [
    (1, 'Disponible 🟢'),
    (0, 'Ocupado 🔴'),
]

@admin.register(Domiciliario)
class DomiciliarioAdmin(admin.ModelAdmin):
    list_display = ['id_domiciliario', 'nombre', 'telefono', 'medio_transporte', 'disponible', 'estado_disponibilidad', 'fecha_registro']
    list_editable = ['disponible']
    list_filter = ['disponible', 'medio_transporte']
    search_fields = ['nombre', 'telefono']

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if db_field.name == 'disponible':
            kwargs['widget'] = forms.Select(choices=DISPONIBILIDAD_CHOICES)
        return super().formfield_for_dbfield(db_field, request, **kwargs)

    @admin.display(description='Estado')
    def estado_disponibilidad(self, obj):
        if obj.disponible == 1:
            return "Disponible 🟢"
        return "Ocupado 🔴"
    

class DetallePedidoInline(admin.TabularInline):
    model = Detallepedido
    # Apunta a la llave foránea que relaciona el detalle con el pedido
    fk_name = 'id_pedido' 
    extra = 1  # Filas vacías adicionales para agregar productos rápido
        
@admin.register(Detallepedido)
class DetallepedidoAdmin(admin.ModelAdmin):
    list_display = ['id_detalle', 'id_pedido', 'id_producto', 'cantidad', 'subtotal']
    search_fields = ['id_pedido__id_pedido', 'id_producto__nombre']
    
@admin.register(Movimientoinventario)
class MovimientoinventarioAdmin(admin.ModelAdmin):
    list_display = ('id_movimiento','id_insumo', 'tipo', 'cantidad', 'fecha_movimiento', 'descripcion')
    search_fields = ('fecha_movimiento',)
    

# 1. Define las opciones permitidas (Valor en BD, Etiqueta visible)
UNIDADES_MEDIDA_CHOICES = [
    ('kg', 'kg (Kilogramos)'),
    ('g', 'g (Gramos)'),
    ('unidades', 'unidades'),
    ('porciones', 'porciones'),
    ('tajadas', 'tajadas'),
]

# 2. Crea un formulario personalizado para el administrador
class InsumoAdminForm(forms.ModelForm):
    unidad_medida = forms.ChoiceField(
        choices=UNIDADES_MEDIDA_CHOICES,
        required=False,
        label="Unidad de medida"
    )

    class Meta:
        model = Insumo
        fields = '__all__'

# 3. Asocia el formulario a tu admin
@admin.register(Insumo)
class InsumoAdmin(admin.ModelAdmin):
    form = InsumoAdminForm
    list_display = ('id_insumo', 'nombre', 'unidad_medida', 'cantidad_disponible', 'cantidad_minima')
    list_editable = ['cantidad_disponible']
    search_fields = ('nombre',)
    

@admin.register(Productoinsumo)
class ProductoinsumoAdmin(admin.ModelAdmin):
    list_display = ('id_productoinsumo', 'id_producto', 'id_insumo', 'cantidad_usada')
    search_fields = ('id_producto__nombre', 'id_insumo__nombre') # Te permite buscar por el nombre del producto o del insumo
    list_editable =['cantidad_usada']
    list_filter = ('id_producto', 'id_insumo')