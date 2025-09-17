import sys
from PyQt5 import QtCore, QtGui, QtWidgets, uic
from PyQt5.QtWidgets import QMessageBox
import pymssql


class Mantenimiento:
    def __init__(self):
        self.conn = pymssql.connect(
            server="localhost",
            user="sa",
            password="12345678",
            database="SISTEMA"
        )
        self.cursor = self.conn.cursor()

    def buscar_cliente(self, dni=None, nombre=None, apellido=None):
        query = "SELECT * FROM CLIENTE WHERE 1=1"
        
        if dni:
            query += f" AND Dni = '{dni}'"
        if nombre:
            query += f" AND Nombre LIKE '%{nombre}%'"
        if apellido:
            query += f" AND Apellido LIKE '%{apellido}%'"
        
        self.cursor.execute(query)
        return self.cursor.fetchall()

    def eliminar_cliente(self, dni=None, nombre=None, apellido=None):
        query = "DELETE FROM CLIENTE WHERE 1=1"
        
        if dni:
            query += f" AND Dni = '{dni}'"
        if nombre:
            query += f" AND Nombre LIKE '{nombre}'"
        if apellido:
            query += f" AND Apellido LIKE '{apellido}'"
        
        self.cursor.execute(query)
        self.conn.commit()

    def obtener_todos_los_clientes(self):
        query = "SELECT * FROM CLIENTE"
        self.cursor.execute(query)
        return self.cursor.fetchall()

    def modificar_cliente(self, dni, nombre, apellido, edad, direccion, correo, telefono):
        query = """
            UPDATE CLIENTE 
            SET Nombre = %s, Apellido = %s, Direccion = %s, Correo_Electronico = %s, Telefono = %s , Edad = %s
            WHERE Dni = %s
        """
        try:
            self.cursor.execute(query, (nombre, apellido, direccion, correo, telefono, edad, dni))
            self.conn.commit()  # Commit después de la ejecución de la consulta
            if self.cursor.rowcount > 0:  # Comprobamos si la fila fue afectada
                return True
            else:
                return False
        except Exception as e:
            print(f"Error al modificar el cliente: {e}")
            return False



from PyQt5 import QtWidgets, uic, QtGui, QtCore

class Buscar_C(QtWidgets.QMainWindow):
    def __init__(self):
        super(Buscar_C, self).__init__()
        uic.loadUi("UI/Mantenimiento.ui", self)
        
        # Aplicar estilo para redondear las esquinas de los botones
        self.setStyleSheet("""
            QPushButton {
                border-radius: 15px;
            }
        """)

        # Conexión con los campos del formulario
        self.tblListaClientes = self.findChild(QtWidgets.QTableWidget, 'tblListaClientes')
        self.txtDni = self.findChild(QtWidgets.QLineEdit, 'txtDni')
        self.txtNombre = self.findChild(QtWidgets.QLineEdit, 'txtNombre')
        self.txtApellidos = self.findChild(QtWidgets.QLineEdit, 'txtApellidos')
        self.txtDireccion = self.findChild(QtWidgets.QLineEdit, 'txtDireccion')
        self.txtCorreo = self.findChild(QtWidgets.QLineEdit, 'txtCorreo')
        self.txtTelefono = self.findChild(QtWidgets.QLineEdit, 'txtTelefono')
        self.txtEdad = self.findChild(QtWidgets.QLineEdit, 'txtEdad')

        if not self.tblListaClientes:
            QtWidgets.QMessageBox.critical(self, "Error Crítico", "Error: tblListaClientes no se encuentra en el archivo UI.")
            return
        
        self.mantenimiento = Mantenimiento()

        # Conectar botones
        self.btnBuscar.clicked.connect(self.buscar_cliente)
        self.btnLimpiar.clicked.connect(self.limpiar_campos)
        self.btnActualizarLista.clicked.connect(self.actualizar_lista_clientes)
        self.btnEliminar.clicked.connect(self.eliminar_cliente)
        self.btnModificar.clicked.connect(self.modificar_cliente)

    def buscar_cliente(self):
        try:
            dni = self.txtDni.text()
            nombre = self.txtNombre.text()
            apellido = self.txtApellidos.text()

            if not dni and not (nombre and apellido):
                QtWidgets.QMessageBox.warning(self, "Error", "Debe ingresar al menos el DNI o el Nombre y Apellido para buscar.")
                return

            if dni:
                resultados = self.mantenimiento.buscar_cliente(dni=dni)
            else:
                resultados = self.mantenimiento.buscar_cliente(nombre=nombre, apellido=apellido)

            if resultados:
                cliente = resultados[0]  
                self.txtDni.setText(str(cliente[1]))  
                self.txtNombre.setText(str(cliente[2]))  
                self.txtApellidos.setText(str(cliente[3])) 
                self.txtDireccion.setText(str(cliente[5])) 
                self.txtCorreo.setText(str(cliente[6])) 
                self.txtTelefono.setText(str(cliente[7]))  
                self.txtEdad.setText(str(cliente[4]))
                self.mostrar_resultados(resultados)
            else:
                self.mensajeNoEncontrado()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Error Crítico", f"Ocurrió un error inesperado: {e}")

    def mostrar_resultados(self, resultados):
        try:
            self.tblListaClientes.setRowCount(0)
            for i, row in enumerate(resultados):
                self.tblListaClientes.insertRow(i)
                for j, value in enumerate(row):
                    self.tblListaClientes.setItem(i, j, QtWidgets.QTableWidgetItem(str(value)))
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Error Crítico", f"Error al mostrar los resultados: {e}")

    def mensajeNoEncontrado(self):
        QtWidgets.QMessageBox.warning(self, "Sin Resultados", "No se encontraron resultados.")

    def limpiar_campos(self):
        try:
            self.txtDni.clear()
            self.txtNombre.clear()
            self.txtApellidos.clear()
            self.txtDireccion.clear()
            self.txtCorreo.clear()
            self.txtTelefono.clear()
            self.txtEdad.clear()
            self.tblListaClientes.setRowCount(0)
        except Exception as e:
            QtWidgets.QMessageBox.warning(self, "Error", f"No se pudieron limpiar los campos: {e}")

    def actualizar_lista_clientes(self):
        try:
            clientes = self.mantenimiento.obtener_todos_los_clientes()
            if clientes:
                self.mostrar_resultados(clientes)
            else:
                QtWidgets.QMessageBox.warning(self, "Sin Datos", "No se encontraron clientes en la base de datos.")
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Error Crítico", f"Error al actualizar la lista de clientes: {e}")

    def eliminar_cliente(self):
        try:
            dni = self.txtDni.text()
            nombre = self.txtNombre.text()
            apellido = self.txtApellidos.text()

            if not dni and not nombre and not apellido:
                QtWidgets.QMessageBox.warning(self, "Error", "Por favor, ingrese al menos un dato para eliminar un cliente.")
                return

            respuesta = QtWidgets.QMessageBox.question(self, "Eliminar Cliente", "¿Estás seguro de eliminar este cliente?", 
                                         QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No, QtWidgets.QMessageBox.No)

            if respuesta == QtWidgets.QMessageBox.Yes:
                self.mantenimiento.eliminar_cliente(dni, nombre, apellido)
                QtWidgets.QMessageBox.information(self, "Eliminación", "Cliente eliminado correctamente.")
                self.actualizar_lista_clientes()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Error Crítico", f"No se pudo eliminar el cliente: {e}")

    def modificar_cliente(self):
        try:
            dni = self.txtDni.text()
            if not dni:
                QtWidgets.QMessageBox.warning(self, "Error", "El campo DNI es obligatorio para modificar un cliente.")
                return

            campos = [self.txtDni.text(), self.txtNombre.text(), self.txtApellidos.text(), self.txtDireccion.text(), self.txtCorreo.text(), self.txtTelefono.text(), self.txtEdad.text()]
            if not all(campos):
                QtWidgets.QMessageBox.warning(self, "Error", "Todos los campos son obligatorios para modificar un cliente.")
                return

            try:
                edad = int(self.txtEdad.text())
            except ValueError:
                QtWidgets.QMessageBox.warning(self, "Error", "El campo 'Edad' debe ser un número.")
                return

            respuesta = QtWidgets.QMessageBox.question(self, "Modificar Cliente", 
                                                "¿Estás seguro de que deseas modificar este cliente?", 
                                                QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No, QtWidgets.QMessageBox.No)

            if respuesta == QtWidgets.QMessageBox.Yes:
                exito = self.mantenimiento.modificar_cliente(*campos)
                if exito:
                    QtWidgets.QMessageBox.information(self, "Éxito", "Cliente modificado correctamente.")
                    self.actualizar_lista_clientes()
                else:
                    QtWidgets.QMessageBox.warning(self, "Error", "No se encontró el cliente con ese DNI o no hubo cambios.")
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Error Crítico", f"No se pudo modificar el cliente: {e}")



if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    window = Buscar_C()
    window.show()
    sys.exit(app.exec_())
