import sys
from PyQt5 import QtCore, QtWidgets, uic, QtGui
import os

os.environ["QT_LOGGING_RULES"] = "qt.gui.icc.warning=false"

class SistemaMan(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi()
        self.setWindowState(QtCore.Qt.WindowNoState)
        self.show()

    def setupUi(self):
        """Configura la interfaz"""
        uic.loadUi('UI/VentanaMan.ui', self)
        self.setWindowTitle("Sistema de Mantenimiento")
        
        # Crear la barra de menú
        self.crear_menu_bar()

        # Aplicar estilo para redondear las esquinas de los botones
        self.setStyleSheet("""
            QPushButton {
                border-radius: 15px;
            }
        """)

        # Botones de acción
        self.btnManAdmin.clicked.connect(self.abrir_empleado)
        self.btnManCliente.clicked.connect(self.abrir_cliente)
        self.btnManProducto.clicked.connect(self.abrir_producto)
        self.btnReporte.clicked.connect(self.abrirReporte)
        self.btnSalir.clicked.connect(self.restaurar)
        
    def crear_menu_bar(self):
        """Crea la barra de menú con las acciones correspondientes"""
        menu_bar = self.menuBar()
        menu_bar.setStyleSheet("""
            QMenuBar {
                background-color: #2C3E50;
                color: white;
                font: bold 12px 'Arial';
            }
            QMenuBar::item {
                background-color: transparent;
                padding: 5px 10px;
            }
            QMenuBar::item:selected {
                background-color: #2980B9;
            }
            QMenuBar::item:pressed {
                background-color: #1ABC9C;
            }
            QMenu {
                background-color: #34495E;
                color: white;
            }
            QMenu::item:selected {
                background-color: #2980B9;
            }
        """)

        # Crear menú "Mantenimiento"
        menu_mantenimiento = menu_bar.addMenu('Mantenimiento')
        
        accion_empleado = QtWidgets.QAction('Empleado', self)
        accion_empleado.triggered.connect(self.abrir_empleado)

        accion_cliente = QtWidgets.QAction('Cliente', self)
        accion_cliente.triggered.connect(self.abrir_cliente)

        accion_producto = QtWidgets.QAction('Producto', self)
        accion_producto.triggered.connect(self.abrir_producto)
        
        accion_reporte = QtWidgets.QAction('Reporte', self)
        accion_reporte.triggered.connect(self.abrirReporte)

        accion_salir = QtWidgets.QAction('Salir', self)
        accion_salir.triggered.connect(self.restaurar)

        menu_mantenimiento.addAction(accion_empleado)
        menu_mantenimiento.addAction(accion_cliente)
        menu_mantenimiento.addAction(accion_producto)
        menu_mantenimiento.addAction(accion_reporte)
        menu_mantenimiento.addSeparator()
        menu_mantenimiento.addAction(accion_salir)

        # Crear menú "Ayuda"
        menu_ayuda = menu_bar.addMenu('Ayuda')

        accion_acerca_de = QtWidgets.QAction('Acerca de', self)
        accion_acerca_de.triggered.connect(self.mostrar_acerca_de)
        
        menu_ayuda.addAction(accion_acerca_de)

    def abrir_empleado(self):
        """Abre la ventana de Empleado"""
        from Controlador.RegistrarAdministrador import EmpleadoWindow
        self.window_empleado = EmpleadoWindow()
        self.window_empleado.show()

    def abrir_cliente(self):
        """Abre la ventana de Cliente"""
        from Controlador.RegistrarCliente import Buscar_C
        self.window_cliente = Buscar_C()
        self.window_cliente.show()

    def abrir_producto(self):
        """Abre la ventana de Producto"""
        from Controlador.RegistrarProducto import Buscar_Pro
        self.window_producto = Buscar_Pro()
        self.window_producto.show()

    def restaurar(self):
        """Muestra la ventana de inicio"""

        self.close()
        
    def abrirReporte(self):
        from Controlador.ReporteVenta import SalesReportWindow
        from Controlador.Conexion import Conexion  # Importar la clase de conexión
        
        # Crear la conexión a la base de datos
        conexion = Conexion()
        
        # Pasar el db_manager al constructor
        self.close()
        self.window_reporte = SalesReportWindow(conexion)
        self.window_reporte.show()


    def salirMenu(self):
        from Vista.InicioSesion import INICIO
        self.close()
        self.ui = INICIO()
        self.ui.show()
            
        

    def mostrar_acerca_de(self):
        """Muestra la ventana de 'Acerca de'"""
        QtWidgets.QMessageBox.information(self, 'Acerca de', 'Sistema Fabritech\nVersión 2.0\nDesarrollado por Los Santamaria Wilder y Enriquez Josias ')

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = SistemaMan()
    sys.exit(app.exec_())
