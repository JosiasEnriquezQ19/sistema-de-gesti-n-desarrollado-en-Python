from PyQt5 import uic, QtWidgets
from PyQt5.QtWidgets import QTableWidgetItem, QMessageBox
from PyQt5.QtCore import QDate
import pymssql
import sys

class EmpleadoDao:
    def __init__(self):
        self.conn = pymssql.connect(
            server="localhost",
            user="sa",
            password="12345678",
            database="SISTEMA"
        )
        self.cursor = self.conn.cursor()

    def getAll(self):
        try:
            self.cursor.execute("SELECT * FROM EMPLEADO")
            return self.cursor.fetchall()
        except Exception as e:
            QMessageBox.critical(None, "Error", f"Error al obtener empleados: {str(e)}")
            return []

    def getById(self, cod_emple):
        try:
            self.cursor.execute("SELECT * FROM EMPLEADO WHERE COD_EMPLE = %s", (cod_emple,))
            return self.cursor.fetchone()
        except Exception as e:
            QMessageBox.critical(None, "Error", f"Error al obtener empleado: {str(e)}")
            return None

    def insert(self, empleado):
        try:
            sql = """INSERT INTO EMPLEADO 
                    (COD_EMPLE, NOMBRES, APELLIDOS, EDAD, DNI_EMPL, AREA,
                    FECHA_CONT, SUELDO, TELEFDOMICILIO, ESTADO_CIVIL)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""
            self.cursor.execute(sql, empleado)
            self.conn.commit()
        except Exception as e:
            QMessageBox.critical(None, "Error", f"Error al guardar: {str(e)}")

    def update(self, empleado):
        try:
            sql = """UPDATE EMPLEADO SET 
                    NOMBRES = %s, APELLIDOS = %s, EDAD = %s, DNI_EMPL = %s,
                    AREA = %s, FECHA_CONT = %s, SUELDO = %s, TELEFDOMICILIO = %s,
                    ESTADO_CIVIL = %s
                    WHERE COD_EMPLE = %s"""
            self.cursor.execute(sql, empleado)
            self.conn.commit()
        except Exception as e:
            QMessageBox.critical(None, "Error", f"Error al modificar: {str(e)}")

    def delete(self, cod_emple):
        try:
            self.cursor.execute("DELETE FROM EMPLEADO WHERE COD_EMPLE = %s", (cod_emple,))
            self.conn.commit()
        except Exception as e:
            QMessageBox.critical(None, "Error", f"Error al eliminar: {str(e)}")


class EmpleadoWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi('UI/Empleado.ui', self)
        self.dao = EmpleadoDao()

        # Conexión de los botones a las funciones
        self.btnGrabar.clicked.connect(self.guardar_empleado)
        self.btnModificar.clicked.connect(self.modificar_empleado)
        self.btnEliminar.clicked.connect(self.eliminar_empleado)
        self.btnBuscar.clicked.connect(self.buscar_empleado)
        self.btnLimpiar.clicked.connect(self.limpiar_campos)
        self.btnActualizar.clicked.connect(self.actualizar_tabla)  # Botón para actualizar la lista

        self.cargar_empleados()

    def guardar_empleado(self):
        if not self.validar_campos():
            return

        datos = [
            self.txtCodigo.text().strip(),
            self.txtNombres.text().strip(),
            self.txtApellidos.text().strip(),
            int(self.txtEdad.text().strip()),  # Convertir a entero
            self.txtDni.text().strip(),
            self.txtArea.text().strip(),
            self.dteFechaContratacion.date().toString("yyyy-MM-dd"),
            float(self.txtSueldoTotal.text().strip()),  # Convertir a flotante
            self.txtTelefono.text().strip(),
            self.txtEstadoCivil.text().strip(),
        ]
        
        try:
            self.dao.insert(datos)
            QMessageBox.information(self, "Éxito", "Empleado guardado correctamente")
            self.cargar_empleados()
            self.limpiar_campos()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al guardar el empleado: {str(e)}")

    def modificar_empleado(self):
        if not self.txtCodigo.text().strip():
            QMessageBox.warning(self, "Advertencia", "Primero busque al empleado que desea modificar")
            return

        if not self.validar_campos():
            return

        datos = [
            self.txtNombres.text().strip(),
            self.txtApellidos.text().strip(),
            int(self.txtEdad.text().strip()),  # Convertir a entero
            self.txtDni.text().strip(),
            self.txtArea.text().strip(),
            self.dteFechaContratacion.date().toString("yyyy-MM-dd"),
            float(self.txtSueldoTotal.text().strip()),  # Convertir a flotante
            self.txtTelefono.text().strip(),
            self.txtEstadoCivil.text().strip(),
            self.txtCodigo.text().strip(),  # Código del empleado (para el WHERE)
        ]

        try:
            self.dao.update(datos)
            QMessageBox.information(self, "Éxito", "Empleado modificado correctamente")
            self.cargar_empleados()
            self.limpiar_campos()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al modificar el empleado: {str(e)}")

    def eliminar_empleado(self):
        if not self.tbwListaEmpleados.currentRow() >= 0:
            QMessageBox.warning(self, "Advertencia", "Seleccione un empleado de la lista")
            return

        row = self.tbwListaEmpleados.currentRow()
        codigo = self.tbwListaEmpleados.item(row, 0).text()

        respuesta = QMessageBox.question(self, "Confirmación", f"¿Está seguro de eliminar al empleado con código {codigo}?", 
                                         QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if respuesta == QMessageBox.No:
            return

        try:
            self.dao.delete(codigo)
            QMessageBox.information(self, "Éxito", "Empleado eliminado correctamente")
            self.cargar_empleados()
            self.limpiar_campos()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Hubo un problema al eliminar el empleado: {str(e)}")

    def buscar_empleado(self):
        codigo = self.txtBuscar.text().strip()
        empleado = self.dao.getById(codigo)
        
        if empleado:
            self.txtCodigo.setText(str(empleado[0]))
            self.txtNombres.setText(str(empleado[1]))
            self.txtApellidos.setText(str(empleado[2]))
            self.txtEdad.setText(str(empleado[3]))
            self.txtDni.setText(str(empleado[4]))
            self.txtArea.setText(str(empleado[5]))
            self.dteFechaContratacion.setDate(QDate.fromString(str(empleado[6]), "yyyy-MM-dd"))
            self.txtSueldoTotal.setText(str(empleado[7]))
            self.txtTelefono.setText(str(empleado[8]))
            self.txtEstadoCivil.setText(str(empleado[9]))
            QMessageBox.information(self, "Éxito", "Empleado encontrado. Puede modificar los datos.")
        else:
            QMessageBox.warning(self, "No encontrado", "Empleado no encontrado. Verifique el código.")

    def limpiar_campos(self):
        self.txtCodigo.clear()
        self.txtNombres.clear()
        self.txtApellidos.clear()
        self.txtEdad.clear()
        self.txtDni.clear()
        self.txtEstadoCivil.clear()
        self.txtTelefono.clear()
        self.txtArea.clear()
        self.txtSueldoTotal.clear()
        self.dteFechaContratacion.setDate(QDate.currentDate())

    def validar_campos(self):
        if not all([
            self.txtCodigo.text().strip(),
            self.txtNombres.text().strip(),
            self.txtApellidos.text().strip(),
            self.txtEdad.text().strip().isdigit(),
            self.txtDni.text().strip(),
            self.txtArea.text().strip(),
        ]):
            QMessageBox.warning(self, "Advertencia", "Todos los campos son obligatorios.")
            return False

        edad = int(self.txtEdad.text().strip())
        if edad < 18 or edad > 100:
            QMessageBox.warning(self, "Advertencia", "La edad debe estar entre 18 y 100 años.")
            return False

        try:
            float(self.txtSueldoTotal.text().strip())
        except ValueError:
            QMessageBox.warning(self, "Advertencia", "El sueldo debe ser un número válido.")
            return False

        return True

    def cargar_empleados(self):
        self.tbwListaEmpleados.setRowCount(0)
        empleados = self.dao.getAll()
        for row, empleado in enumerate(empleados):
            self.tbwListaEmpleados.insertRow(row)
            for col, valor in enumerate(empleado):
                self.tbwListaEmpleados.setItem(row, col, QTableWidgetItem(str(valor)))

    def actualizar_tabla(self):
        self.cargar_empleados()
        QMessageBox.information(self, "Éxito", "Tabla actualizada con los datos más recientes.")




if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    window = EmpleadoWindow()
    window.show()
    sys.exit(app.exec_())

