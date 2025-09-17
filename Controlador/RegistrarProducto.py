import sys
from PyQt5 import QtCore, QtGui, QtWidgets, uic
from PyQt5.QtWidgets import QMessageBox
import pymssql

class ManProducto:
    def __init__(self):
        try:
            # Conexión a la base de datos
            self.conn = pymssql.connect(
                server="localhost",
                user="sa",
                password="12345678",
                database="SISTEMA"
            )
            self.cursor = self.conn.cursor()
        except pymssql.Error as e:
            print(f"Error al conectar a la base de datos: {e}")
            sys.exit(1)  # Salir si no se puede conectar

    def buscar_producto(self, id_producto=None, nombre=None, descripcion=None):
        try:
            # Consulta SQL para buscar productos con parámetros
            query = "SELECT * FROM PRODUCTO WHERE 1=1"
            params = []

            if id_producto:
                query += " AND ID_Producto = %s"
                params.append(id_producto)
            if nombre:
                query += " AND Nombre LIKE %s"
                params.append(f"%{nombre}%")
            if descripcion:
                query += " AND Descripcion LIKE %s"
                params.append(f"%{descripcion}%")
            
            self.cursor.execute(query, params)
            return self.cursor.fetchall()

        except pymssql.Error as e:
            print(f"Error en la consulta de búsqueda: {e}")
            return []

    def eliminar_producto(self, id_producto=None, nombre=None, descripcion=None):
        try:
            # Consulta SQL para eliminar producto(s)
            query = "DELETE FROM PRODUCTO WHERE 1=1"
            params = []

            if id_producto:
                query += " AND ID_Producto = %s"
                params.append(id_producto)
            if nombre:
                query += " AND Nombre LIKE %s"
                params.append(f"%{nombre}%")
            if descripcion:
                query += " AND Descripcion LIKE %s"
                params.append(f"%{descripcion}%")
            
            self.cursor.execute(query, params)
            self.conn.commit()
            print(f"Producto(s) eliminado(s) correctamente.")

        except pymssql.Error as e:
            print(f"Error en la consulta de eliminación: {e}")
            self.conn.rollback()

    def obtener_todos_los_productos(self):
        try:
            # Consulta para obtener todos los productos
            query = "SELECT * FROM PRODUCTO"
            self.cursor.execute(query)
            return self.cursor.fetchall()

        except pymssql.Error as e:
            print(f"Error al obtener todos los productos: {e}")
            return []

    def modificar_producto(self, id_producto, nombre, descripcion, precio, stock):
        try:
            # Consulta SQL para actualizar el producto
            sql = """
                UPDATE PRODUCTO
                SET Nombre = %s, Descripcion = %s, Precio = %s, Stock = %s
                WHERE ID_Producto = %s
            """
            # Ejecutar la consulta con los parámetros correctos
            self.cursor.execute(sql, (nombre, descripcion, precio, stock, id_producto))  # Usa self.cursor, no self.conexion
            self.conn.commit()  # Usa self.conn, no self.conexion
        except Exception as e:
            print("Error al modificar el producto:", e)


    def agregar_producto(self, id_producto, nombre, descripcion, precio, stock):
        try:
            query = """INSERT INTO PRODUCTO (ID_Producto, Nombre, Descripcion, Precio, Stock) 
                        VALUES (%s, %s, %s, %s, %s)"""
            params = (id_producto, nombre, descripcion, precio, stock)
            self.cursor.execute(query, params)
            self.conn.commit()
            print("Producto agregado correctamente.")
        except pymssql.Error as e:
            print(f"Error al agregar el producto: {e}")
            self.conn.rollback()

    def limpiar_campos(self):
        self.txtCod.clear()
        self.txtNombre.clear()
        self.txtDescripcion.clear()
        self.txtPrecio.clear()
        self.txtStock.clear()
    
    def cerrar_conexion(self):
        """Cerrar cursor y conexión"""
        try:
            if self.cursor:
                self.cursor.close()
            if self.conn:
                self.conn.close()
        except pymssql.Error as e:
            print(f"Error al cerrar la conexión: {e}")

class Buscar_Pro(QtWidgets.QMainWindow):
    def __init__(self):
        super(Buscar_Pro, self).__init__()
        uic.loadUi("UI/ManProducto.ui", self)  # Cargar el archivo .ui
        
        self.tblListaProductos = self.findChild(QtWidgets.QTableWidget, 'tblListaProductos')
        self.txtCod = self.findChild(QtWidgets.QLineEdit, 'txtCod')
        self.txtNombre = self.findChild(QtWidgets.QLineEdit, 'txtNombre')
        self.txtDescripcion = self.findChild(QtWidgets.QLineEdit, 'txtDescripcion')
        self.txtPrecio = self.findChild(QtWidgets.QLineEdit, 'txtPrecio')
        self.txtStock = self.findChild(QtWidgets.QLineEdit, 'txtStock')
        self.btnSalir = self.findChild(QtWidgets.QPushButton, 'btnSalir')
        self.btnBuscar = self.findChild(QtWidgets.QPushButton, 'btnBuscar')
        self.btnActualizar = self.findChild(QtWidgets.QPushButton, 'btnActualizar')
        self.btnEliminar = self.findChild(QtWidgets.QPushButton, 'btnEliminar')
        self.btnModificar = self.findChild(QtWidgets.QPushButton, 'btnModificar')
        self.btnLimpiar = self.findChild(QtWidgets.QPushButton, 'btnLimpiar')
        self.btnAgregar = self.findChild(QtWidgets.QPushButton, 'btnAgregar')

        # Instancia la clase de manejo de productos
        self.mantenimiento = ManProducto()

        # Conexión de los botones a sus respectivas funciones
        self.btnBuscar.clicked.connect(self.buscar_producto)
        self.btnEliminar.clicked.connect(self.eliminar_producto)
        self.btnActualizar.clicked.connect(self.actualizar_lista_productos)
        self.btnSalir.clicked.connect(self.close)
        self.btnModificar.clicked.connect(self.modificar_producto)
        self.btnLimpiar.clicked.connect(self.limpiar_campos)
        self.btnAgregar.clicked.connect(self.agregar_producto)

    def mostrar_mensaje(self, tipo, titulo, mensaje):
        """Mostrar mensajes de tipo (info, advertencia, error)"""
        msg = QMessageBox()
        msg.setIcon(tipo)
        msg.setWindowTitle(titulo)
        msg.setText(mensaje)
        msg.exec_()

    def buscar_producto(self):
        # Obtener los datos de los campos de búsqueda
        id_producto = self.txtCod.text()
        nombre = self.txtNombre.text()

        if not id_producto and not nombre:
            self.mostrar_mensaje(QMessageBox.Warning, "Campos Vacíos", "Debe ingresar al menos un dato para buscar.")
            return

        try:
            # Buscar los productos
            productos = self.mantenimiento.buscar_producto(id_producto, nombre)

            # Limpiar la tabla
            self.tblListaProductos.setRowCount(0)

            # Si se encuentran productos
            if productos:
                for producto in productos:
                    row_position = self.tblListaProductos.rowCount()
                    self.tblListaProductos.insertRow(row_position)
                    for col, value in enumerate(producto):
                        self.tblListaProductos.setItem(row_position, col, QtWidgets.QTableWidgetItem(str(value)))

                # Si solo hay un producto, rellenar los campos con sus datos
                if len(productos) == 1:
                    producto = productos[0]  # Tomar el primer (y único) producto
                    self.txtCod.setText(str(producto[0]))  # Código
                    self.txtNombre.setText(str(producto[1]))  # Nombre
                    self.txtDescripcion.setText(str(producto[2]))  # Descripción
                    self.txtPrecio.setText(str(producto[4]))  # Precio
                    self.txtStock.setText(str(producto[3]))  # Stock
            else:
                self.mostrar_mensaje(QMessageBox.Information, "Búsqueda Completa", "No se encontraron productos con los criterios ingresados.")
        except Exception as e:
            self.mostrar_mensaje(QMessageBox.Critical, "Error de Búsqueda", f"Ocurrió un error al realizar la búsqueda: {str(e)}")

    def eliminar_producto(self):
        # Obtener los datos de los campos de búsqueda
        id_producto = self.txtCod.text()
        nombre = self.txtNombre.text()
        descripcion = self.txtDescripcion.text()

        if not id_producto and not nombre and not descripcion:
            self.mostrar_mensaje(QMessageBox.Warning, "Advertencia", "Debe ingresar al menos un dato para realizar la eliminación.")
            return  # No continuar con la eliminación

        try:
            # Eliminar producto(s) solo si se ha ingresado algún dato
            self.mantenimiento.eliminar_producto(id_producto, nombre, descripcion)

            # Mostrar mensaje de éxito
            self.mostrar_mensaje(QMessageBox.Information, "Producto Eliminado", "El producto(s) ha(n) sido eliminado(s) correctamente.")

            # Actualizar la lista de productos después de eliminar
            self.actualizar_lista_productos()
        except Exception as e:
            self.mostrar_mensaje(QMessageBox.Critical, "Error de Eliminación", f"Ocurrió un error al eliminar el producto: {str(e)}")

    def actualizar_lista_productos(self):
        try:
            # Obtener todos los productos
            productos = self.mantenimiento.obtener_todos_los_productos()

            # Limpiar la tabla
            self.tblListaProductos.setRowCount(0)

            # Agregar los productos a la tabla
            if productos:
                for producto in productos:
                    row_position = self.tblListaProductos.rowCount()
                    self.tblListaProductos.insertRow(row_position)
                    for col, value in enumerate(producto):
                        self.tblListaProductos.setItem(row_position, col, QtWidgets.QTableWidgetItem(str(value)))
            else:
                self.mostrar_mensaje(QMessageBox.Information, "Lista Vacía", "No se encontraron productos en la base de datos.")
        except Exception as e:
            self.mostrar_mensaje(QMessageBox.Critical, "Error de Actualización", f"Ocurrió un error al actualizar la lista de productos: {str(e)}")

    def modificar_producto(self):
        # Obtener los datos del producto
        id_producto = self.txtCod.text()
        nombre = self.txtNombre.text()
        descripcion = self.txtDescripcion.text()
        precio = self.txtPrecio.text()
        stock = self.txtStock.text()

        # Validar campos
        if not id_producto or not nombre or not descripcion or not precio or not stock:
            self.mostrar_mensaje(QMessageBox.Warning, "Campos Vacíos", "Debe completar todos los campos para modificar el producto.")
            return

        try:
            precio = float(precio)
            stock = int(stock)
        except ValueError:
            self.mostrar_mensaje(QMessageBox.Warning, "Valores Incorrectos", "Precio debe ser un número y stock debe ser un número entero.")
            return

        try:
            self.mantenimiento.modificar_producto(id_producto, nombre, descripcion, precio, stock)
            self.mostrar_mensaje(QMessageBox.Information, "Producto Modificado", "El producto ha sido modificado correctamente.")
            self.actualizar_lista_productos()
        except Exception as e:
            self.mostrar_mensaje(QMessageBox.Critical, "Error de Modificación", f"Ocurrió un error al modificar el producto: {str(e)}")
    
    def agregar_producto(self):
        # Obtener los datos de los campos de modificación
        id_producto = self.txtCod.text()
        nombre = self.txtNombre.text()
        descripcion = self.txtDescripcion.text()
        precio = self.txtPrecio.text()
        stock = self.txtStock.text()

        if not id_producto or not nombre or not descripcion or not precio or not stock:
            self.mostrar_mensaje(QMessageBox.Warning, "Campos Incompletos", "Debe completar todos los campos para agregar el producto.")
            return

        try:
            # Agregar el producto
            self.mantenimiento.agregar_producto(id_producto, nombre, descripcion, precio, stock)

            # Mostrar mensaje de éxito
            self.mostrar_mensaje(QMessageBox.Information, "Producto Agregado", "El producto ha sido agregado correctamente.")

            # Actualizar la lista de productos
            self.actualizar_lista_productos()
        except Exception as e:
            self.mostrar_mensaje(QMessageBox.Critical, "Error de Adición", f"Ocurrió un error al agregar el producto: {str(e)}")

    def guardar_producto(self):
        # Obtener los datos de los campos de modificación
        id_producto = self.txtCod.text()
        nombre = self.txtNombre.text()
        descripcion = self.txtDescripcion.text()
        precio = self.txtPrecio.text()
        stock = self.txtStock.text()

        if not id_producto or not nombre or not descripcion or not precio or not stock:
            self.mostrar_mensaje(QMessageBox.Warning, "Campos Incompletos", "Debe completar todos los campos para guardar el producto.")
            return

        try:
            # Guardar el producto
            self.mantenimiento.guardar_producto(id_producto, nombre, descripcion, precio, stock)

            # Mostrar mensaje de éxito
            self.mostrar_mensaje(QMessageBox.Information, "Producto Guardado", "El producto ha sido guardado correctamente.")

            # Actualizar la lista de productos
            self.actualizar_lista_productos()
        except Exception as e:
            self.mostrar_mensaje(QMessageBox.Critical, "Error de Guardado", f"Ocurrió un error al guardar el producto: {str(e)}")

    def limpiar_campos(self):
        # Limpiar todos los campos de entrada
        self.txtCod.clear()
        self.txtNombre.clear()
        self.txtDescripcion.clear()
        self.txtPrecio.clear()
        self.txtStock.clear()

             

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    ventana = Buscar_Pro()
    ventana.show()
    sys.exit(app.exec_())
