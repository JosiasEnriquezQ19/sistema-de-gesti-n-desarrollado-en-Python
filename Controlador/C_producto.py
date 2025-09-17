import pymssql

class Producto:
    def __init__(self):
        self.carrito = []
        self.conn = None
        self.cursor = None
        self.conectar_base_datos()
        
    def conectar_base_datos(self):
        """Conexión a la base de datos"""
        try:
            self.conn = pymssql.connect(
                server="localhost",
                user="sa",
                password="12345678",
                database="SISTEMA"  
            )
            self.cursor = self.conn.cursor()
        except pymssql.DatabaseError as e:
            raise Exception(f"No se pudo conectar a la base de datos: {e}")

    def actualizar_categorias(self):
        """Carga las categorías en el ComboBox de categorías (cboCatalogo)"""
        try:
            self.cursor.execute("SELECT Nombre_Cat FROM CATEGORIA")
            categorias = self.cursor.fetchall()
            return [categoria[0] for categoria in categorias]
        except Exception as e:
            raise Exception(f"Error al cargar categorías: {e}")

    def actualizar_productos(self, categoria):
    
        try:
            if categoria != "Seleccione una categoría":
                self.cursor.execute("SELECT ID_Categoria FROM CATEGORIA WHERE Nombre_Cat = %s", (categoria,))
                categoria_id = self.cursor.fetchone()

                if categoria_id:
                    # Ahora recuperamos los productos según el ID_Categoria
                    self.cursor.execute("SELECT Nombre FROM PRODUCTO WHERE ID_Categoria = %s", (categoria_id[0],))
                    productos = self.cursor.fetchall()
                    return [producto[0] for producto in productos]  # Retorna solo los nombres de los productos
            return []
        except Exception as e:
            raise Exception(f"Error al cargar productos: {e}")


    def obtener_precio(self, producto):
        """Obtiene el precio del producto seleccionado"""
        try:
            if producto != "Seleccione un producto":
                self.cursor.execute("SELECT Precio FROM PRODUCTO WHERE Nombre = %s", (producto,))
                precio = self.cursor.fetchone()
                return precio[0] if precio else None  # Retorna el precio si existe
            return None
        except Exception as e:
            raise Exception(f"Error al obtener el precio: {e}")


    def actualizar_precio_txt(self, nombre_producto, txtPrecio):
        try:
            # Obtener el precio de la base de datos
            precio = self.obtener_precio(nombre_producto)
            if precio is not None:
                txtPrecio.setText(str(precio))  # Cambiado a setText
            else:
                txtPrecio.setText("0.00")  # Si no hay precio, muestra 0.00
        except Exception as e:
            raise Exception(f"Error al actualizar el precio: {e}")


    def anadir_producto(self, producto, categoria, cantidad, precio_texto):
        """Añadir producto al carrito"""
        try:
            if not producto or producto == "Seleccione un producto" or not precio_texto or cantidad <= 0:
                raise ValueError("Por favor, seleccione un producto, precio válido y una cantidad mayor a 0.")
                
            precio = float(precio_texto)
            subtotal = cantidad * precio

            self.carrito.append({
                'categoria': categoria,
                'producto': producto,
                'cantidad': cantidad,
                'precio_unitario': precio,
                'subtotal': subtotal
            })
        except Exception as e:
            raise Exception(f"Error al añadir el producto: {e}")

    def procesar_comprobante(self):
        try:
            if not self.carrito:
                raise ValueError("No hay productos en el carrito para procesar.")
            
            total = 0.0
            comprobante = []
            for item in self.carrito:
                subtotal = item['cantidad'] * item['precio_unitario']
                total += subtotal
                comprobante.append(f"{item['cantidad']} x {item['producto']} ({item['categoria']}) - {item['precio_unitario']:.2f} S/ unidad = {subtotal:.2f} S/")

            comprobante.append(f"\nTotal: {total:.2f} S/")
            return "\n".join(comprobante)
        except Exception as e:
            raise Exception(f"Error al procesar el comprobante: {e}")
    
    def guardar_comprobante_txt(self, archivo_nombre):
        try:
            if not self.carrito:
                raise ValueError("No hay productos en el carrito para procesar.")
            
            # Calcular el total sumando todos los subtotales de los productos en el carrito
            total = 0.0
            contenido = "Comprobante de pago:\n"
            contenido += "-" * 50 + "\n"  # Línea separadora
            
            # Iterar sobre el carrito y construir el contenido del comprobante
            for item in self.carrito:
                subtotal = item['cantidad'] * item['precio_unitario']
                total += subtotal  # Sumar el subtotal al total
                contenido += f"{item['cantidad']} x {item['producto']} ({item['categoria']}) - {item['precio_unitario']:.2f} S/ unidad = {subtotal:.2f} S/\n"

            contenido += "-" * 50 + "\n"
            contenido += f"\nTotal: {total:.2f} S/\n"

            # Guardar el contenido en el archivo especificado
            with open(archivo_nombre, 'w', encoding='utf-8') as archivo:
                archivo.write(contenido)
            
            print(f"Comprobante guardado correctamente en {archivo_nombre}")
        
        except Exception as e:
            raise Exception(f"Error al guardar el comprobante: {e}")

    def limpiar_campos(self):
        """Resetea los campos del formulario"""
        self.carrito.clear()
