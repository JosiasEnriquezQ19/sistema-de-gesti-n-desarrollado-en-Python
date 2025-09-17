import sys
from PyQt5 import QtCore, QtGui, QtWidgets, uic
import os

os.environ["QT_LOGGING_RULES"] = "qt.gui.icc.warning=false"

class Cliente(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi()
        self.setWindowState(QtCore.Qt.WindowNoState)
        self.show()
        
        # Conectar botones con métodos
        self.btnCerrar.clicked.connect(self.restaurar)
        self.btnProducto.clicked.connect(self.abrir_producto)
        self.btnAyuda.clicked.connect(self.abrir_Ayuda)
        self.btnRegistrar.clicked.connect(self.abrir_cliente)

    def setupUi(self):
        """Método para configurar la interfaz"""
        uic.loadUi('UI/Sistema_cliente.ui', self)
        self.setWindowTitle("Sistema de Almacén")

        # **MENÚ BAR SEPARADO POR BOTÓN**
        menubar = self.menuBar()

        # **Estilo elegante para el Menú Bar y los botones**
        self.setStyleSheet("""
            QMenuBar {
                background-color: #F5F5F5;  /* Fondo claro */
                color: #333333;  /* Texto oscuro */
                font-size: 14px;
                border: none;  /* Sin bordes */
            }

            QMenuBar::item {
                background-color: transparent;  /* Fondo transparente */
                color: #333333;  /* Color del texto */
                padding: 10px 20px;  /* Espaciado de los elementos */
                border-radius: 5px;
            }

            QMenuBar::item:selected {
                background-color: #D5DBDB;  /* Fondo gris claro al seleccionar */
                color: #1A5276;  /* Azul suave al seleccionar */
            }

            QMenuBar::item:pressed {
                background-color: #BDC3C7;  /* Fondo gris oscuro al presionar */
                color: #1A5276;  /* Azul suave al presionar */
            }

            QMenu {
                background-color: #F5F5F5;  /* Fondo claro */
                color: #333333;  /* Texto oscuro */
                border: 1px solid #E0E0E0;  /* Borde sutil */
                font-size: 14px;
            }

            QMenu::item {
                background-color: transparent;  /* Fondo transparente */
                padding: 10px 20px;  /* Espaciado de los elementos */
                border-radius: 5px;
            }

            QMenu::item:selected {
                background-color: #E0E0E0;  /* Fondo gris al hacer hover */
                color: #1A5276;  /* Azul al hacer hover */
            }

            QMenu::item:pressed {
                background-color: #BDC3C7;  /* Fondo gris oscuro */
                color: #1A5276;  /* Azul suave al presionar */
            }

            QPushButton {
                border-radius: 15px;
            }
        """)

        # **Menú Cliente**
        menu_cliente = menubar.addMenu('Cliente')
        accion_cliente = QtWidgets.QAction('Abrir Cliente', self)
        accion_cliente.triggered.connect(self.abrir_cliente)
        menu_cliente.addAction(accion_cliente)

        # **Menú Producto**
        menu_producto = menubar.addMenu('Producto')
        accion_producto = QtWidgets.QAction('Abrir Producto', self)
        accion_producto.triggered.connect(self.abrir_producto)
        menu_producto.addAction(accion_producto)

        # **Menú Ayuda**
        menu_ayuda = menubar.addMenu('Ayuda')
        accion_ayuda = QtWidgets.QAction('Abrir Ayuda', self)
        accion_ayuda.triggered.connect(self.abrir_Ayuda)
        menu_ayuda.addAction(accion_ayuda)

        menu_salir = menubar.addMenu('Salir')
        accion_salir = QtWidgets.QAction('Salir del Sistema', self)
        accion_salir.triggered.connect(self.restaurar)
        menu_salir.addAction(accion_salir)

    def restaurar(self):
        from Vista.InicioSesion import INICIO
        self.close()
        self.ui = INICIO()
        self.ui.show()

    def maximizar(self):
        self.setWindowState(QtCore.Qt.WindowMaximized)
        self.showMaximized()

    def abrir_cliente(self):
        from Vista.VistaCliente import Cliente_USER
        self.window = QtWidgets.QMainWindow()
        self.ui = Cliente_USER()
        self.ui.setupUi()
        self.ui.show()

    def abrir_producto(self):
        from Vista.VistaProducto import VistaProducto
        self.window = VistaProducto()
        self.window.show()

    def abrir_Ayuda(self):
        from Vista.VistaReacciones import Reacciones
        self.window = Reacciones()
        self.window.show()
    
    def salir(self):
        from Vista.InicioSesion import INICIO
        self.close()
        self.ui = INICIO()
        self.ui.show()

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = Cliente()
    sys.exit(app.exec_())
