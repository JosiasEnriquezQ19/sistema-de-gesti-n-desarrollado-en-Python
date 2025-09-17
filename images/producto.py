import sys
from PyQt5 import uic, QtWidgets
from PyQt5.QtWidgets import QMainWindow, QComboBox, QLineEdit, QSpinBox, QTextBrowser, QMessageBox


class Producto(QMainWindow):
    def __init__(self):
        super(Producto, self).__init__()
        uic.loadUi("pro/PRODUCTO.ui", self)

        self.cboCatalogo = self.findChild(QComboBox, 'cboCatalogo')
        self.cboNameP = self.findChild(QComboBox, 'cboNameP')
        self.cboPrecio = self.findChild(QLineEdit, 'cboPrecio')
        self.sbCantidad = self.findChild(QSpinBox, 'sbCantidad')
        self.txtS = self.findChild(QTextBrowser, 'txtS')

        self.btnLimpiar.clicked.connect(self.limpiar_campos)
        self.btnProcesar.clicked.connect(self.procesar_comprobante)
        self.btnSalir.clicked.connect(self.salir)

        self.cboCatalogo.currentIndexChanged.connect(self.actualizar_productos)
        self.agregar_productos()

    def agregar_productos(self):
        productos_y_precios = {
            "CATALOGO": [("Producto A", 100), ("Producto B", 150), ("Producto C", 200), ("Producto D", 120), ("Producto E", 180)],
            "DISCO DE ALMACENAMIENTO": [("HDD 1TB", 80), ("SSD 512GB", 120), ("HDD 2TB", 150), ("SSD 1TB", 200), ("HDD 4TB", 250)],
            "MONITORES": [("Monitor 24\"", 300), ("Monitor 27\"", 450), ("Monitor 32\"", 550), ("Monitor 19\"", 180), ("Monitor 21\"", 250)],
            "MEMORIAS RAM": [("RAM 4GB", 50), ("RAM 8GB", 80), ("RAM 16GB", 150), ("RAM 32GB", 250), ("RAM 64GB", 350)],
            "TECLADOS": [("Teclado Mecánico", 100), ("Teclado Inalámbrico", 60), ("Teclado Gaming", 120), ("Teclado Ergonómico", 80), ("Teclado Compacto", 40)],
            "MOUSE": [("Mouse Óptico", 25), ("Mouse Gaming", 50), ("Mouse Inalámbrico", 40), ("Mouse Ergonomico", 45), ("Mouse 3D", 70)],
            "AUDIO": [("Auriculares", 80), ("Altavoces", 60), ("Micrófono", 100), ("Audífonos Gaming", 120), ("Subwoofer", 150)],
            "TARJETA GRAFICA": [("GTX 1050", 150), ("RTX 3060", 350), ("RTX 4090", 1000), ("GTX 1660", 250), ("RTX 3070", 450)],
            "CASES": [("Case ATX", 60), ("Case Mid Tower", 90), ("Case Mini Tower", 50), ("Case Full Tower", 120), ("Case con ventilación", 150)]
        }
        self.productos_y_precios = productos_y_precios
        self.actualizar_productos()

    def actualizar_productos(self):
        categoria = self.cboCatalogo.currentText()
        productos = self.productos_y_precios.get(categoria, [])
        self.cboNameP.clear()
        
        for producto, precio in productos:
            self.cboNameP.addItem(producto)
        
        if productos:
            self.cboPrecio.setText(f"{productos[0][1] * 3.75:.2f}")  

    def limpiar_campos(self):
        self.cboCatalogo.setCurrentIndex(0)
        self.cboNameP.clear()
        self.cboPrecio.clear()
        self.sbCantidad.setValue(0)
        self.txtS.clear()

    def procesar_comprobante(self):
        categoria = self.cboCatalogo.currentText()
        producto = self.cboNameP.currentText()
        precio = float(self.cboPrecio.text())
        cantidad = self.sbCantidad.value()

        igv = 0.18
        descuento = 0.45 if cantidad > 5 else 0.0

        subtotal = precio * cantidad
        total_descuento = subtotal * descuento
        subtotal_con_descuento = subtotal - total_descuento
        total_igv = subtotal_con_descuento * igv
        total_final = subtotal_con_descuento + total_igv

        self.txtS.clear()
        self.txtS.append(f"Comprobante de pago:\n")
        self.txtS.append(f"Categoría: {categoria}\n")
        self.txtS.append(f"Producto: {producto}\n")
        self.txtS.append(f"Precio unitario: {precio:.2f} S/.\n")
        self.txtS.append(f"Cantidad: {cantidad}\n")
        self.txtS.append(f"Subtotal: {subtotal:.2f} S/.\n")
        self.txtS.append(f"Descuento: -{total_descuento:.2f} S/.\n")
        self.txtS.append(f"Subtotal con descuento: {subtotal_con_descuento:.2f} S/.\n")
        self.txtS.append(f"IGV (18%): {total_igv:.2f} S/.\n")
        self.txtS.append(f"Total final: {total_final:.2f} S/.\n")

        
        msg_box = QMessageBox()
        msg_box.setIcon(QMessageBox.Information)
        msg_box.setText("Gracias por comprar en Deltron")
        msg_box.setWindowTitle("Confirmación de compra")
        msg_box.exec_()

    def salir(self):
        self.close()


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = Producto()
    window.show()
    sys.exit(app.exec_())
