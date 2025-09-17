import sys
from PyQt5 import QtWidgets, uic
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

    def registrar_cliente(self, dni, nombre, apellido, edad, direccion, correo, sexo, telefono):
        try:
            query = """
            INSERT INTO Cliente (Dni, Nombre, Apellido, Edad, Direccion, Correo_Electronico, Sexo, Telefono)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            self.cursor.execute(query, (dni, nombre, apellido, edad, direccion, correo, sexo, telefono))
            self.conn.commit()

            # Obtener el ID del cliente recién insertado
            self.cursor.execute("SELECT SCOPE_IDENTITY()")  # Esto obtiene el último ID insertado
            id_cliente = self.cursor.fetchone()[0]
            return id_cliente  # Devolver el ID del cliente
        except pymssql.Error as e:
            print("Error al registrar cliente:", e)
            raise


class Cliente_USER(QtWidgets.QMainWindow):
    def __init__(self):
        super(Cliente_USER, self).__init__()
        self.setupUi()

    def setupUi(self):
        try:
            uic.loadUi('UI/Cliente.ui', self) 
        except Exception as e:
            print("Error al cargar la interfaz:", e)
            raise

        
        self.btnSalir.clicked.connect(self.restaurar)
        self.btnEnviar.clicked.connect(self.enviar_datos)
        self.btnLimpiar.clicked.connect(self.limpiar_campos)
        
        self.show()
            
    def enviar_datos(self):
        try:
            # Obtener los valores
            dni = self.txtDni.text().strip()
            nombre = self.txtNombre.text().strip()
            apellidos = self.txtApellidos.text().strip()
            direccion = self.txtDireccion.text().strip()
            edad = self.txtEdad.value()  # Asumiendo que es QSpinBox
            correo = self.txtCorreo.text().strip()
            telefono = self.txtTelefono.text().strip()
            sexo = "Masculino" if self.rbMasculino.isChecked() else "Femenino"

            # Validaciones
            if not dni or not nombre or not apellidos or not direccion or not telefono:
                QtWidgets.QMessageBox.warning(self, "Error", "Por favor, complete todos los campos requeridos (*).")
                return

            if not dni.isdigit() or len(dni) != 8:
                QtWidgets.QMessageBox.warning(self, "Error", "El DNI debe tener exactamente 8 dígitos.")
                return

            if edad < 1 or edad > 120:
                QtWidgets.QMessageBox.warning(self, "Error", "La edad debe estar entre 1 y 120 años.")
                return

            # Registrar cliente
            mantenimiento = Mantenimiento()
            id_cliente = mantenimiento.registrar_cliente(dni, nombre, apellidos, edad, direccion, correo, sexo, telefono)
            
            # Mostrar resultado
            QtWidgets.QMessageBox.information(self, "Éxito", "Cliente registrado correctamente.")
            self.txtS.setText(f"""
            DATOS DEL CLIENTE REGISTRADO:
            ID: {id_cliente}
            DNI: {dni}
            Nombre: {nombre} {apellidos}
            Edad: {edad}
            Dirección: {direccion}
            Teléfono: {telefono}
            Correo: {correo if correo else 'No especificado'}
            Sexo: {sexo}
            """)

        except pymssql.Error as e:
            QtWidgets.QMessageBox.critical(self, "Error en BD", f"Error al registrar en la base de datos:\n{str(e)}")
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Error", f"Ocurrió un error inesperado:\n{str(e)}")

    # Limpiar los campos después de enviar los datos
        self.limpiar_campos()


    def limpiar_campos(self):
        """Método para limpiar los campos del formulario"""
        self.txtNombre.clear()
        self.txtApellidos.clear()
        self.txtDireccion.clear()
        self.txtEdad.clear()
        self.txtCorreo.clear()
        self.txtTelefono.clear()
        self.txtDni.clear()
        self.rbMasculino.setChecked(False)
        self.rbFemenino.setChecked(False)
        
    def restaurar(self):
        self.close()
