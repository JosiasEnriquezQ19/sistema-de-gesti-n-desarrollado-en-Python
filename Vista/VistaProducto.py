import sys, os
from PyQt5 import QtWidgets, uic
from PyQt5.QtWidgets import QMessageBox, QFileDialog
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from Controlador.C_producto import Producto

class VistaProducto(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi('UI/Producto.ui', self)  # Carga el archivo .ui generado

        # Conectar controlador de producto
        self.controlador_producto = Producto()  # Instanciar el controlador de Producto

        # Conexión de señales (eventos) con los slots
        self.btnProcesar.clicked.connect(self.procesar_pago)
        self.btnLimpiar.clicked.connect(self.limpiar_campos)
        self.btnAgregar.clicked.connect(self.agregar_producto)
        self.btnSalir.clicked.connect(self.salir_aplicacion)
        self.btnGenerar.clicked.connect(self.generar_comprobante)
        self.cboCatalogo.currentIndexChanged.connect(self.actualizar_productos)
        self.cboNameP.currentIndexChanged.connect(self.on_producto_seleccionado)
        # Actualiza productos al cambiar categoría

        # Inicialización de variables
        self.productos_carrito = []
        self.total = 0.0

        # Inicializa las categorías
        self.actualizar_categorias()

    def actualizar_categorias(self):
        """Carga las categorías en el ComboBox de categorías"""
        try:
            categorias = self.controlador_producto.actualizar_categorias()
            self.cboCatalogo.clear()
            self.cboCatalogo.addItem("Seleccione una categoría")
            self.cboCatalogo.addItems(categorias)
        except Exception as e:
            self.mostrar_error(str(e))

    def actualizar_productos(self):
        """Actualiza los productos según la categoría seleccionada"""
        categoria = self.cboCatalogo.currentText()
        if categoria != "Seleccione una categoría":
            try:
                productos = self.controlador_producto.actualizar_productos(categoria)
                self.cboNameP.clear()
                self.cboNameP.addItem("Seleccione un producto")
                self.cboNameP.addItems(productos)

                # Actualizar el precio automáticamente cuando se cambian los productos
                self.actualizar_precio()

            except Exception as e:
                self.mostrar_error(str(e))

    def agregar_producto(self):
        """Añade un producto al carrito"""
        categoria_seleccionada = self.cboCatalogo.currentText()
        producto_seleccionado = self.cboNameP.currentText()
        cantidad = self.sbCantidad.value()
        precio_texto = self.txtPrecio.text()  # Cambiado de toPlainText() a text()

        try:
            # Añadir producto al carrito utilizando el controlador
            self.controlador_producto.anadir_producto(producto_seleccionado, categoria_seleccionada, cantidad, precio_texto)

            # Mostrar el producto añadido en el carrito
            producto_str = f"{producto_seleccionado} (x{cantidad}) - S/. {cantidad * float(precio_texto):.2f}"
            self.productos_carrito.append(producto_str)
            self.txtListadeProductos.append(producto_str)

            # Imprimir el contenido del carrito para depuración
            print(f"Productos en el carrito: {self.productos_carrito}")

            # Actualizar el total
            self.total += cantidad * float(precio_texto)

            # Limpiar campos
            self.sbCantidad.setValue(1)
            self.txtPrecio.clear()

        except Exception as e:
            self.mostrar_error(str(e))

    def on_producto_seleccionado(self):
        """Método que se llama cuando un producto es seleccionado"""
        producto = self.cboNameP.currentText()
        if producto != "Seleccione un producto":
            self.controlador_producto.actualizar_precio_txt(producto, self.txtPrecio)

    def actualizar_precio(self):
        """Actualiza el precio del producto seleccionado"""
        producto_seleccionado = self.cboNameP.currentText()
        if producto_seleccionado != "Seleccione un producto":
            try:
                # Obtener el precio desde el controlador
                precio = self.controlador_producto.obtener_precio(producto_seleccionado)
                self.txtPrecio.setText(str(precio))  # Usar setText() para QLineEdit
            except Exception as e:
                self.mostrar_error(str(e))

    def procesar_pago(self):
        """Procesa el pago y muestra el comprobante"""
        if not self.productos_carrito:
            self.mostrar_error("No hay productos en el carrito.")
            return

        # Calcular descuentos
        

        #Apply discount BEFORE calculating IGV
        subtotal = self.total 

        # Calcular el IGV (18%)
        igv = subtotal * 0.18

        # Calcular el total final
        total_final = subtotal + igv

        # Crear el contenido del comprobante en el formato de texto
        comprobante_contenido = "Comprobante de Pago\n"
        comprobante_contenido += "=" * 30 + "\n"

        for producto in self.productos_carrito:
            comprobante_contenido += f"{producto}\n"

        comprobante_contenido += "=" * 30 + "\n"
        comprobante_contenido += f"Subtotal: S/. {self.total:.2f}\n"  #Shows original total before discount
        comprobante_contenido += f"IGV (18%): S/. {igv:.2f}\n"
        comprobante_contenido += f"Total a Pagar: S/. {total_final:.2f}"

        # Mostrar el contenido en el txtS (comprobante generado en la interfaz)
        self.txtS.clear()
        self.txtS.append(comprobante_contenido)

    def limpiar_campos(self):
        """Limpia todos los campos de la interfaz"""
        self.cboCatalogo.setCurrentIndex(0)
        self.cboNameP.clear()
        self.sbCantidad.setValue(1)
        self.txtPrecio.clear()
        self.txtListadeProductos.clear()
        self.txtS.clear()
        self.productos_carrito = []
        self.total = 0.0

    def actualizar_precio(self):
        """Actualiza el precio del producto seleccionado"""
        producto_seleccionado = self.cboNameP.currentText()
        if producto_seleccionado != "Seleccione un producto":
            try:
                # Obtener el precio desde el controlador
                precio = self.controlador_producto.obtener_precio_producto(producto_seleccionado)
                self.txtPrecio.setPlainText(str(precio))  # Muestra el precio en el QTextBrowser

            except Exception as e:
                self.mostrar_error(str(e))



    def salir_aplicacion(self):
        """Cierra la aplicación"""
        self.close()

    def generar_comprobante(self):
        """Genera el comprobante de pago y lo muestra en un mensaje antes de guardar"""
        if not self.productos_carrito:
            self.mostrar_error("No hay productos para generar un comprobante.")
            return

        # Calcular el IGV (18%)
        igv = self.total * 0.18
        total_final = self.total + igv

        # Crear el contenido del comprobante
        comprobante_contenido = "COMPROBANTE DE PAGO\n"
        comprobante_contenido += "="*40 + "\n"
        comprobante_contenido += "{:<5} {:<25} {:<10} {:<10}\n".format("Cant", "Producto", "P.Unit", "Subtotal")
        comprobante_contenido += "-"*40 + "\n"
        
        # Formato más robusto para procesar los productos
        for producto_str in self.productos_carrito:
            try:
                # Dividir la cadena del producto en partes
                parts = producto_str.split()
                
                # Extraer cantidad (formato esperado: "Producto (x2) - S/. 50.00")
                cantidad_part = next((p for p in parts if p.startswith('(x')), '(x1)')
                cantidad = cantidad_part[2:-1]  # Extraer el número
                
                # Extraer precio total (último elemento)
                precio_total_str = parts[-1]
                precio_total = float(precio_total_str[3:])  # Eliminar "S/."
                
                # Calcular precio unitario
                cantidad_num = float(cantidad)
                precio_unitario = precio_total / cantidad_num if cantidad_num > 0 else 0
                
                # Extraer nombre del producto (todo excepto las partes de cantidad y precio)
                nombre = ' '.join([p for p in parts if not p.startswith('(x') and not p.startswith('S/.')])
                
                comprobante_contenido += "{:<5} {:<25} {:<10.2f} {:<10.2f}\n".format(
                    cantidad, nombre[:24], precio_unitario, precio_total)
                    
            except Exception as e:
                print(f"Error procesando producto: {producto_str} - {str(e)}")
                continue

        comprobante_contenido += "="*40 + "\n"
        comprobante_contenido += f"\nSubtotal: S/. {self.total:.2f}\n"
        comprobante_contenido += f"IGV (18%): S/. {igv:.2f}\n"
        comprobante_contenido += f"TOTAL A PAGAR: S/. {total_final:.2f}\n"
        comprobante_contenido += "="*40 + "\n"
        comprobante_contenido += "¡Gracias por su compra!\n"

        # Mostrar en el QTextBrowser
        self.txtS.clear()
        self.txtS.append(comprobante_contenido)

        # Mostrar en un QMessageBox
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Information)
        msg.setWindowTitle("Comprobante de Pago")
        msg.setText("Detalle de su compra:")
        msg.setInformativeText(comprobante_contenido)
        msg.setStandardButtons(QMessageBox.Ok | QMessageBox.Save)
        
        button_save = msg.button(QMessageBox.Save)
        button_save.setText("Guardar en archivo")
        
        response = msg.exec_()
        
        if response == QMessageBox.Save:
            opciones = QFileDialog.Options()
            archivo_guardar, _ = QFileDialog.getSaveFileName(
                self, 
                "Guardar Comprobante", 
                "comprobante.txt", 
                "Archivos de texto (*.txt);;Todos los archivos (*)", 
                options=opciones
            )
            
            if archivo_guardar:
                try:
                    with open(archivo_guardar, 'w', encoding='utf-8') as archivo:
                        archivo.write(comprobante_contenido)
                    QMessageBox.information(
                        self, 
                        "Comprobante guardado", 
                        f"El comprobante se guardó en:\n{archivo_guardar}"
                    )
                except Exception as e:
                    self.mostrar_error(f"Error al guardar el comprobante: {e}")

    def mostrar_error(self, mensaje):
        """Muestra un cuadro de mensaje con el error"""
        QMessageBox.critical(self, "Error", mensaje)


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = VistaProducto()
    window.show()
    sys.exit(app.exec_())