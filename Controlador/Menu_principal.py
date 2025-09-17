import sys
import os
from PyQt5 import QtCore, QtGui, QtWidgets, uic

# Configuración de entorno para evitar warnings
os.environ["QT_LOGGING_RULES"] = "qt.gui.icc.warning=false"

class Sistema(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi()
        self.setWindowState(QtCore.Qt.WindowNoState)
        self.show()
        
        # Conectar botones con métodos
        self.btnSalir.clicked.connect(self.restaurar)
        self.btnCliente.clicked.connect(self.abrir_cliente)
        self.btnProducto.clicked.connect(self.abrir_producto)
        self.btnMantenimiento.clicked.connect(self.abrir_mantenimiento)
        self.btncomprobante.clicked.connect(self.abrir_comprobante)

    def setupUi(self):
        uic.loadUi('UI/Sistema_almacen.ui', self)
        self.setWindowTitle("Sistema de Almacén")
        self.setup_menu_bar()

    def setup_menu_bar(self):
        """Configura la barra de menú con estilos y acciones"""
        menubar = self.menuBar()
        
        # Estilo elegante para el Menú Bar y los botones
        self.setStyleSheet("""
            QMenuBar {
                background-color: #F5F5F5;
                color: #333333;
                font-size: 14px;
                border: none;
            }
            QMenuBar::item {
                background-color: transparent;
                color: #333333;
                padding: 10px 20px;
                border-radius: 5px;
            }
            QMenuBar::item:selected {
                background-color: #D5DBDB;
                color: #1A5276;
            }
            QMenuBar::item:pressed {
                background-color: #BDC3C7;
                color: #1A5276;
            }
            QPushButton {
                background-color: #000000;
                color: #000000;
                font-size: 16px;
                border-radius: 15px;
                padding: 15px 25px;
            }
            QPushButton:hover {
                background-color: #333333;
            }
            QPushButton:pressed {
                background-color: #1A5276;
            }
        """)

        # Menú Cliente
        menu_cliente = menubar.addMenu('Cliente')
        accion_cliente = QtWidgets.QAction('Abrir Cliente', self)
        accion_cliente.triggered.connect(self.abrir_cliente)
        menu_cliente.addAction(accion_cliente)

        # Menú Producto
        menu_producto = menubar.addMenu('Producto')
        accion_producto = QtWidgets.QAction('Abrir Producto', self)
        accion_producto.triggered.connect(self.abrir_producto)
        menu_producto.addAction(accion_producto)

        # Menú Mantenimiento
        menu_mantenimiento = menubar.addMenu('Mantenimiento')
        accion_mantenimiento = QtWidgets.QAction('Abrir Mantenimiento', self)
        accion_mantenimiento.triggered.connect(self.abrir_mantenimiento)
        menu_mantenimiento.addAction(accion_mantenimiento)

        # Menú Comprobante
        menu_comprobante = menubar.addMenu('Comprobante')
        accion_comprobante = QtWidgets.QAction('Abrir Comprobante', self)
        accion_comprobante.triggered.connect(self.abrir_comprobante)
        menu_comprobante.addAction(accion_comprobante)

        # Menú Salir
        menu_salir = menubar.addMenu('Salir')
        accion_salir = QtWidgets.QAction('Salir del Sistema', self)
        accion_salir.triggered.connect(self.restaurar)
        menu_salir.addAction(accion_salir)

    def restaurar(self):
        """Cierra la ventana actual y abre la de inicio de sesión"""
        from Vista.InicioSesion import INICIO
        self.close()
        self.ui = INICIO()
        self.ui.show()

    def abrir_cliente(self):
        """Abre la ventana de cliente"""
        from Vista.VistaCliente import Cliente_USER
        self.ui = Cliente_USER()
        self.ui.setupUi()
        self.ui.show()

    def abrir_producto(self):
        """Abre la ventana de producto"""
        from Vista.VistaProducto import VistaProducto
        self.window = VistaProducto()
        self.window.show()

    def abrir_mantenimiento(self):
        """Abre la ventana de mantenimiento"""
        from Controlador.Menu_Mantenimiento import SistemaMan
        self.window = SistemaMan()
        self.window.show()

    def abrir_comprobante(self):
        """Abre la ventana de comprobante"""
        from Controlador.Comprobante import VentanaComprobante
        self.window = VentanaComprobante()
        self.window.show()

    def closeEvent(self, event):
        """Maneja el cierre de la ventana"""
        event.accept()
        sys.exit()

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = Sistema()
    window.show()  
    sys.exit(app.exec_())