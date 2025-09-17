import sys
from PyQt5 import uic, QtWidgets
from PyQt5.QtWidgets import QMainWindow, QMessageBox
import pymssql
from datetime import datetime


class Mantenimiento:
    def __init__(self):
        # Conexión a la base de datos
        self.conn = pymssql.connect(
            server="localhost",
            user="sa",
            password="12345678",
            database="SISTEMA"
        )
        self.cursor = self.conn.cursor()

    def guardar_comentario(self, comentario, reaccion):
        """Método para insertar comentario y reacción en la base de datos"""
        try:
            fecha_reaccion = datetime.now()  # Fecha y hora actuales
            query = """
                INSERT INTO Reacciones_Cliente (reaccion, comentario, fecha_reaccion)
                VALUES (%s, %s, %s)
            """
            self.cursor.execute(query, (reaccion, comentario, fecha_reaccion))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error al guardar el comentario: {e}")
            return False


class Reacciones(QMainWindow):
    def __init__(self):
        super(Reacciones, self).__init__()
        uic.loadUi("UI/Reacciones.ui", self)
        
        # Crear instancia de la clase Mantenimiento para manejar la base de datos
        self.mantenimiento = Mantenimiento()

        # Inicializar variables
        self.reaccion_seleccionada = None  # Para almacenar la reacción seleccionada (Feliz o Mal)

        # Conectar botones a las funciones correspondientes
        self.btnFeliz.clicked.connect(self.procesar_reaccion_feliz)
        self.btnMal.clicked.connect(self.procesar_reaccion_mal)
        self.btnEnviar.clicked.connect(self.enviar_comentario)
        self.btnLimpiar.clicked.connect(self.limpiar)

    def procesar_reaccion_feliz(self):
        """Procesar reacción feliz y registrar que ha sido seleccionada"""
        self.reaccion_seleccionada = "Feliz"
        self.txtResultado.setPlainText("Reacción seleccionada: Feliz.")

    def procesar_reaccion_mal(self):
        """Procesar reacción mal y registrar que ha sido seleccionada"""
        self.reaccion_seleccionada = "Mal"
        self.txtResultado.setPlainText("Reacción seleccionada: Mal.")

    def enviar_comentario(self):
        """Guardar comentario y reacción en la base de datos solo si ambas han sido ingresadas"""
        comentario = self.txtComentario.text().strip()  # Obtener texto del QLineEdit

        if not comentario:
            QMessageBox.warning(self, "Error", "El comentario no puede estar vacío.")
            return

        if not self.reaccion_seleccionada:
            QMessageBox.warning(self, "Error", "Debe seleccionar una reacción antes de enviar.")
            return

        # Mostrar mensaje en txtResultado
        self.txtResultado.setPlainText("Reacción recibida, gracias por responder.")

        # Guardar en la base de datos
        if self.mantenimiento.guardar_comentario(comentario, self.reaccion_seleccionada):
            QMessageBox.information(self, "Éxito", "Comentario y reacción guardados correctamente.")
            self.limpiar()
        else:
            QMessageBox.warning(self, "Error", "Hubo un problema al guardar el comentario y la reacción.")

    def limpiar(self):
        """Limpiar los campos de texto y resetear la reacción seleccionada"""
        self.txtResultado.clear()
        self.txtComentario.clear()
        self.reaccion_seleccionada = None


if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    window = Reacciones()
    window.show()
    sys.exit(app.exec_())
