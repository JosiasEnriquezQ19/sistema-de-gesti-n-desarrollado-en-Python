from PyQt5 import uic, QtWidgets

class VistaComprobante(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi("UI/Comprobante.ui", self)  # Cargar el archivo .ui generado por Qt Designer

    def cargar_comprobantes(self, comprobantes):
        """Cargar todos los comprobantes y mostrarlos en la tabla."""
        self.tbwComprobantes.setRowCount(0)  # Limpiar tabla
        for row, comp in enumerate(comprobantes):
            self.tbwComprobantes.insertRow(row)
            for col, value in enumerate(comp):
                self.tbwComprobantes.setItem(row, col, QtWidgets.QTableWidgetItem(str(value)))

    def obtener_datos(self):
        """Obtener los datos del formulario."""
        id_comprobante = self.txtIDComprobante.text().strip()
        id_cliente = self.cbxCliente.currentText()
        id_vendedor = self.cbxVendedor.currentText()
        total = 0.00  # Inicialmente en 0
        estado = self.cbxEstado.currentText()
        fecha_entrega = self.dteFechaEntrega.date().toString("yyyy-MM-dd")
        direccion_envio = self.txtDireccionEnvio.text().strip()
        observaciones = self.txtObservaciones.toPlainText().strip()
        impuesto = float(self.txtImpuesto.text().strip())
        monto_final = float(self.txtMontoFinal.text().strip())
        
        return (id_comprobante, id_cliente, id_vendedor, total, estado, fecha_entrega, 
                direccion_envio, observaciones, impuesto, monto_final)

    def limpiar_campos(self):
        """Limpiar todos los campos del formulario."""
        self.txtIDComprobante.clear()
        self.cbxCliente.setCurrentIndex(0)
        self.cbxVendedor.setCurrentIndex(0)
        self.cbxEstado.setCurrentIndex(0)
        self.dteFechaEntrega.setDate(QtWidgets.QDate.currentDate())
        self.txtDireccionEnvio.clear()
        self.txtObservaciones.clear()
        self.txtImpuesto.clear()
        self.txtMontoFinal.clear()
