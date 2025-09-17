import sys
from PyQt5.QtWidgets import QMessageBox
from PyQt5 import QtCore, QtGui, QtWidgets, uic
from PyQt5.QtCore import QPropertyAnimation, QEasingCurve
from Controlador.Menu_principal import Sistema
from Controlador.Menu_Cliente import Cliente

class INICIO(QtWidgets.QMainWindow):
    def __init__(self, parent=None):
        super(INICIO, self).__init__(parent)
        uic.loadUi("UI/InicioSesion.ui", self)
        self.show()
        
        # Configuración inicial
        self.btnA.clicked.connect(self.iniciar_sesion)
        self.btnC.clicked.connect(self.cancelar)
        self.btnS.clicked.connect(self.close)
        self.progressBar.setValue(0)
        
        # Configurar el sistema de mensajes (reemplazando txtS)
        self.setup_message_system()

    def setup_message_system(self):
        """Configura el sistema de mensajes visuales"""
        # Ocultar el QTextBrowser original
        self.txtS.setVisible(False)
        
        # Crear un QLabel para mensajes
        self.message_label = QtWidgets.QLabel(self)
        self.message_label.setGeometry(QtCore.QRect(30, 340, 391, 31))
        self.message_label.setAlignment(QtCore.Qt.AlignCenter)
        self.message_label.setStyleSheet("""
            QLabel {
                background-color: #f8f9fa;
                border-radius: 5px;
                padding: 5px;
                border: 1px solid #dee2e6;
                font-weight: bold;
            }
        """)
        self.message_label.setVisible(False)
        
        # Animación para mensajes
        self.message_animation = QPropertyAnimation(self.message_label, b"geometry")
        self.message_animation.setDuration(500)
        self.message_animation.setEasingCurve(QEasingCurve.OutQuad)

    def show_message(self, text, message_type="info"):
        """Muestra un mensaje visual con estilo"""
        # Configurar estilo según el tipo de mensaje
        if message_type == "error":
            style = """
                QLabel {
                    background-color: #f8d7da;
                    color: #721c24;
                    border: 1px solid #f5c6cb;
                    border-radius: 5px;
                    padding: 5px;
                }
            """
        elif message_type == "success":
            style = """
                QLabel {
                    background-color: #d4edda;
                    color: #155724;
                    border: 1px solid #c3e6cb;
                    border-radius: 5px;
                    padding: 5px;
                }
            """
        else:  # info
            style = """
                QLabel {
                    background-color: #e2e3e5;
                    color: #383d41;
                    border: 1px solid #d6d8db;
                    border-radius: 5px;
                    padding: 5px;
                }
            """
        
        self.message_label.setStyleSheet(style)
        self.message_label.setText(text)
        
        # Animación de entrada
        start_rect = QtCore.QRect(30, 310, 391, 0)
        end_rect = QtCore.QRect(30, 340, 391, 31)
        
        self.message_label.setGeometry(start_rect)
        self.message_label.setVisible(True)
        
        self.message_animation.setStartValue(start_rect)
        self.message_animation.setEndValue(end_rect)
        self.message_animation.start()
        
        # Ocultar después de 3 segundos (solo para mensajes no críticos)
        if message_type != "error":
            QtCore.QTimer.singleShot(3000, self.hide_message)

    def hide_message(self):
        """Oculta el mensaje con animación"""
        start_rect = QtCore.QRect(30, 340, 391, 31)
        end_rect = QtCore.QRect(30, 310, 391, 0)
        
        self.message_animation.setStartValue(start_rect)
        self.message_animation.setEndValue(end_rect)
        self.message_animation.finished.connect(lambda: self.message_label.setVisible(False))
        self.message_animation.start()

    def iniciar_sesion(self):
        contrasenas = {
            "Administrador": "admin",
            "Cliente": "cliente"
        }
        
        usuario_seleccionado = self.Cbox1.currentText()
        contrasena_ingresada = self.txt1.text()

        if not usuario_seleccionado or usuario_seleccionado == "[seleccione]":
            self.show_message("Por favor, seleccione un usuario", "error")
            return
        if not contrasena_ingresada:
            self.show_message("Por favor, ingrese una contraseña", "error")
            return
        
        if contrasena_ingresada == contrasenas.get(usuario_seleccionado):
            self.show_message("Inicio de sesión correcto, espere un momento...", "success")
            self.progressBar.setVisible(True)
            self.progressBar.setValue(0)
            QtCore.QTimer.singleShot(1000, self.cargar_progress)
        else:
            self.show_message("Credenciales incorrectas", "error")
            self.txt1.clear()
            self.txt1.setFocus()

    def cargar_progress(self):
        current_value = self.progressBar.value()
        if current_value < 100:
            self.progressBar.setValue(current_value + 20)
            QtCore.QTimer.singleShot(500, self.cargar_progress)
        else:
            self.abrir_menu()

    def abrir_menu(self):
        usuario_seleccionado = self.Cbox1.currentText()

        if usuario_seleccionado == "Administrador":
            self.window = Sistema()  
            self.window.setWindowTitle("Sistema de Almacén")
        elif usuario_seleccionado == "Cliente":
            self.window = Cliente()  
            self.window.setWindowTitle("Menú del Cliente")
        else:
            self.show_message("Selección de usuario no válida", "error")
            return

        self.close()

    def cancelar(self):
        self.txt1.clear()
        self.hide_message()
        self.txt1.setFocus()

    def mostrar_error(self, mensaje):
        """Método para mostrar mensajes de error críticos"""
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Critical)
        msg.setText(mensaje)
        msg.setWindowTitle("Error")
        msg.exec_()

        self.txt1.clear()