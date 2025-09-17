import sys , os 
from PyQt5 import QtWidgets, uic
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from Controlador.C_cliente import Cliente_USER  # Importamos la clase Cliente_USER del archivo Controlador.Cliente

class VistaCliente(QtWidgets.QMainWindow):
    def __init__(self):
        """Inicializa la interfaz gráfica y la clase Cliente_USER."""
        super(VistaCliente, self).__init__()
        self.ui = Cliente_USER()  # Creamos la instancia de Cliente_USER

        # Cargar el archivo .ui de la interfaz
        try:
            uic.loadUi('UI/Cliente.ui', self)  # Cargar la interfaz desde el archivo .ui
        except Exception as e:
            print("Error al cargar la interfaz:", e)
            raise

        
    
# Iniciar la aplicación PyQt
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = VistaCliente()
    sys.exit(app.exec_())
