# 🍔 Comidas Rápidas El Sitio — Backend

Sistema web y backend desarrollado en **Django** y **MySQL** para la operación de **Comidas Rápidas El Sitio**, enfocado en el modelo de **cocina oculta (dark kitchen)** con entregas exclusivamente a domicilio.

Permite recibir pedidos desde la página web y administrar desde el panel de control los pedidos, clientes, domiciliarios, pagos (incluyendo confirmación de cobros en efectivo) e inventario de insumos con trazabilidad y descuento automático por producto.

---

## 🚀 Funcionalidades principales

- **Recepción y gestión de pedidos (100% domicilio):**
  - Toma de pedidos desde la interfaz web.
  - Cambio de estado de los pedidos en base de datos.
  - Asignación de domiciliarios para cada entrega.
  - Marcado de estado de pago (clave para pedidos pagados en efectivo al momento de la entrega).
- **Gestión de clientes y domiciliarios:**
  - Administración y consulta de clientes y repartidores asociados a la operación.
- **Control de inventario y descuento de insumos:**
  - Definición de la cantidad de insumos requerida por cada producto.
  - Descuento automático de insumos en la base de datos cuando sale un producto/pedido.
  - Registro y consulta de movimientos de inventario para auditar entradas, salidas y descuentos.

---

## 🛠️ Tecnologías utilizadas

- **Python 3**
- **Django**
- **MySQL** (`PyMySQL`)
- **python-dotenv** (gestión de variables de entorno)

---

## 📁 Estructura del proyecto

```text
El sitio/
├── el_sitio_backend/       # Proyecto principal de Django (manage.py, apps, configuración)
├── .env.example            # Plantilla de variables de entorno necesarias
├── .gitignore              # Archivos excluidos del control de versiones
└── README.md               # Documentación del proyecto
```

---

## ⚙️ Instalación y configuración local

### 1. Clonar el repositorio
```bash
git clone <URL_DE_TU_REPOSITORIO>
cd "El sitio"
```

### 2. Crear y activar el entorno virtual
En Windows:
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```
*(Si aún no tienes generado tu `requirements.txt`, puedes instalar lo base con `pip install django pymysql python-dotenv`).*

### 4. Configurar variables de entorno
Crea un archivo `.env` en la raíz del proyecto (`El sitio/.env`) a partir de `.env.example` y completa tus datos locales de MySQL:

```env
SECRET_KEY=
DB_NAME=el_sitio
DB_USER=root
DB_PASSWORD=
DB_HOST=localhost
DB_PORT=3306
```

### 5. Crear la base de datos y ejecutar migraciones
Asegúrate de tener creada la base de datos `el_sitio` en MySQL y luego ejecuta:

```bash
cd el_sitio_backend
python manage.py check
python manage.py migrate
python manage.py runserver
```

La aplicación quedará disponible en `http://127.0.0.1:8000/`.

---

## 🔒 Seguridad

Las credenciales de base de datos y la `SECRET_KEY` se cargan desde variables de entorno (`.env`) y están excluidas del repositorio mediante `.gitignore`.
