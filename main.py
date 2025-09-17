import sys
from PyQt5 import QtWidgets
from Vista.InicioSesion import INICIO

if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    window = INICIO()
    app.exec()

