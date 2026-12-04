// URL de tu API de productos en Django
const API_URL = '/api/producto/';

// Variable global para almacenar los ítems agregados al carrito
let carrito = [];

// 1. Cargar productos desde la API de Django al cargar la página
async function cargarProductos() {
    const contenedor = document.getElementById('contenedor-menu');
    if (!contenedor) return;
    contenedor.innerHTML = '<p style="text-align:center; color:#fff;">Cargando menú...</p>';

    try {
        const respuesta = await fetch(API_URL);
        
        if (!respuesta.ok) {
            throw new Error('Error en la respuesta de la red');
        }

        const productos = await respuesta.json();
        contenedor.innerHTML = ''; // Limpiamos el mensaje de carga

        if (productos.length === 0) {
            contenedor.innerHTML = '<p style="text-align:center; color:#fff;">No hay productos disponibles por el momento.</p>';
            return;
        }

        // Iterar sobre los productos traídos desde MySQL y dibujarlos en el HTML
        productos.forEach(producto => {
            const tarjeta = document.createElement('div');
            tarjeta.classList.add('card');

            const precioNum = parseFloat(producto.precio).toLocaleString('es-CO');

            tarjeta.innerHTML = `
                <div class="info-producto">
                    <h3>${producto.nombre}</h3>
                    <p>${producto.descripcion || 'Sin descripción disponible.'}</p>
                    <span class="precio">$${precioNum}</span>
                </div>
                <button class="btn-agregar" onclick="agregarAlCarrito(${producto.id_producto}, '${producto.nombre}', ${producto.precio})">
                    Agregar 🛒
                </button>
            `;

            contenedor.appendChild(tarjeta);
        });

    } catch (error) {
        console.error('Error al obtener productos:', error);
        contenedor.innerHTML = '<p style="text-align:center; color: #ff007f;">Error al conectar con la base de datos de Django.</p>';
    }
}

// 2. Función para agregar un producto al carrito
function agregarAlCarrito(id_producto, nombre, precio) {
    const precioNum = parseFloat(precio);
    
    const index = carrito.findIndex(item => item.id_producto === id_producto);
    
    if (index !== -1) {
        carrito[index].cantidad += 1;
    } else {
        carrito.push({ id_producto, nombre, precio: precioNum, cantidad: 1 });
    }
    
    actualizarCarritoUI();
}

// 3. Función para sacar un producto del carrito por su índice
function sacarDelCarrito(index) {
    carrito.splice(index, 1);
    actualizarCarritoUI();
}

// 4. Actualizar la vista del carrito, el total y los inputs de cantidad
function actualizarCarritoUI() {
    const listaCarrito = document.getElementById('lista-carrito');
    const totalPagar = document.getElementById('total-pagar');
    const carritoFlotante = document.getElementById('carrito-flotante');

    if (!listaCarrito || !totalPagar) return;

    listaCarrito.innerHTML = '';

    if (carrito.length === 0) {
        listaCarrito.innerHTML = '<li><em>No hay productos seleccionados.</em></li>';
        totalPagar.textContent = 'Total: $0';
        
        if (carritoFlotante) {
            carritoFlotante.style.display = 'none';
            const contadorF = document.getElementById('contador-flotante');
            const totalF = document.getElementById('total-flotante');
            if (contadorF) contadorF.textContent = '0';
            if (totalF) totalF.textContent = '$0';
        }
        return;
    }

    let total = 0;
    let cantidadTotalItems = 0;

    carrito.forEach((item, index) => {
        const subtotalItem = item.precio * item.cantidad;
        total += subtotalItem;
        cantidadTotalItems += item.cantidad;
        
        const li = document.createElement('li');
        li.style.display = 'flex';
        li.style.justifyContent = 'space-between';
        li.style.alignItems = 'center';
        li.style.marginBottom = '8px';

        li.innerHTML = `
            <span style="flex: 2; font-size: 14px;">${item.nombre}</span>
            <div style="display: flex; align-items: center; gap: 5px; flex: 2; justify-content: flex-end;">
                <input type="number" min="1" value="${item.cantidad}" 
                    onchange="actualizarCantidadInput(${index}, this.value)" 
                    style="width: 50px; text-align: center; padding: 4px; border-radius: 4px; border: 1px solid #444; background: #2a2a2a; color: #fff;">
                <span style="font-size: 13px; color: #00ff88; min-width: 70px; text-align: right;">$${subtotalItem.toLocaleString('es-CO')}</span>
                <button class="btn-eliminar" onclick="sacarDelCarrito(${index})" style="background: #ff007f; color: white; border: none; padding: 4px 8px; border-radius: 4px; cursor: pointer; font-size: 12px;">❌</button>
            </div>
        `;
        listaCarrito.appendChild(li);
    });

    totalPagar.textContent = `Total: $${total.toLocaleString('es-CO')}`;

    if (carritoFlotante) {
        carritoFlotante.style.display = 'block';
        
        const contadorFlotante = document.getElementById('contador-flotante');
        const totalFlotante = document.getElementById('total-flotante');
        
        if (contadorFlotante) contadorFlotante.textContent = cantidadTotalItems;
        if (totalFlotante) totalFlotante.textContent = `$${total.toLocaleString('es-CO')}`;
        
        carritoFlotante.onclick = irAlCarrito;
    }
}

// Función para cambiar la cantidad directamente desde el cuadro de texto del carrito
function actualizarCantidadInput(index, nuevaCantidad) {
    const cantidad = parseInt(nuevaCantidad);
    
    if (isNaN(cantidad) || cantidad <= 0) {
        carrito.splice(index, 1);
    } else {
        carrito[index].cantidad = cantidad;
    }
    
    actualizarCarritoUI();
}

// 6. Enviar pedido con Formulario de Datos y Método de Pago (Generado dinámicamente)
function enviarPedidoBackend(event) {
    if (event) event.preventDefault();

    if (carrito.length === 0) {
        alert("Tu carrito está vacío.");
        return;
    }

    const seccionCarrito = document.querySelector('.carrito-section');
    if (!seccionCarrito) return;

    seccionCarrito.innerHTML = `
        <div style="background: #1e1e1e; padding: 25px; border-radius: 12px; color: #fff; border: 2px solid #ff007f; max-width: 500px; margin: 0 auto;">
            <h2 style="color: #ff007f; margin-bottom: 15px; text-align: center;">Completa tus datos de entrega 📋</h2>
            <p style="color: #bbb; font-size: 14px; margin-bottom: 20px; text-align: center;">Por favor ingresa tu información para registrar tu pedido.</p>
            
            <form id="form-datos-cliente" onsubmit="procesarEnvioFinal(event)">
                <div style="margin-bottom: 15px; text-align: left;">
                    <label style="display: block; margin-bottom: 5px; font-weight: bold;">Nombre:</label>
                    <input type="text" id="cliente-nombre" required placeholder="Ej. Hanner Stiven" style="width: 100%; padding: 10px; border-radius: 6px; border: 1px solid #444; background: #2a2a2a; color: #fff; box-sizing: border-box;">
                </div>
                
                <div style="margin-bottom: 15px; text-align: left;">
                    <label style="display: block; margin-bottom: 5px; font-weight: bold;">Correo Electrónico (Opcional):</label>
                    <input type="email" id="cliente-email" placeholder="Ej. usuario@correo.com" style="width: 100%; padding: 10px; border-radius: 6px; border: 1px solid #444; background: #2a2a2a; color: #fff; box-sizing: border-box;">
                </div>

                <div style="margin-bottom: 15px; text-align: left;">
                    <label style="display: block; margin-bottom: 5px; font-weight: bold;">Teléfono / WhatsApp:</label>
                    <input type="tel" id="cliente-telefono" required placeholder="Ej. 3001234567" style="width: 100%; padding: 10px; border-radius: 6px; border: 1px solid #444; background: #2a2a2a; color: #fff; box-sizing: border-box;">
                </div>

                <div style="margin-bottom: 15px; text-align: left;">
                    <label style="display: block; margin-bottom: 5px; font-weight: bold;">Dirección de entrega:</label>
                    <input type="text" id="cliente-direccion" required placeholder="Ej. Calle 10 # 15-20" style="width: 100%; padding: 10px; border-radius: 6px; border: 1px solid #444; background: #2a2a2a; color: #fff; box-sizing: border-box;">
                </div>
                
                <!-- Método de Pago -->
                <div style="margin-bottom: 15px; text-align: left;">
                    <label style="display: block; margin-bottom: 5px; font-weight: bold;">Método de Pago:</label>
                    <select id="cliente-metodo-pago" required onchange="toggleComprobanteJs()" style="width: 100%; padding: 10px; border-radius: 6px; border: 1px solid #444; background: #2a2a2a; color: #fff; box-sizing: border-box;">
                        <option value="efectivo">Efectivo (Pago al recibir)</option>
                        <option value="transferencia">Transferencia (Nequi / Bancolombia)</option>
                    </select>
                </div>

                <!-- Sección dinámica de transferencia -->
                <div id="seccion-transferencia-js" style="display: none; margin-bottom: 15px; background: #2a2a2a; padding: 12px; border-radius: 6px; border: 1px dashed #ff007f; text-align: left;">
                    <p style="font-size: 13px; color: #ff007f; margin-bottom: 8px;"><strong>Nequi / Bre-B:</strong> 324 520 8978</p>
                    
                    <div style="margin-bottom: 10px;">
                        <label style="display: block; margin-bottom: 3px; font-weight: bold; font-size: 13px;">Nombre del Titular:</label>
                        <input type="text" id="cliente-titular" placeholder="Ej. Maria Perez" style="width: 100%; padding: 8px; border-radius: 6px; border: 1px solid #444; background: #1e1e1e; color: #fff; box-sizing: border-box;">
                    </div>

                    <div>
                        <label style="display: block; margin-bottom: 3px; font-weight: bold; font-size: 13px;">Nro. de Comprobante (Opcional):</label>
                        <input type="text" id="cliente-comprobante" placeholder="Ej. 987654321" style="width: 100%; padding: 8px; border-radius: 6px; border: 1px solid #444; background: #1e1e1e; color: #fff; box-sizing: border-box;">
                    </div>
                </div>

                <div style="margin-bottom: 20px; text-align: left;">
                    <label style="display: block; margin-bottom: 5px; font-weight: bold;">Observaciones (Opcional):</label>
                    <textarea id="cliente-observaciones" placeholder="Ej. Sin cebolla..." style="width: 100%; padding: 10px; border-radius: 6px; border: 1px solid #444; background: #2a2a2a; color: #fff; box-sizing: border-box; height: 80px; resize: none;"></textarea>
                </div>

                <div style="display: flex; gap: 10px;">
                    <button type="submit" style="flex: 2; background: #00ff88; color: #000; border: none; padding: 12px; border-radius: 6px; cursor: pointer; font-weight: bold; font-size: 15px;">
                        Confirmar y Enviar Pedido 🚀
                    </button>
                    <button type="button" onclick="location.reload()" style="flex: 1; background: #444; color: white; border: none; padding: 12px; border-radius: 6px; cursor: pointer; font-weight: bold; font-size: 14px;">
                        Cancelar ❌
                    </button>
                </div>
            </form>
        </div>
    `;
}

// Función auxiliar para mostrar u ocultar los campos de transferencia
function toggleComprobanteJs() {
    const metodo = document.getElementById('cliente-metodo-pago').value;
    const seccionTransferencia = document.getElementById('seccion-transferencia-js');
    if (seccionTransferencia) {
        seccionTransferencia.style.display = (metodo === 'transferencia') ? 'block' : 'none';
    }
}

// 7. Procesar y enviar los datos finales al Backend de Django
function procesarEnvioFinal(event) {
    event.preventDefault();

    const nombreCompleto = document.getElementById('cliente-nombre').value.trim();
    const emailCliente = document.getElementById('cliente-email').value.trim();
    const telefono = document.getElementById('cliente-telefono').value.trim();
    const direccion = document.getElementById('cliente-direccion').value.trim();
    const observacionesTexto = document.getElementById('cliente-observaciones').value.trim();

    const metodoPago = document.getElementById('cliente-metodo-pago').value;
    const titularPago = document.getElementById('cliente-titular').value.trim();
    const comprobante = document.getElementById('cliente-comprobante').value.trim();

    if (!nombreCompleto || !telefono || !direccion) {
        alert("Por favor completa todos los campos obligatorios de entrega.");
        return;
    }

    if (metodoPago === 'transferencia' && !titularPago) {
        alert("Por favor ingresa el nombre del titular de la cuenta para validar la transferencia.");
        document.getElementById('cliente-titular').focus();
        return;
    }

    const estaPagado = (metodoPago === 'transferencia');
    const total = carrito.reduce((sum, item) => sum + (item.precio * item.cantidad), 0);

    const datosPedido = {
        cliente: {
            nombre: nombreCompleto,
            correo: emailCliente !== "" ? emailCliente : null,
            telefono: telefono,
            direccion: direccion
        },
        correo: emailCliente !== "" ? emailCliente : null,
        total: total,
        estado: 'recibido',
        pagado: estaPagado,
        metodo_pago: metodoPago,
        titular_cuenta: titularPago !== "" ? titularPago : 'No aplica (Efectivo)',
        comprobante: comprobante !== "" ? comprobante : 'Sin comprobante',
        observaciones: observacionesTexto !== "" ? observacionesTexto : 'Sin observaciones',
        detalles: carrito.map(item => ({
            id_producto: item.id_producto,
            cantidad: item.cantidad
        }))
    };

    fetch('/api/pedidos/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(datosPedido)
    })
    .then(response => {
        if (!response.ok) {
            throw new Error('Error al registrar el pedido en la base de datos.');
        }
        return response.json();
    })
    .then(data => {
        // --- CONSTRUCCIÓN DEL MENSAJE Y ENLACE DE WHATSAPP ---
        const numeroWhatsAppNegocio = "573245208978"; 
        
        // CORRECCIÓN AQUÍ: Se añadió el asterisco (*) que faltaba en item.precio * item.cantidad
        let detalleProductosTexto = carrito.map(item => `- ${item.cantidad}x ${item.nombre} ($${(item.precio * item.cantidad).toLocaleString('es-CO')})`).join('%0A');
        
        let textoMensaje = `¡Hola! Comidas Rápidas El Sitio 🍔\n\n` +
                            `Nuevo pedido registrado *#${data.id_pedido}*\n` +
                            `----------------------------------\n` +
                            `*Cliente:* ${nombreCompleto}\n` +
                            `*Teléfono:* ${telefono}\n` +
                            `*Dirección:* ${direccion}\n` +
                            `*Método de pago:* ${metodoPago.toUpperCase()}\n` +
                            (metodoPago === 'transferencia' ? `*Titular:* ${titularPago}\n*Comprobante:* ${comprobante}\n` : ``) +
                            `----------------------------------\n` +
                            `*Productos:*\n${detalleProductosTexto.replace(/%0A/g, '\n')}\n` +
                            `----------------------------------\n` +
                            `*Total a pagar:* $${total.toLocaleString('es-CO')}\n` +
                            `*Observaciones:* ${observacionesTexto || 'Ninguna'}`;

        const urlWhatsApp = `https://wa.me/${numeroWhatsAppNegocio}?text=` + encodeURIComponent(textoMensaje);

        const seccionCarrito = document.querySelector('.carrito-section');
        seccionCarrito.innerHTML = `
            <div style="background: #1e1e1e; padding: 25px; border-radius: 12px; text-align: center; color: #fff; border: 2px solid #00ff88; max-width: 500px; margin: 0 auto;">
                <h2 style="color: #00ff88; margin-bottom: 10px;">¡Pedido #${data.id_pedido} Exitoso! 🎉</h2>
                <p style="font-size: 16px; margin: 10px 0;">Método de pago: <strong style="text-transform: uppercase;">${metodoPago}</strong></p>
                <p style="color: #bbb; font-size: 14px; margin-bottom: 20px;">Tu orden ha sido registrada correctamente en el sistema.</p>
                
                <!-- BOTÓN PARA ENVIAR A WHATSAPP -->
                <a href="${urlWhatsApp}" target="_blank" style="display: block; background: #25d366; color: white; text-decoration: none; padding: 14px; border-radius: 6px; font-weight: bold; font-size: 16px; margin-bottom: 12px; box-shadow: 0 0 10px rgba(37,211,102,0.4);">
                    Confirmar pedido por WhatsApp 📱
                </a>

                <button onclick="location.reload()" style="background: #ff007f; color: white; border: none; padding: 12px 25px; border-radius: 6px; cursor: pointer; font-weight: bold; width: 100%;">
                    Hacer otro pedido 🍔
                </button>
            </div>
        `;
        carrito = [];
    })
    .catch(error => {
        console.error('Error:', error);
        alert("Hubo un error al guardar el pedido.");
    });
}

// Función para hacer scroll suave hacia la sección del carrito
function irAlCarrito() {
    const seccionCarrito = document.querySelector('.carrito-section');
    if (seccionCarrito) {
        seccionCarrito.scrollIntoView({ behavior: 'smooth' });
    }
}

// Función para consultar el estado de un pedido por ID
async function consultarEstadoPedido() {
    const idInput = document.getElementById('input-id-pedido').value.trim();
    const contenedorResultado = document.getElementById('resultado-estado');

    if (!idInput) {
        contenedorResultado.innerHTML = '<p style="color: #ff007f;">Por favor ingresa un número de pedido válido.</p>';
        return;
    }

    contenedorResultado.innerHTML = '<p style="color: #aaa;">Buscando pedido...</p>';

    try {
        const respuesta = await fetch(`/api/pedidos/${idInput}/`);
        
        if (respuesta.status === 404) {
            contenedorResultado.innerHTML = `<p style="color: #ff007f;">No se encontró ningún pedido con el ID #${idInput}.</p>`;
            return;
        }

        if (!respuesta.ok) {
            throw new Error('Error al consultar el pedido');
        }

        const pedido = await respuesta.json();

        const estadosInfo = {
            'recibido': { texto: 'Recibido 🟢', color: '#00ff88' },
            'en preparación': { texto: 'En Preparación 👨‍🍳', color: '#ffaa00' },
            'listo': { texto: 'Listo para Entrega 🍕', color: '#00ffff' },
            'en camino': { texto: 'En Camino 🛵', color: '#1e90ff' },
            'entregado': { texto: 'Entregado ✅', color: '#00ff88' },
            'cancelado': { texto: 'Cancelado ❌', color: '#ff007f' }
        };

        const info = estadosInfo[pedido.estado] || { texto: pedido.estado, color: '#fff' };

        // 🔍 AQUÍ ESTÁ EL TRUCO: Creamos el botón de cancelar solo si el estado es 'recibido'
        let botonCancelarHTML = '';
        if (pedido.estado === 'recibido') {
            botonCancelarHTML = `
                <button onclick="cancelarPedido(${pedido.id_pedido})" style="margin-top: 15px; width: 100%; background: #ff007f; color: #fff; border: none; padding: 10px; border-radius: 5px; font-weight: bold; cursor: pointer;">
                    CANCELAR PEDIDO
                </button>
            `;
        }

        contenedorResultado.innerHTML = `
            <div style="background: #222; padding: 15px; border-radius: 8px; border: 1px solid ${info.color}; display: inline-block; margin-top: 10px; text-align: left; width: 100%; max-width: 400px;">
                <p style="margin: 0; font-size: 16px; color: #fff;">Pedido <strong>#${pedido.id_pedido}</strong></p>
                <p style="margin: 5px 0 0 0; font-size: 18px; color: ${info.color}; font-weight: bold;">
                    Estado: ${info.texto}
                </p>
                <p style="margin: 5px 0 0 0; font-size: 14px; color: #1e90ff;">
                    🛵 Domiciliario: <strong>${pedido.nombre_domiciliario || 'Por asignar'}</strong>
                </p>
                <p style="margin: 5px 0 0 0; font-size: 14px; color: #aaa;">Total: $${parseFloat(pedido.total).toLocaleString('es-CO')}</p>
                
                ${botonCancelarHTML}
            </div>
        `;

    } catch (error) {
        console.error('Error:', error);
        contenedorResultado.innerHTML = '<p style="color: #ff007f;">Error al consultar el estado del pedido.</p>';
    }
}

function cancelarPedido(idPedido) {
    if (!confirm("¿Estás seguro de que deseas cancelar este pedido?")) {
        return;
    }

    // Nota: Si usas rutas relativas en el fetch anterior, puedes dejar '/api/pedidos/' o la URL completa
    fetch(`/api/pedidos/${idPedido}/`, {
        method: 'PATCH',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            estado: 'cancelado'
        })
    })
    .then(response => {
        if (response.ok) {
            alert("¡Pedido cancelado con éxito y stock devuelto!");
            consultarEstadoPedido(); // Vuelve a consultar automáticamente para actualizar la tarjeta
        } else {
            alert("Hubo un error al cancelar el pedido.");
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert("No se pudo conectar con el servidor.");
    });
}

// Ejecutar al cargar el documento
document.addEventListener('DOMContentLoaded', cargarProductos);