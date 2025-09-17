from PyQt5.QtWidgets import QFileDialog, QMessageBox
import pymssql
from PyQt5 import uic
from PyQt5.QtWidgets import QApplication, QMainWindow
from PyQt5.QtCore import QDate 
from PyQt5.QtWidgets import QInputDialog
from decimal import Decimal, InvalidOperation



class VentanaComprobante(QMainWindow):
    def __init__(self):
        super().__init__()

        # Cargar la interfaz desde el archivo .ui generado por Qt Designer
        uic.loadUi("UI/comprobante.ui", self)

        # Establecer la conexión con la base de datos
        self.conn = pymssql.connect(
            server="localhost",  # Nombre del servidor
            user="sa",           # Usuario de la base de datos
            password="12345678", # Contraseña
            database="SISTEMA"   # Base de datos
        )
        self.cursor = self.conn.cursor()

        # Cargar los datos en los comboboxes
        self.cargar_clientes()
        self.cargar_empleados()
        self.cargar_estado_producto(self.cboEstadoProducto)
        
        
        
        
        # Configurar la fecha actual en el QDateEdit
        self.dteFechaEntrega.setDate(QDate.currentDate())  # Establece la fecha de hoy en el QDateEdit

        # Conectar el botón de guardar a la función
        self.btnGuardar.clicked.connect(self.guardar_comprobante)
        self.btnLimpiar.clicked.connect(self.Limpiar)
        self.btnEnviar.clicked.connect(self.registrar_comprobante)
        self.btnSalir.clicked.connect(self.salir)
        self.btnBuscarProducto.clicked.connect(self.buscar_producto_por_id)
        self.btnAgregar.clicked.connect(self.agregar_producto)
        self.btnRegistrar.clicked.connect(self.generar_texto_comprobante)
        

    def cargar_clientes(self):
        """ Carga los clientes (nombres y apellidos) en el ComboBox cboCliente. """
        try:
            consulta = "SELECT Nombre, Apellido FROM CLIENTE"
            self.cursor.execute(consulta)
            clientes = self.cursor.fetchall()
            for cliente in clientes:
                nombre_completo = f"{cliente[0]} {cliente[1]}"
                self.cboCliente.addItem(nombre_completo)  # Accede al ComboBox directamente
        except Exception as e:
            QMessageBox.critical(None, 'Error de consulta', f'Error al cargar los clientes: {e}')


    def cargar_empleados(self):
        """ Carga los empleados (nombres y apellidos) en el ComboBox cboEmpleado. """
        try:
            consulta = "SELECT Nombres, Apellidos FROM EMPLEADO"
            self.cursor.execute(consulta)
            empleados = self.cursor.fetchall()
            for empleado in empleados:
                nombre_completo = f"{empleado[0]} {empleado[1]}"
                self.cboEmpleado.addItem(nombre_completo)  # Accede al ComboBox directamente
        except Exception as e:
            QMessageBox.critical(None, 'Error de consulta', f'Error al cargar los empleados: {e}')


    def buscar_producto_por_id(self):
        """Busca un producto por su ID y muestra el nombre y precio en los campos correspondientes."""
        try:
            # Obtener el ID del producto desde el campo de texto correspondiente (txtCodProducto)
            id_producto = self.txtCodProducto.text()
            
            # Verificar que el ID del producto no esté vacío
            if not id_producto:
                QMessageBox.warning(None, 'Error', 'Por favor ingrese un código de producto.')
                return

            # Consulta para buscar el nombre y precio del producto por su ID
            consulta = "SELECT Nombre, Precio FROM PRODUCTO WHERE ID_Producto = %s"
            self.cursor.execute(consulta, (id_producto,))
            producto = self.cursor.fetchone()
            
            # Si se encuentra el producto, actualizar los campos correspondientes
            if producto:
                self.txtProducto.setText(producto[0])  # Nombre del producto
                self.txtPrecio.setText(str(producto[1]))  # Precio del producto
            else:
                # Si no se encuentra el producto, mostrar un mensaje de advertencia
                QMessageBox.warning(None, 'Producto no encontrado', 'No se encontró el producto con ese ID.')
        except Exception as e:
            # En caso de un error de consulta o cualquier otro, mostrar el error en un mensaje
            QMessageBox.critical(None, 'Error de consulta', f'Error al buscar el producto: {e}')



    def calcular_total(self):
        try:
            precio = float(self.txtPrecio.text())
            cantidad = self.sbCantidad.value()  # Obtener la cantidad del QSpinBox
            total = precio * cantidad
            self.txtTotal.setText(f"S/ {total:.2f}")
        except ValueError:
            QMessageBox.warning(None, 'Error', 'El precio no es válido. Verifique el campo de precio.')
            self.txtTotal.clear()

    def agregar_producto(self):
        try:
            producto = self.txtProducto.text()
            precio = float(self.txtPrecio.text())
            cantidad = self.sbCantidad.value()  # Usar la cantidad del QSpinBox
            if not producto:
                QMessageBox.warning(None, 'Error', 'No se ha seleccionado un producto.')
                return
            self.calcular_total()
        except Exception as e:
            QMessageBox.critical(None, 'Error inesperado', f'Ocurrió un error: {e}')

    def registrar_comprobante(self):
        try:
            total = self.txtTotal.text().replace("S/ ", "").replace(",", "")
            estado = self.cboEstadoProducto.currentText()
            fecha_entrega = self.dteFechaEntrega.date().toString("yyyy-MM-dd")
            direccion_envio = self.txtDireccion.text()
            observaciones = self.txtObservaciones.toPlainText()

            if not total or not direccion_envio or not observaciones:
                QMessageBox.warning(self, "Campos incompletos", "Por favor, complete todos los campos.", QMessageBox.Ok)
                return

            try:
                total_decimal = Decimal(total)
            except (InvalidOperation, ValueError):
                QMessageBox.warning(self, "Error de formato", "El campo 'Total' debe ser un número válido.", QMessageBox.Ok)
                return

            query = """
                INSERT INTO COMPROBANTE (Total, Estado, Fecha_Entrega, Direccion_Envio, Observaciones)
                VALUES (%s, %s, %s, %s, %s)
            """
            self.cursor.execute(query, (total_decimal, estado, fecha_entrega, direccion_envio, observaciones))
            self.conn.commit()
            QMessageBox.information(self, "Registro exitoso", "El comprobante ha sido registrado con éxito.", QMessageBox.Ok)
        except Exception as e:
            QMessageBox.critical(self, "Error al registrar", f'Error al registrar el comprobante: {e}')


     
    def actualizar_fecha_actual(self, dateEdit):
        """ Actualiza la fecha actual en un QDateEdit. """
        fecha_actual = QDate.currentDate()
        dateEdit.setDate(fecha_actual)

    def insertar_direccion_cliente(self, cliente_nombre, txtDireccion):
        """ Inserta la dirección del cliente en la base de datos. """
        try:
            # Obtener la dirección ingresada por el administrador
            direccion = txtDireccion.text().strip()
            
            # Realizar la consulta para actualizar la dirección del cliente
            consulta = """
            UPDATE CLIENTE
            SET Direccion = %s
            WHERE CONCAT(Nombre, ' ', Apellido) = %s
            """
            
            # Ejecutar la consulta con los parámetros correspondientes
            self.cursor.execute(consulta, (direccion, cliente_nombre))
          # Confirmar los cambios en la base de datos
            
            # Notificar al usuario que la dirección fue actualizada
            QMessageBox.information(None, 'Éxito', 'Dirección actualizada correctamente.')
            
        except Exception as e:
            QMessageBox.critical(None, 'Error al insertar', f'Ocurrió un error al insertar la dirección: {e}')


    def cargar_estado_producto(self, cboEstadoProducto):
        """ Carga las opciones de estado en el ComboBox cboEstadoProducto. """
        try:
            estado_opciones = ['Pendiente', 'Observado', 'Aprobado', 'Entregado']
            cboEstadoProducto.clear()  # Limpiar el ComboBox antes de agregar los nuevos elementos
            for estado in estado_opciones:
                cboEstadoProducto.addItem(estado)  # Agregar cada estado al ComboBox
        except Exception as e:
            # Manejo de errores si ocurre algún problema al cargar las opciones
            QMessageBox.critical(None, 'Error de carga', f'Error al cargar los estados del producto: {e}')



    def registrar_comprobante(self):
        try:
            # Obtener el valor del total y limpiarlo
            total = self.txtTotal.text().replace("S/ ", "").replace(",", "")  # Eliminar símbolo y comas
            estado = self.cboEstadoProducto.currentText()  # Estado seleccionado
            fecha_entrega = self.dteFechaEntrega.date().toString("yyyy-MM-dd")  # Formato de fecha
            direccion_envio = self.txtDireccion.text()  # Dirección de envío
            observaciones = self.txtObservaciones.toPlainText()  # Observaciones del comprobante

            # Validar que todos los campos tengan datos
            if not total or not direccion_envio or not observaciones:
                QMessageBox.warning(self, "Campos incompletos", "Por favor, complete todos los campos.", QMessageBox.Ok)
                return

            # Validar que el campo 'Total' sea un número válido
            try:
                total_decimal = Decimal(total)  # Intentar convertir el total a Decimal
            except InvalidOperation:
                QMessageBox.warning(self, "Error de formato", "El campo 'Total' tiene un formato inválido.", QMessageBox.Ok)
                return
            except ValueError:
                QMessageBox.warning(self, "Error de formato", "El campo 'Total' debe ser un número válido.", QMessageBox.Ok)
                return

            # Insertar los datos en la base de datos
            query = """
                INSERT INTO COMPROBANTE (Total, Estado, Fecha_Entrega, Direccion_Envio, Observaciones)
                VALUES (%s, %s, %s, %s, %s)
            """
            self.cursor.execute(query, (total_decimal, estado, fecha_entrega, direccion_envio, observaciones))
            self.conn.commit()

            QMessageBox.information(self, "Registro exitoso", "El comprobante ha sido registrado con éxito.", QMessageBox.Ok)

        except Exception as e:
            QMessageBox.critical(self, "Error al registrar", f'Error al registrar el comprobante: {e}')

            
    

    def guardar_comprobante(self):
        """Guarda el contenido del comprobante en un archivo de texto."""
        try:
            # Obtener el texto del campo txtS
            comprobante_texto = self.txtS.toPlainText()

            # Solicitar al usuario la ubicación y el nombre del archivo
            archivo, _ = QFileDialog.getSaveFileName(self, "Guardar Comprobante", "", "Archivos de texto (*.txt)")

            if archivo:
                # Guardar el texto en el archivo seleccionado
                with open(archivo, 'w', encoding='utf-8') as f:
                    f.write(comprobante_texto)

                # Mensaje de éxito
                QMessageBox.information(self, "Comprobante guardado", "El comprobante se ha guardado correctamente.")

        except Exception as e:
            QMessageBox.critical(self, "Error al guardar comprobante", f'Ocurrió un error: {e}')

    def Limpiar (self):    
        
        self.cboEstadoProducto.setCurrentIndex(0)
        self.dteFechaEntrega.setDate(QDate.currentDate())
        self.txtDireccion.clear()
        self.txtObservaciones.clear()    
        self.txtS.clear()  
        self.txtPrecio.clear()
        self.txtCodProducto.clear()  
        self.txtProducto.clear()
        self.txtTotal.clear()   
            
            
    def generar_texto_comprobante(self):
        """Genera el texto del comprobante con los datos de los campos."""
        try:
            # Obtener la información de los campos
            cliente = self.cboCliente.currentText()  # Nombre y apellido del cliente
            empleado = self.cboEmpleado.currentText()  # Nombre y apellido del empleado
            producto_nombre = self.txtProducto.text()  # Nombre del producto
            producto_codigo = self.txtCodProducto.text()  # Código del producto
            precio_unitario = Decimal(self.txtPrecio.text().replace("S/ ", "").replace(",", ""))  # Precio unitario
            igv = Decimal(0.18)  # 18% de IGV
            empresa = "DELTRON SAC"  # Nombre de la empresa

            # Obtener el total directamente desde txtTotal
            total = Decimal(self.txtTotal.text().replace("S/ ", "").replace(",", ""))

            # Cálculos
            subtotal = total / (1 + igv)  # Subtotal antes de IGV
            igv_monto = subtotal * igv
            total_con_descuento_igv = subtotal + igv_monto

            # Obtener fecha de entrega y dirección de envío
            fecha_entrega = self.dteFechaEntrega.date().toString("yyyy-MM-dd")
            direccion_envio = self.txtDireccion.text()

            # Generar el texto del comprobante
            comprobante_texto = f"""
            Comprobante de Venta:

            Empresa: {empresa}
            Cliente: {cliente}
            Empleado: {empleado}
            
            Producto: {producto_nombre} 
            Código: {producto_codigo}

            Precio Unitario: S/ {precio_unitario:.2f}
            
            Subtotal: S/ {subtotal:.2f}
            
            IGV (18%): S/ {igv_monto:.2f}
            
            Total: S/ {total_con_descuento_igv:.2f}
            
            Fecha de Entrega: {fecha_entrega}
            Dirección de Envío: {direccion_envio}
            """

            # Mostrar el texto en el campo txtS
            self.txtS.setText(comprobante_texto)

        except Exception as e:
            QMessageBox.critical(self, "Error al generar comprobante", f'Ocurrió un error: {e}')


    

    def buscar_producto_por_codigo(self, codigo_producto):
        """Busca un producto por su código y devuelve el nombre y precio si lo encuentra."""
        # Aquí se debe buscar en tu base de datos o lista de productos
        # Ejemplo: Lista de productos simulada
        productos = [
            {"codigo": "P001", "nombre": "Producto 1", "precio": 10.50},
            {"codigo": "P002", "nombre": "Producto 2", "precio": 20.75},
            {"codigo": "P003", "nombre": "Producto 3", "precio": 15.30},
        ]
        
        for producto in productos:
            if producto["codigo"] == codigo_producto:
                return producto["nombre"], producto["precio"]

        return None  # Si no se encuentra el producto

    def agregar_producto_a_lista(self, producto_nombre, precio_unitario):
        """Añade el producto a la lista de productos seleccionados."""
        self.productos_agregados.append({"nombre": producto_nombre, "precio": precio_unitario})
        
        # Mostrar el producto en una lista o ComboBox, por ejemplo
        self.lstProductos.addItem(f"{producto_nombre} - S/ {precio_unitario:.2f}")
        
        # También podrías mostrar el total acumulado hasta el momento
        self.actualizar_total()

    def limpiar_campos_producto(self):
        """Limpia los campos de producto para añadir otro."""
        self.txtProducto.clear()  # Limpiar el campo de nombre de producto
        self.txtPrecio.clear()    # Limpiar el campo de precio
        self.txtCodProducto.clear()  # Limpiar el campo de código de producto

    def actualizar_total(self):
        """Actualiza el total de la lista de productos."""
        total = sum([producto["precio"] for producto in self.productos_agregados])
        self.txtTotal.setText(f"S/ {total:.2f}")



    def salir(self):
        self.close()            
            

if __name__ == '__main__':
    app = QApplication([])
    window = VentanaComprobante()
    window.show()
    app.exec_()
