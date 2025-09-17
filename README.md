# Sistema de Gestión en Python

Este proyecto es un sistema de gestión desarrollado en Python, diseñado para administrar clientes, productos, ventas y comprobantes. Incluye una interfaz gráfica y módulos organizados para facilitar el mantenimiento y la escalabilidad.

## Características principales
- Gestión de clientes y productos
- Registro y reporte de ventas
- Generación de comprobantes
- Interfaz gráfica de usuario (UI)
- Módulos organizados por funcionalidades

## Estructura del proyecto
```
Controlador/        # Lógica de negocio y controladores
Conexion/           # Módulo de conexión a base de datos
UI/                 # Archivos de interfaz gráfica (Qt Designer .ui)
Vista/              # Vistas y pantallas de la aplicación
images/             # Imágenes y recursos gráficos
main.py             # Archivo principal de ejecución
```

## Requisitos
- Python 3.10 o superior
- PyQt5 (para la interfaz gráfica)

Puedes instalar las dependencias principales con:
```
pip install pyqt5
```

## Ejecución
Ejecuta el archivo principal desde la terminal:
```
python main.py
```

## Notas
- Personaliza la conexión a la base de datos en `Conexion/conexion.py` si es necesario.
- Los archivos `.ui` pueden ser editados con Qt Designer.

---

¡Contribuciones y sugerencias son bienvenidas!
