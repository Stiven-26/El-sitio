Este es un proyecto de desarrollo web que trata sobre un sistema que hace los pedidos por una pagina web 
en el panel de administracion podremos ver los pedidos, clientes, domiciliarios, insumos y todo el procesos 
como ver los movimientos de inventario de los insumos a la hora de salir un producto, como se hace el descuento de cada insumo
y la cantidad de insumo que lleva cada producto 

adicional podemos interactuar con la base de datos cambiando los pedidos de estado, asignarles domiciliarios y marcar si esta pagado en caso que sea en efectivo
ya que al ser una cocina oculta solo se hacen entregas a domicilio 

a continuacion les proporciono la estructura

# Comidas Rápidas El Sitio — Backend

Sistema backend desarrollado en **Django** y **MySQL** para la gestión operativa de **Comidas Rápidas El Sitio** (pedidos, menú, inventario y administración).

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

1. instalacion y configuracion local

git clone <URL_DE_TU_REPOSITORIO>
cd "El sitio"

2. creacion y activacion del entorno virtual

python -m venv venv
venv\Scripts\activate

3. instalar dependencias

pip install django pymysql python-dotenv

pip install -r requirements.txt

4. Configurar variables de entorno
Crea un archivo .env en la raíz del proyecto (El sitio/.env) con la siguiente estructura y complétalo con tus credenciales locales de MySQL:

SECRET_KEY=
DB_NAME=el_sitio
DB_USER=root
DB_PASSWORD=
DB_HOST=localhost
DB_PORT=3306

5. Crear la base de datos y ejecutar migraciones
Asegúrate de tener creada la base de datos el_sitio en MySQL y luego ejecuta:

cd el_sitio_backend
python manage.py check
python manage.py migrate
python manage.py runserver
DB_PASSWORD=tu_contraseña_mysql
DB_HOST=localhost
DB_PORT=3306
