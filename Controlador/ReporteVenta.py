import sys
from PyQt5 import QtCore, QtGui, QtWidgets, uic
from PyQt5.QtWidgets import QMessageBox, QFileDialog, QHeaderView
from PyQt5.QtCore import QDate, Qt
from PyQt5.QtGui import QStandardItemModel, QStandardItem
import pymssql
import pandas as pd
from datetime import datetime
from contextlib import contextmanager
import logging

# Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('reporte_ventas.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class DatabaseManager:
    """Clase para manejar la conexión y operaciones con la base de datos"""
    
    def __init__(self, server, user, password, database):
        self.connection_params = {
            'server': server,
            'user': user,
            'password': password,
            'database': database
        }
        
    @contextmanager
    def connect(self):
        """Context manager para manejar la conexión a la base de datos"""
        conn = None
        cursor = None
        try:
            conn = pymssql.connect(**self.connection_params)
            cursor = conn.cursor()
            yield cursor
            conn.commit()
        except pymssql.Error as e:
            logger.error(f"Error de base de datos: {e}")
            if conn:
                conn.rollback()
            raise
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

class ReportGenerator:
    """Clase para generar reportes de ventas basado en la estructura de la BD"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
    
    def get_sales_report(self, start_date, end_date, report_type):
        """Obtiene el reporte de ventas según los parámetros"""
        # Consulta base adaptada a las tablas COMPROBANTE y DETALLE_COMPROBANTE
        base_query = """
            SELECT 
                c.ID_Comprobante, 
                CONVERT(VARCHAR(10), c.Fecha_Entrega, 120) AS Fecha,
                p.Nombre AS Producto, 
                dc.Cantidad, 
                dc.Precio AS PrecioUnitario, 
                (dc.Cantidad * dc.Precio) AS Total,
                cl.Nombre + ' ' + cl.Apellido AS Cliente, 
                e.NOMBRES + ' ' + e.APELLIDOS AS Vendedor,
                cat.Nombre_Cat AS Categoria
            FROM COMPROBANTE c
            JOIN DETALLE_COMPROBANTE dc ON c.ID_Comprobante = dc.ID_Comprobante
            JOIN PRODUCTO p ON dc.ID_Producto = p.ID_Producto
            JOIN CLIENTE cl ON c.ID_Cliente = cl.ID_Cliente
            JOIN EMPLEADO e ON c.COD_EMPLE = e.COD_EMPLE
            JOIN CATEGORIA cat ON p.ID_Categoria = cat.ID_Categoria
            WHERE c.Fecha_Entrega BETWEEN %s AND %s
        """
        
        # Cláusulas de ordenamiento según tipo de reporte
        order_clause = {
            "Por producto": "ORDER BY p.Nombre, c.Fecha_Entrega",
            "Por vendedor": "ORDER BY e.APELLIDOS, e.NOMBRES, c.Fecha_Entrega",
            "Por categoría": "ORDER BY cat.Nombre_Cat, p.Nombre",
            "Por fecha": "ORDER BY c.Fecha_Entrega, c.ID_Comprobante"
        }.get(report_type, "ORDER BY c.Fecha_Entrega, c.ID_Comprobante")
        
        query = f"{base_query} {order_clause}"
        
        try:
            with self.db_manager.connect() as cursor:
                cursor.execute(query, (start_date, end_date))
                return cursor.fetchall()
        except Exception as e:
            logger.error(f"Error al generar reporte: {e}")
            raise
    
    def get_total_sales(self, start_date, end_date):
        """Obtiene el total de ventas en un período"""
        query = """
            SELECT SUM(dc.Cantidad * dc.Precio) AS Total
            FROM COMPROBANTE c
            JOIN DETALLE_COMPROBANTE dc ON c.ID_Comprobante = dc.ID_Comprobante
            WHERE c.Fecha_Entrega BETWEEN %s AND %s
        """
        try:
            with self.db_manager.connect() as cursor:
                cursor.execute(query, (start_date, end_date))
                result = cursor.fetchone()
                return float(result[0]) if result and result[0] else 0.0
        except Exception as e:
            logger.error(f"Error al obtener total de ventas: {e}")
            raise
    
    def get_sales_by_category(self, start_date, end_date):
        """Obtiene ventas por categoría para gráficos"""
        query = """
            SELECT cat.Nombre_Cat AS Categoria, 
                   SUM(dc.Cantidad * dc.Precio) AS Total
            FROM COMPROBANTE c
            JOIN DETALLE_COMPROBANTE dc ON c.ID_Comprobante = dc.ID_Comprobante
            JOIN PRODUCTO p ON dc.ID_Producto = p.ID_Producto
            JOIN CATEGORIA cat ON p.ID_Categoria = cat.ID_Categoria
            WHERE c.Fecha_Entrega BETWEEN %s AND %s
            GROUP BY cat.Nombre_Cat
            ORDER BY Total DESC
        """
        try:
            with self.db_manager.connect() as cursor:
                cursor.execute(query, (start_date, end_date))
                return cursor.fetchall()
        except Exception as e:
            logger.error(f"Error al obtener ventas por categoría: {e}")
            raise

class SalesReportWindow(QtWidgets.QMainWindow):
    """Ventana principal para el reporte de ventas"""
    
    def __init__(self, db_manager):
        super().__init__()
        
        # Cargar la interfaz de usuario
        try:
            uic.loadUi("UI/Reporte_Ventas.ui", self)
        except FileNotFoundError:
            logger.critical("No se encontró el archivo UI/Reporte_Ventas.ui")
            raise
        
        # Configuración inicial
        self.db_manager = db_manager
        self.report_generator = ReportGenerator(db_manager)
        self.setup_ui()
        self.setup_connections()
        
        # Generar reporte inicial
        self.generate_report()
    
    def setup_ui(self):
        """Configura los elementos de la interfaz de usuario"""
        # Configurar fechas por defecto
        today = QDate.currentDate()
        self.dateEditInicio.setDate(today.addDays(-30))  # Últimos 30 días
        self.dateEditFin.setDate(today)
        
        # Configurar combo box de tipos de reporte
        self.comboBoxTipoReporte.clear()
        self.comboBoxTipoReporte.addItems([
            "Por producto", 
            "Por vendedor", 
            "Por categoría", 
            "Por fecha"
        ])
        
        # Configurar tablas
        for table in [self.tableViewResumen, self.tableViewDetalle]:
            table.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)
            table.setAlternatingRowColors(True)
            table.setSortingEnabled(True)
            table.horizontalHeader().setMinimumSectionSize(100)
            table.horizontalHeader().setDefaultSectionSize(150)
    
    def setup_connections(self):
        """Configura las conexiones de señales y slots"""
        self.pushButtonGenerar.clicked.connect(self.generate_report)
        self.pushButtonExportarPDF.clicked.connect(self.export_to_pdf)
        self.pushButtonExportarExcel.clicked.connect(self.export_to_excel)
        self.pushButtonCerrar.clicked.connect(self.close)
    
    def show_message(self, title, message, icon=QMessageBox.Information):
        """Muestra un mensaje al usuario"""
        msg = QMessageBox(self)
        msg.setIcon(icon)
        msg.setWindowTitle(title)
        msg.setText(message)
        msg.exec_()
    
    def validate_dates(self):
        """Valida que las fechas sean correctas"""
        start_date = self.dateEditInicio.date()
        end_date = self.dateEditFin.date()
        
        if start_date > end_date:
            self.show_message(
                "Fechas inválidas", 
                "La fecha de inicio no puede ser mayor a la fecha final.",
                QMessageBox.Warning
            )
            return False
        
        if start_date > QDate.currentDate() or end_date > QDate.currentDate():
            self.show_message(
                "Fechas inválidas", 
                "No se pueden seleccionar fechas futuras.",
                QMessageBox.Warning
            )
            return False
            
        return True
    
    def generate_report(self):
        """Genera el reporte de ventas"""
        if not self.validate_dates():
            return
        
        start_date = self.dateEditInicio.date().toString("yyyy-MM-dd")
        end_date = self.dateEditFin.date().toString("yyyy-MM-dd")
        report_type = self.comboBoxTipoReporte.currentText()
        
        try:
            # Obtener datos del reporte
            sales_data = self.report_generator.get_sales_report(start_date, end_date, report_type)
            total_sales = self.report_generator.get_total_sales(start_date, end_date)
            
            # Actualizar total de ventas
            self.update_total_sales(total_sales)
            
            if not sales_data:
                self.show_message(
                    "Sin datos", 
                    "No se encontraron ventas en el período seleccionado.",
                    QMessageBox.Information
                )
                return
            
            # Configurar modelo de datos con las columnas correctas
            headers = [
                "ID Comprobante", "Fecha", "Producto", "Cantidad", 
                "Precio Unit.", "Total", "Cliente", "Vendedor", "Categoría"
            ]
            
            model = QStandardItemModel()
            model.setHorizontalHeaderLabels(headers)
            
            for row in sales_data:
                items = []
                for col, value in enumerate(row):
                    item = QStandardItem(str(value))
                    # Alinear números a la derecha
                    if col in (3, 4, 5):  # Columnas numéricas (Cantidad, Precio Unit., Total)
                        item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                    items.append(item)
                model.appendRow(items)
            
            # Aplicar modelo a las tablas
            self.tableViewResumen.setModel(model)
            self.tableViewDetalle.setModel(model)
            
            # Ajustar columnas
            self.adjust_table_columns()
            
            # Actualizar gráficos si existe la pestaña
            if hasattr(self, 'tabGraficos'):
                self.update_charts(start_date, end_date)
            
        except Exception as e:
            logger.error(f"Error al generar reporte: {e}")
            self.show_message(
                "Error", 
                f"Ocurrió un error al generar el reporte: {str(e)}",
                QMessageBox.Critical
            )
    
    def update_total_sales(self, total):
        """Actualiza el label con el total de ventas"""
        self.labelTotalVentas.setText(
            f"<html><head/><body><p><span style='font-weight:600;'>Total ventas: </span>"
            f"<span style='font-weight:600; color:#28a745;'>${total:,.2f}</span></p></body></html>"
        )
    
    def adjust_table_columns(self):
        """Ajusta el tamaño de las columnas en las tablas"""
        for table in [self.tableViewResumen, self.tableViewDetalle]:
            table.resizeColumnsToContents()
            for col in range(table.model().columnCount()):
                current_width = table.columnWidth(col)
                table.setColumnWidth(col, min(max(current_width, 100), 300))
    
    def update_charts(self, start_date, end_date):
        """Actualiza los gráficos con datos de ventas por categoría"""
        try:
            sales_by_category = self.report_generator.get_sales_by_category(start_date, end_date)
            
            if not sales_by_category:
                return
                
            # Aquí iría el código para actualizar los gráficos usando PyQtChart
            # Por ejemplo:
            # self.chart_view.update_data(sales_by_category)
            
        except Exception as e:
            logger.error(f"Error al actualizar gráficos: {e}")
    
    def export_to_excel(self):
        """Exporta el reporte a Excel"""
        model = self.tableViewDetalle.model()
        
        if not model or model.rowCount() == 0:
            self.show_message(
                "Datos vacíos", 
                "No hay datos para exportar.",
                QMessageBox.Warning
            )
            return
        
        try:
            # Obtener nombre del archivo
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename, _ = QFileDialog.getSaveFileName(
                self, 
                "Guardar como Excel", 
                f"reporte_ventas_{timestamp}.xlsx", 
                "Excel Files (*.xlsx)"
            )
            
            if not filename:
                return  # Usuario canceló
            
            # Preparar datos para exportar
            headers = []
            data = []
            
            # Obtener encabezados
            for col in range(model.columnCount()):
                headers.append(model.headerData(col, Qt.Horizontal))
            
            # Obtener datos
            for row in range(model.rowCount()):
                row_data = []
                for col in range(model.columnCount()):
                    item = model.item(row, col)
                    row_data.append(item.text() if item else "")
                data.append(row_data)
            
            # Crear DataFrame y exportar
            df = pd.DataFrame(data, columns=headers)
            
            # Formatear columnas numéricas
            numeric_cols = ["Cantidad", "Precio Unit.", "Total"]
            for col in numeric_cols:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
            
            df.to_excel(filename, index=False, engine='openpyxl')
            
            self.show_message(
                "Éxito", 
                f"Reporte exportado a Excel:\n{filename}"
            )
            
        except Exception as e:
            logger.error(f"Error al exportar a Excel: {e}")
            self.show_message(
                "Error", 
                f"Error al exportar a Excel: {str(e)}",
                QMessageBox.Critical
            )
    
    def export_to_pdf(self):
        """Exporta el reporte a PDF (implementación básica)"""
        self.show_message(
            "Exportar a PDF", 
            "Esta funcionalidad exportaría el reporte a PDF en una implementación completa."
        )

def main():
    try:
        # Configuración de la aplicación
        app = QtWidgets.QApplication(sys.argv)
        
        # Configuración de la base de datos
        db_config = {
            'server': "localhost",
            'user': "sa",
            'password': "12345678",
            'database': "SISTEMA"
        }
        
        # Crear el administrador de base de datos
        db_manager = DatabaseManager(**db_config)
        
        # Test de conexión
        try:
            with db_manager.connect() as cursor:
                cursor.execute("SELECT 1")
        except Exception as e:
            logger.critical(f"No se pudo conectar a la base de datos: {e}")
            raise
        
        # Crear y mostrar la ventana principal
        window = SalesReportWindow(db_manager)
        window.show()
        
        # Ejecutar la aplicación
        sys.exit(app.exec_())
    except Exception as e:
        logger.critical(f"Error inicial: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()